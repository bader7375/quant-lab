"""Round 154: do VWAP lines help INSIDE Strategy A? Eleven helpers of PREREG.md: which signal first (o1-o3), which to skip (f1-f3), when to sell (x1-x5).
Everything at session t uses sessions up to t. Nothing after 2019-12-31 is read into a result without R154_OPEN=1.
Usage: RE_WORK=... RE_SCRATCH=... python3 help154.py world [plain] | saudi | live [plain]        world: 41 countries, saudi: library 2004-19 without gates, live: with the live gates since 2013"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../../fable", "../r99", "../r106", "../tadawul", "../r147", "../r107", "../r151", "../r152")]
OPEN = os.environ.get("R154_OPEN") == "1"; END = None if OPEN else "2019-12-31"; ORDER, SKIP, SELL = ["o1", "o2", "o3"], ["f1", "f2", "f3"], ["x1", "x2", "x3", "x4", "x5"]; ALL = ORDER + SKIP + SELL; HOLD, LONG, WAIT = 40, 80, 10
import lines151 as L, feet151 as FE, family151 as F, live151 as LV
from engine import Book


def net(a, b, side): return b * (1 - side) / (a * (1 + side)) - 1


def roll5(W, weight=True):
    """the average price paid in the last five sessions (at least four)"""
    P = W.P; g = np.isfinite(P) & (W.V > 0); q = np.where(g, W.V / np.where(g, P, 1.), 0.) if weight else g.astype(float); s = lambda x: np.vstack([np.zeros((1, x.shape[1])), np.cumsum(x, 0)]); a, b, n = s(q * np.where(g, P, 0.)), s(q), s(g.astype(float)); t = np.arange(1, len(P) + 1); u = np.maximum(t - 5, 0); w = b[t] - b[u]
    return np.where((n[t] - n[u] >= 4) & (w > 0), (a[t] - a[u]) / np.where(w > 0, w, 1.), np.nan)


def papers(B, gated, cost=.004, late=0):
    """Strategy A's paper trades: i signal close, d1 purchase, ex sale (sessions), j share"""
    SH = B.shadow(LV.signals(B, LV.LIVE, gated), hold=HOLD); return SH.reset_index(drop=True)


def helpers(B, W, SH, weight=True, late=0):
    """-> facts of every paper trade: rank values, kept or not, day of purchase and sale under every helper"""
    T = B.T; C = W.C; X = FE.feet(W); q, sq = W.R["q"]; Dq, Dk = W.D["q", "s"], W.D["k", "s"]; kc = W.R["k"][0]; v5 = roll5(W, weight); g = np.isfinite(W.P) & (W.V > 0); Q = np.where(g, W.V / np.where(g, W.P, 1.), 0.) if weight else g.astype(float); PX = np.where(g, W.P, 0.); out = []; mk = {}
    for i, j, d1, ex in SH[["i", "j", "d1", "ex"]].values:
        if i not in mk: e, m, _, _ = FE.evening(X, None, W.el, i); f = np.full(W.C.shape[1], np.nan); f[e] = m; p = np.full(W.C.shape[1], np.nan); p[e] = FE.place(np.where(np.isfinite(m), m, np.nan)); mk[i] = (f, p)
        f, p = mk[i]; r = dict(o1=f[j] if np.isfinite(f[j]) else 0., o2=-Dq[i, j] if np.isfinite(Dq[i, j]) else -99., o3=-Dk[i, j] if np.isfinite(Dk[i, j]) else -99., f1=not p[j] < -.3, f2=bool(Dq[i, j] <= -2))
        t = np.arange(i + 1, min(i + WAIT, T - 1) + 1); w = t[C[t, j] >= v5[t, j]]; r["f3"] = len(w) > 0; r["f3_i"] = int(w[0]) if len(w) else -1
        t = np.arange(d1, min(d1 + HOLD - 1, T - 1) + 1); c = C[t, j]
        for k, hit in (("x1", c >= q[t, j]), ("x2", c >= q[t, j] + sq[t, j]), ("x3", c >= kc[t, j])): z = np.flatnonzero(hit); r[k] = int(t[z[0]] + 1) if len(z) else d1 + HOLD
        t = np.arange(d1, min(d1 + LONG - 1, T - 1) + 1); c = C[t, j]; a, b, b2 = np.cumsum(Q[t, j]), np.cumsum(Q[t, j] * PX[t, j]), np.cumsum(Q[t, j] * PX[t, j] ** 2)
        with np.errstate(all="ignore"): v = b / a; sd = np.fmax(np.sqrt(np.maximum(b2 / a - v * v, 0)), .5 * W.A[t, j])
        k = np.arange(len(t)); z = np.flatnonzero((k >= HOLD - 1) & np.isfinite(c) & (c < v)); r["x4"] = int(t[z[0]] + 1) if len(z) else d1 + LONG
        z = np.flatnonzero((k >= 4) & (k < HOLD) & (c < v - 2 * sd)); r["x5"] = int(t[z[0]] + 1) if len(z) else d1 + HOLD; out.append(r)
    return pd.concat([SH, pd.DataFrame(out)], axis=1)


def results(B, H, side=.002, late=0):
    """net result of every paper trade: base and under every sale; for f3 also from the later purchase. A trade whose sale lies after the last session read is left out everywhere."""
    T, O, d = B.T, B.Of, B.dates; last = T - 1; g = lambda a, b: np.where(b <= last, net(O[np.minimum(a, last), H.j.values], O[np.minimum(b, last), H.j.values], side), np.nan); a = H.d1.values + late; R = {"base": g(a, H.d1.values + HOLD + late)}
    for k in SELL: R[k] = g(a, H[k].values + late)
    b = np.where(H.f3_i.values >= 0, H.f3_i.values + 1 + late, last + 1); R["f3"] = np.where(H.f3.values, g(b, b + HOLD), np.nan); R = pd.DataFrame(R); R["i"], R["j"], R["y"] = H.i, H.j, pd.DatetimeIndex(d[H.i.values]).year; R["vol"] = np.nan_to_num(B.VOL[H.i.values, H.j.values], nan=-9.); R["done"] = H.d1.values + LONG + late <= last; return R


def differences(H, R, y0, y1):
    """one row for every trade, kept trade or full evening that a helper changes the answer for: year, helper, difference, weight"""
    ok = np.isfinite(R.base.values) & (R.y.values >= y0) & (R.y.values <= y1); o = []
    for k in SELL: g = ok & np.isfinite(R[k].values) & (R.done.values if k == "x4" else True); o += [(y, k, d, 1.) for y, d in zip(R.y.values[g], (R[k] - R.base).values[g])]
    for y in np.unique(R.y.values[ok]):
        a = ok & (R.y.values == y); m = R.base.values[a].mean()
        for k in ("f1", "f2"):
            z = a & H[k].values
            if z.any(): o.append((y, k, R.base.values[z].mean() - m, float(a.sum())))
        z = a & H.f3.values & np.isfinite(R.f3.values)
        if z.any(): o.append((y, "f3", R.f3.values[z].mean() - m, float(a.sum())))
    Z = pd.DataFrame(dict(i=R.i, y=R.y, base=R.base, vol=R.vol, **{k: H[k] for k in ORDER}))[ok]
    for i, g in Z.groupby("i"):
        if len(g) > 2:
            b = g.nlargest(2, "vol").base.mean(); o += [(int(g.y.iloc[0]), k, g.nlargest(2, k).base.mean() - b, 2.) for k in ORDER]
    return pd.DataFrame(o, columns=["y", "k", "d", "w"])


def summary(D, least=10):
    """per helper: mean of the yearly averages, t over the years, years above 0"""
    o = {}
    for k in ALL:
        g = D[D.k == k]; w = g.groupby("y").w.sum(); m = (g.d * g.w).groupby(g.y).sum() / w; m = m[w >= least]
        o[k] = dict(diff=100 * m.mean(), t=m.mean() / m.std(ddof=1) * np.sqrt(len(m)) if len(m) > 2 else np.nan, years=int(len(m)), up=int((m > 0).sum()), n=float(g.w.sum()))
    return o


def accounts(B, H, gated, start, end, side=.002, late=0, which=ALL):
    """whole accounts: 10 places of 2.5%, at most 2 buys a day -> growth, worst fall, growth per worst fall, trades"""
    import leaders as LD; T, N = B.T, B.N; X = np.zeros((T, N), bool); X[H.i.values, H.j.values] = True; vol = np.nan_to_num(B.VOL, nan=-9e9); o = {}
    for k in ["base"] + list(which):
        c, r, x, cap = X, vol, None, HOLD
        if k in ORDER: r = np.full((T, N), -1e9); r[H.i.values, H.j.values] = H[k].values
        elif k in ("f1", "f2"): z = H[k].values; c = np.zeros((T, N), bool); c[H.i.values[z], H.j.values[z]] = True
        elif k == "f3": z = H.f3.values; c = np.zeros((T, N), bool); c[H.f3_i.values[z], H.j.values[z]] = True
        elif k in SELL:
            x = np.zeros((T, N), bool); e = H[k].values - 1; z = e < T; x[e[z], H.j.values[z]] = True; cap = LONG if k == "x4" else HOLD
        eq, _, tr, _ = LD.run(B, [dict(cand=c, rank=r, exit=x, cap=cap, slots=10, w=.025, per_day=2)], start=start, end=end, side=side, late=late); eq = eq.loc[start:end].dropna(); y = (eq.index[-1] - eq.index[0]).days / 365.25; g = (eq.iloc[-1] / eq.iloc[0]) ** (1 / y) - 1; dd = (1 - eq / eq.cummax()).max()
        o[k] = dict(growth=100 * g, fall=100 * dd, per=g / max(dd, 1e-4), trades=int(len(tr)), avg=100 * tr.net.mean() if len(tr) else np.nan)
    return o


# ------------------------------------------------------------------ the markets
def country(mk, weight=True):
    import world152 as W2, clean107 as CL
    q = CL.panel(W2.FOLD[mk], drop=W2.DROP, end=END)                             # None: fewer than 12 shares with enough history
    if q is None or q["C"] is None: return None
    C = q["C"]
    f = lambda k: q[k].reindex(index=C.index, columns=C.columns).astype(float); el = q["elig"].reindex(index=C.index, columns=C.columns).fillna(False).astype(bool); sun = (C.index.dayofweek == 6).mean() > .05
    return Book(C=C.astype(float), O=f("O"), elig=el, week="W-THU" if sun else "W-FRI"), F.World(f("O").values, f("H").values, f("L").values, C.values.astype(float), (f("V") * C).values, el.values, C.index, None, weight=weight, which=["m", "q", "b", "k"])


def library_(weight=True):
    import library as LB; D = LB.panel(start="2001-01-01", end="2019-12-31"); B = Book(C=D["C"], O=D["O"], elig=D["elig"], week="W-THU"); f = lambda k: D[k].reindex(index=D["C"].index, columns=D["C"].columns).values.astype(float); return B, F.World(f("O"), f("H"), f("L"), f("C"), f("VAL"), D["elig"].values.astype(bool), D["C"].index, None, weight=weight, which=["m", "q", "b", "k"])


def live_(weight=True):
    """the live book with its gates, and the same shares and sessions of the frozen research table with volume"""
    os.environ["R147_OPEN"] = "1" if OPEN else "0"; from back147 import P; B = LV.book(); D = P("live"); al = lambda X, fill=np.nan: pd.DataFrame(X, index=D.dates, columns=D.cols).reindex(index=B.dates, columns=B.cols, fill_value=fill).values
    return B, F.World(al(D.O).astype(float), al(D.H).astype(float), al(D.L).astype(float), al(D.C).astype(float), al(D.V).astype(float), al(D.el, False).astype(bool), B.dates, None, weight=weight, which=["m", "q", "b", "k"])


def one(a):
    mk, weight = a; t = time.time(); m = country(mk, weight)
    if m is None: return mk, None, 0, 0
    B, W = m; H = helpers(B, W, papers(B, False), weight)
    if not len(H): return mk, None, 0, 0
    R = results(B, H); return mk, differences(H, R, 2004, 2019), int(np.isfinite(R.base[(R.y >= 2004) & (R.y <= 2019)]).sum()), round(time.time() - t, 1)


def save(name, o): json.dump(o, open(os.path.join(HERE, name + ".json"), "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
def table(S, more=None): [print(f"  {k}  {v['diff']:+.2f} (t {v['t']:+.1f}), {v['up']} of {v['years']} years above 0" + (f"; above 0 in {more[k][0]} of {more[k][1]} countries" if more else "")) for k, v in S.items()]


if __name__ == "__main__":
    what = sys.argv[1]; weight = "plain" not in sys.argv; tag = "" if weight else "_plain"; t0 = time.time()
    if what == "world":
        from concurrent.futures import ProcessPoolExecutor; import world152 as W2
        with ProcessPoolExecutor(3) as ex: Z = list(ex.map(one, [(m, weight) for m in W2.FOLD]))
        A = pd.concat([d.assign(mk=m) for m, d, n, s in Z if d is not None], ignore_index=True); n = {m: k for m, d, k, s in Z}; big = [m for m in n if n[m] >= 20]; S = summary(A); M = {}
        for k in ALL: g = A[(A.k == k) & A.mk.isin(big)]; m = (g.d * g.w).groupby(g.mk).sum() / g.groupby("mk").w.sum(); M[k] = (int((m > 0).sum()), int(len(m)))
        print("41 other countries, 2004-19, price only.", sum(n.values()), "paper trades in", sum(v > 0 for v in n.values()), "countries,", len(big), "with 20 or more"); table(S, M); save("practice154_world" + tag, dict(trades=n, helpers={k: dict(S[k], countries=M[k]) for k in ALL}))
    else:
        B, W = library_(weight) if what == "saudi" else live_(weight); gated = what == "live"; a, b = ("2004-01-01", "2019-12-31") if what == "saudi" else ("2013-01-01", "2019-12-31"); H = helpers(B, W, papers(B, gated), weight); R = results(B, H); k = (H.d1.values + HOLD < np.searchsorted(B.dates.values, np.datetime64(b), side="right")); y0 = int(a[:4])      # only trades sold before the practice years end
        D = differences(H[k].reset_index(drop=True), R[k].reset_index(drop=True), y0, 2019); S = summary(D, least=10 if what == "saudi" else 4); ac = accounts(B, H, gated, a, b); print(what, a[:4], "-", b[:4], int(np.isfinite(R.base[k & (R.y >= y0)]).sum()), "paper trades"); table(S)
        for q, v in ac.items(): print(f"  account {q:5s} {v['growth']:+.2f}% a year, worst fall {v['fall']:.1f}, per fall {v['per']:.2f}, {v['trades']} trades, average {v['avg']:+.2f}%")
        save("practice154_" + what + tag, dict(helpers=S, accounts=ac))
    print(round(time.time() - t0, 1), "s")
