"""Round 107 tools: fund panel (Yahoo, adjusted), reversal readings, an event table in which every day counts once.
The exam guard: nothing after 2019-12-31 is loaded unless R107_OPEN=1 is set (only the registered exam sets it)."""
import os, sys, glob, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("../../fable", "../r106", "."): sys.path.insert(0, os.path.join(HERE, _p))
DATA = os.path.join(os.path.dirname(os.environ.get("RE_WORK", ".").rstrip("/")), "r107", "funds"); CUT = "2019-12-31"
GROUPS = ("us_broad", "us_sector", "us_industry", "country", "bond", "commodity", "currency"); EQ = GROUPS[:4]


def _end(end):
    if os.environ.get("R107_OPEN") == "1": return end
    return CUT if end is None else min(str(end), CUT)


def panel(groups=GROUPS, end=None, minval=5e6, minage=250, clean=.6):
    """adjusted open, high, low, close (dates x funds), dollar value traded, eligibility known at each close, group of every fund."""
    end = _end(end); D = {}; G = {}
    for g in groups:
        for f in sorted(glob.glob(os.path.join(DATA, g, "*.csv"))):
            s = os.path.basename(f)[:-4]
            if s in D: continue
            d = pd.read_csv(f, index_col=0, parse_dates=True); d = d[~d.index.duplicated(keep="last")].sort_index().loc[:end]; d = d[(d.close > 0) & (d.adjclose > 0)]
            if len(d) < 60: continue
            k = d.adjclose / d.close; D[s] = pd.DataFrame(dict(o=d.open * k, h=d.high * k, l=d.low * k, c=d.adjclose, v=d.volume * d.close)); G[s] = g
    idx = D["SPY"].index if "SPY" in D else sorted(set().union(*[x.index for x in D.values()])); al = lambda q: pd.DataFrame({s: D[s][q] for s in D}).reindex(idx).astype(float)
    C, O, H, L, V = (al(q) for q in "cohlv"); O = O.where((O > 0) & ((O / C - 1).abs() < .5), C); H = pd.DataFrame(np.fmax(H, np.fmax(O, C)), idx, C.columns); L = pd.DataFrame(np.fmin(L.where(L > 0), np.fmin(O, C)), idx, C.columns)
    med = V.fillna(0).rolling(60, min_periods=40).median(); el = C.notna() & (C.notna().cumsum() >= minage) & (med >= minval)
    return dict(C=C, O=O, H=H, L=L, V=V, elig=el, group=pd.Series(G).reindex(C.columns))


def stretch(C, k, vol=60, clip=.25):
    """the last k sessions' move in units of the fund's own normal swing, measured before those k sessions."""
    r = np.log(C).diff().clip(-clip, clip); sd = r.rolling(vol, min_periods=int(.66 * vol)).std(); return r.rolling(k, min_periods=max(1, int(.8 * k))).sum() / (sd.shift(k) * np.sqrt(k))


def rsi(C, n=2):
    d = C.diff(); u = d.clip(lower=0).ewm(alpha=1 / n, adjust=False, min_periods=n * 5).mean(); w = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False, min_periods=n * 5).mean(); return 100 - 100 / (1 + u / w.where(w > 0))


def fwd(O, h, cost=.004):
    """bought at the next open, sold at the open h sessions later, after a round trip of `cost`."""
    return (O.shift(-1 - h) / O.shift(-1) - 1 - cost)


def daily(mask, F):
    """average result of the day's events: each day counts once."""
    x = F.where(mask); return x.mean(1).dropna()


def line(s, eras, lab="", n=None):
    """mean per event day, t-value over calendar months, event days a year, by era."""
    out = f"{lab:46s}"
    for nm, a, b in eras:
        q = s.loc[a:b]
        if len(q) < 8: out += f" | {nm} {'-':>6s}                "; continue
        m = q.groupby(q.index.to_period("M")); w = m.size(); mm = m.mean(); mu = q.mean(); se = np.sqrt((w ** 2 * (mm - mu) ** 2).sum()) / w.sum(); yrs = (pd.Timestamp(b) - pd.Timestamp(a)).days / 365.25
        out += f" | {nm} {100*mu:+5.2f}% t{mu/se:+4.1f} {100*(q>0).mean():3.0f}% {len(q)/yrs:4.0f}/y"
    return out


ERAS = [("00-07", "2000-01-01", "2007-12-31"), ("08-13", "2008-01-01", "2013-12-31"), ("14-19", "2014-01-01", "2019-12-31")]


def cached(name="design", **kw):
    """the panel, kept in a pickle. The design copy ends 2019-12-31; the open copy exists only once the exam is opened."""
    import pickle
    if name == "open" and os.environ.get("R107_OPEN") != "1": raise SystemExit("the exam years are closed: R107_OPEN is not set")
    f = os.path.join(os.path.dirname(DATA), f"panel_{name}.pkl")
    if not os.path.exists(f):
        if name == "design": kw = {**kw, "end": CUT}
        P = panel(**kw); pickle.dump(P, open(f, "wb"))
    P = pickle.load(open(f, "rb"))
    if name == "design": assert str(P["C"].index[-1].date()) <= CUT
    return P


def distinct(C, V, el, rho=.90, look=250, every="Q"):
    """Twins out: at the first session of every quarter the liquid funds are taken from the most traded down; one is kept only if its daily moves of
    the last `look` sessions correlate at most `rho` with those of every fund already kept. The list holds for the quarter (yesterday's data only)."""
    r = np.log(C).diff().clip(-.25, .25); val = V.fillna(0).rolling(60, min_periods=40).median(); T, N = C.shape; out = np.zeros((T, N), bool); q = C.index.to_period(every); starts = np.flatnonzero(np.r_[True, q[1:] != q[:-1]])
    R = r.values; E = el.values; W = val.values
    for a, b in zip(starts, np.r_[starts[1:], T]):
        i = a - 1
        if i < look: continue
        c = np.flatnonzero(E[i]); 
        if not len(c): continue
        c = c[np.argsort(-W[i, c], kind="stable")]; X = R[i - look + 1:i + 1, c]; X = np.where(np.isfinite(X), X, 0.); X = X - X.mean(0); s = np.sqrt((X ** 2).sum(0)); ok = s > 0; X = X / np.where(ok, s, 1); K = X.T @ X; keep = []
        for m in range(len(c)):
            if ok[m] and all(K[m, z] <= rho for z in keep): keep.append(m)
        out[a:b, c[keep]] = True
    return pd.DataFrame(out, C.index, C.columns) & el
