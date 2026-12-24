"""Round 113 tools: fund panels, the monthly account engine, the readings, the learned models. Nothing after 2019-12-31 is loaded unless R113_OPEN=1 (only the registered exam sets it).
Data folder: <RE_WORK>/../r113/funds (fetch113.py) and <RE_WORK>/../r107 (the ETF panel of round 107)."""
import os, sys, glob, json, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.dirname(os.environ.get("RE_WORK", ".").rstrip("/")); DATA = os.path.join(BASE, "r113", "funds"); OPEN = os.environ.get("R113_OPEN") == "1"; CUT = "2019-12-31"
F_ = dict(us_large="VFINX", us_small="NAESX", world_dev="VWIGX", emerging="VEIEX", property="FRESX", tbond_long="VUSTX", tbond_mid="FGOVX", corp_long="VWESX", high_yield="VWEHX", gold="GC_F", commodities="PCRIX", tips="VIPSX", world_bond="RPIBX", em_bond="FNMIX")
E_ = dict(us_large="SPY", us_small="IWM", world_dev="EFA", emerging="EEM", property="VNQ", tbond_long="TLT", tbond_mid="IEF", corp_long="LQD", high_yield="HYG", gold="GLD", commodities="DBC", tips="TIP", world_bond="BWX", em_bond="EMB")
BONDS = "tbond_long tbond_mid corp_long high_yield tips world_bond em_bond".split(); REGION = "SCINX PRITX VEURX FIEUX VPACX FPBFX FJPNX FEMKX TEDMX PRMSX PRLAX SLAFX FSEAX PRASX CSRSX FLPSX FMAGX FCNTX DODGX VGENX VGPMX".split()


def cut(x): return x if OPEN else x.loc[:CUT]
def rd(f):
    d = pd.read_csv(f, index_col=0, parse_dates=True); d = d[~d.index.duplicated(keep="last")].sort_index(); d = d[(d.close > 0) & (d.adjclose > 0)]; return cut(d)
def find(s): return glob.glob(os.path.join(DATA, "*", s + ".csv"))[0]
def bill(idx):
    r = cut(pd.read_csv(os.path.join(DATA, "rates", "IRX.csv"), index_col=0, parse_dates=True).close); r = r[r > -1]; return (r.reindex(r.index.union(idx)).ffill().reindex(idx) - .25).clip(lower=0) / 100 / 252          # one session's interest


def panel(names, start, fund=False, etf=False):
    """names: {class: symbol}. adjusted close C and the price trades happen at, X (the next session's X is used)."""
    D = {}
    for k, s in names.items():
        d = rd(os.path.join(DATA, "etf", s + ".csv") if etf else find(s)); q = d.adjclose / d.close; c = d.adjclose.copy(); o = d.open * q
        if s == "GC_F": c = d.close * np.exp(-np.arange(len(d)) * .004 / 252); o = c
        o = o.where((o > 0) & ((o / c - 1).abs() < .3), c); D[k] = pd.DataFrame(dict(c=c, x=c if fund else o, p=d.close))
    ref = D["us_large"].index if "us_large" in D else rd(find("VFINX")).index; idx = ref[ref >= pd.Timestamp(start) - pd.Timedelta(days=420)]
    al = lambda q: pd.DataFrame({k: D[k][q] for k in D}).reindex(idx).astype(float); C = al("c"); X = al("x").where(C.notna()); return dict(C=C, X=X, P=al("p"), bill=bill(idx))


def etf_panel(start, eq=("us_sector", "us_industry"), rho=.95):
    """the sector ETFs of round 107 (its panel builder), one of each pair that moves alike, liquid ones only ($5m a day)."""
    sys.path.insert(0, os.path.join(HERE, "../r107")); os.environ.setdefault("R107_OPEN", "1" if OPEN else "0"); import lib107 as M
    Q = M.panel(eq, end=None if OPEN else CUT); el = M.distinct(Q["C"], Q["V"], Q["elig"], rho); C = Q["C"].loc[pd.Timestamp(start) - pd.Timedelta(days=420):]; r = lambda z: z.reindex(C.index)
    return dict(C=C, X=r(Q["O"]), elig=r(el).fillna(False).astype(bool), bill=bill(C.index))


def months(idx):
    """positions of the first session of every calendar month: known at that session's own close (the month changed since yesterday)."""
    m = idx.to_period("M"); return np.flatnonzero(np.r_[False, m[1:] != m[:-1]])
def weeks(idx): m = idx.to_period("W-FRI"); return np.flatnonzero(np.r_[False, m[1:] != m[:-1]])


def account(C, X, W, days, bl, side=.002, late=0, band=.01, idle=True, share=None):
    """C closes, X trade prices, W target weights (rows = days), decided at the close of days[i], traded at X of the next session (+late).
    -> equity at every close, invested share, yearly turnover (one way). Money outside earns the bill rate bl (idle=False: nothing)."""
    T, N = C.shape; c = C.ffill().values; x = np.where(np.isfinite(X.values), X.values, c); b = bl.fillna(0).values if idle else np.zeros(T); u = np.zeros(N); cash = 1.; eq = np.full(T, np.nan); inv = np.zeros(T); tr = 0.; todo = {d + 1 + late: i for i, d in enumerate(days)}; first = None
    for t in range(T):
        cash *= 1 + (b[t - 1] if t else 0)
        if t in todo:
            i = todo[t]; w = W[i]; px = np.nan_to_num(x[t], nan=0.); val = u * px; e = cash + val.sum()
            if first is None: first = t
            goal = w * e; dv = goal - val; ok = (px > 0) & ((np.abs(dv) > band * e) | ((w == 0) & (val > 0))); dv = np.where(ok, dv, 0.); cost = side * np.abs(dv).sum(); spare = cash - dv.sum() - cost
            if spare < 0:                                       # never borrow: shrink the purchases
                buy = dv.clip(min=0).sum(); k = max(0., 1 + spare / (buy * (1 + side))) if buy > 0 else 0.; dv = np.where(dv > 0, dv * k, dv); cost = side * np.abs(dv).sum()
            u = u + np.divide(dv, px, out=np.zeros(N), where=px > 0); cash -= dv.sum() + cost; tr += np.abs(dv).sum() / e / 2
        v = (u * np.nan_to_num(c[t], nan=0.)).sum(); eq[t] = cash + v; inv[t] = v / eq[t]
    e = pd.Series(eq, C.index); return e, pd.Series(inv, C.index), tr / max(1e-9, (T - (first or 0)) / 252)


def perf(e, a, b):
    s = e.loc[:b]; q = s.loc[a:]
    if len(q) < 20: return dict(g=np.nan, dd=np.nan)
    k = s.index.get_loc(q.index[0]); q = s.iloc[max(0, k - 1):]; yrs = (q.index[-1] - q.index[0]).days / 365.25; return dict(g=(q.iloc[-1] / q.iloc[0]) ** (1 / yrs) - 1, dd=float((1 - q / q.cummax()).max()))


# ---------- readings at the decision closes ----------
def ret(C, n, skip=0): c = C.ffill(limit=5); return c.shift(skip) / c.shift(n) - 1
def vol(C, n=60): return np.log(C.ffill(limit=5)).diff().rolling(n, min_periods=int(.7 * n)).std() * np.sqrt(252)
def line(C, n=200): c = C.ffill(limit=5); return c / c.rolling(n, min_periods=int(.9 * n)).mean() - 1
def billret(bl, n): return (1 + bl.fillna(0)).cumprod().pipe(lambda s: s / s.shift(n) - 1)
def mom(C, bl, ns=(63, 126, 252)): return sum(ret(C, n).sub(billret(bl, n), axis=0) for n in ns) / len(ns)
def norm(w): s = w.sum(1, keepdims=True); return np.divide(w, s, out=np.zeros_like(w), where=s > 0)


def wide(P, days, ver, n=200, k=3, learned=None, keep=None):
    C, bl = P["C"], P["bill"]; at = lambda z: z.values[days]; have = np.isfinite(at(vol(C))) & np.isfinite(at(ret(C, 252)))
    if keep is not None: have = have & np.array([c in keep for c in C.columns])
    iv = np.where(have, 1 / np.maximum(np.nan_to_num(at(vol(C)), nan=9.), .02), 0.); eq = np.where(have, 1., 0.); up = np.nan_to_num(at(line(C, n)), nan=-1) > 0; m = np.where(have, np.nan_to_num(at(mom(C, bl)), nan=-9), -9.)
    if ver == "W1": return norm(eq) * up
    if ver == "W2": return norm(iv) * up
    if ver == "W3": return norm(iv) * sum((np.nan_to_num(at(ret(C, q).sub(billret(bl, q), axis=0)), nan=-1) > 0) for q in (63, 126, 252)) / 3
    if ver == "W4":
        half = np.maximum(1, have.sum(1) // 2); rk = (-m).argsort(1).argsort(1); top = rk < half[:, None]; w = np.where(top & have, iv, 0.); return norm(w) * (m > 0)
    if ver == "W5": s = np.where(have, m * iv, -9.); rk = (-s).argsort(1).argsort(1); return ((rk < k) & (m > 0) & have) / k
    if ver in ("W6", "W7"): q = learned[ver][days]; return norm(iv) * (np.nan_to_num(q, nan=-1.) > 0)
    if ver == "HOLD": return norm(eq)
    if ver == "HOLDRP": return norm(iv)
    raise KeyError(ver)


def sector(P, days, ver, n=200, k=5, learned=None, weather=None):
    C, bl = P["C"], P["bill"]; at = lambda z: z.values[days]; el = P["elig"].values[days] if "elig" in P else np.isfinite(at(C)); v = at(vol(C)); have = el & np.isfinite(v) & np.isfinite(at(ret(C, 252))); up = np.nan_to_num(at(line(C, n)), nan=-1) > 0
    s = {"S1": lambda: at(mom(C, bl)), "S2": lambda: at(mom(C, bl)), "S3": lambda: at(ret(C, 252, 21)), "S4": lambda: at(mom(C, bl)) / np.maximum(v, .05), "S5": lambda: learned["W7"][days], "HOLD": lambda: np.zeros_like(v)}[ver]()
    if ver == "HOLD": return norm(have.astype(float))
    s = np.where(have, np.nan_to_num(s, nan=-9.), -9.); rk = (-s).argsort(1, kind="stable").argsort(1, kind="stable"); w = ((rk < k) & up & have) / k
    return w * (weather.values[days] > -.59)[:, None] if ver == "S2" else w


def weather(C, elig=None):
    """the average fund's 60-session move in units of its normal swing (the terminal's market momentum, on funds)."""
    r = np.log(C.ffill(limit=5)).diff().clip(-.25, .25); r = r.where(elig) if elig is not None else r; m = r.mean(1); sd = m.rolling(60, min_periods=40).std(); return (m.rolling(60, min_periods=48).sum() / (sd.shift(60) * np.sqrt(60))).fillna(-9)


# ---------- the learned models ----------
FE = ["m1", "m3", "m6", "m9", "m12", "m12_2", "d50", "d200", "vol", "volch", "hi", "link", "us3", "us12", "bill12"]
def facts(C, us, bl):
    """14 price facts (and the bill's change) of every fund at every close, as arrays dates x funds."""
    v = vol(C).clip(lower=.02); o = {}
    for nm, n in (("m1", 21), ("m3", 63), ("m6", 126), ("m9", 189), ("m12", 252)): o[nm] = ret(C, n) / (v * np.sqrt(n / 252))
    o["m12_2"] = ret(C, 252, 21) / v; o["d50"] = line(C, 50) / v; o["d200"] = line(C, 200) / v; o["vol"] = np.log(v); o["volch"] = np.log(vol(C, 20).clip(lower=.01) / v); c = C.ffill(limit=5); o["hi"] = (c / c.rolling(252, min_periods=200).max() - 1) / v
    r = np.log(c).diff(); u = np.log(us.ffill()).diff(); o["link"] = r.rolling(120, min_periods=80).corr(u); uv = vol(us.to_frame("u")).u; b = lambda s: pd.DataFrame(np.repeat(s.values[:, None], C.shape[1], 1), C.index, C.columns)
    o["us3"] = b((us / us.shift(63) - 1) / uv); o["us12"] = b((us / us.shift(252) - 1) / uv); y = bl * 252; o["bill12"] = b(y - y.shift(252)); return {k: o[k].clip(-8, 8).values.astype("float32") for k in FE}


def school(start="1987-06-01"):
    """monthly rows of all long funds (classes, sectors, regions): the facts at the decision close, and next month's return above the bill per unit of own swing (trade to trade)."""
    names = {**{s: s for s in F_.values()}, **{s: s for s in sect()}, **{s: s for s in REGION}}; P = panel(names, start, fund=True); C, bl = P["C"], P["bill"]; us = C["VFINX"]; G = facts(C, us, bl); d = months(C.index); X = P["X"].ffill(limit=3).values; v = vol(C).clip(lower=.02).values; B = (1 + bl.fillna(0)).cumprod().values; rows = []
    for i in range(len(d) - 1):
        t, u = d[i], d[i + 1]
        if u + 1 >= len(C): break
        y = (X[u + 1] / X[t + 1] - 1 - (B[u + 1] / B[t + 1] - 1)) / (v[t] / np.sqrt(12)); q = pd.DataFrame({k: G[k][t] for k in FE}); q["y"] = np.clip(y, -4, 4); q["t"] = C.index[t]; q["end"] = C.index[u + 1]; q["f"] = C.columns; rows.append(q)
    R = pd.concat(rows, ignore_index=True); return R[R.y.notna() & R.m12.notna()]


def sect(): return sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(DATA, "sectors", "*.csv")))


def learn(P, R, us, first=1993):
    """walk-forward: in January of year Y the model is fitted on rows whose month ended before 1 January Y, then reads the whole year."""
    import lightgbm as lgb
    C = P["C"]; G = facts(C, us.reindex(C.index).ffill(), P["bill"]); T, N = C.shape; X = np.stack([G[k] for k in FE], 2).reshape(T * N, len(FE)); out = {k: np.full((T, N), np.nan) for k in ("W6", "W7")}; yr = C.index.year
    for Y in range(max(first, yr.min()), yr.max() + 1):
        tr = R[R.end < f"{Y}-01-01"]; i = np.flatnonzero(yr == Y)
        if len(tr) < 1000 or not len(i): continue
        A = tr[FE].values; mu, sd = np.nanmean(A, 0), np.nanstd(A, 0) + 1e-9; Z = np.nan_to_num((A - mu) / sd); y = tr.y.values; w = np.linalg.solve(Z.T @ Z + np.eye(len(FE)) * 10 * len(Z) / 1000, Z.T @ (y - y.mean())); k = (np.arange(T)[i][:, None] * N + np.arange(N)).ravel(); q = X[k]; ok = np.isfinite(q[:, 4])
        p = np.nan_to_num((q - mu) / sd) @ w + y.mean(); out["W6"][i] = np.where(ok, p, np.nan).reshape(len(i), N)
        m = lgb.train(dict(objective="regression", learning_rate=.03, num_leaves=7, min_data_in_leaf=200, feature_fraction=.7, bagging_fraction=.7, bagging_freq=1, verbose=-1, num_threads=2, seed=113, deterministic=True), lgb.Dataset(A, y), 200); out["W7"][i] = np.where(ok, m.predict(q), np.nan).reshape(len(i), N)
    return out
