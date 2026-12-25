"""Round 128 tools: payouts and prices of Saudi shares (and, in the exam, Kuwait, Qatar and Dubai) as events around the dividend date D.  Nothing after 2019-12-31 is loaded unless R128_OPEN=1 is set."""
import os, sys, glob, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.environ["RE_WORK"].rstrip("/"); TOP = os.path.dirname(WORK); OPEN = os.environ.get("R128_OPEN") == "1"; END = "2026-12-24" if OPEN else "2019-12-31"; COST = .004
REIT = lambda s: s.isdigit() and 4330 <= int(s) <= 4350; FUND = lambda s: s.startswith("47") or s.startswith("94")


def saudi():
    sys.path.insert(0, os.path.join(HERE, "../r121")); import payouts121 as PO; D = {}; E = []; cnt = np.zeros(4, int)
    for f in sorted(glob.glob(f"{WORK}/edge26/data/d/*.SR.csv")):
        s = os.path.basename(f)[:-7]
        if FUND(s): continue
        d = pd.read_csv(f, index_col=0, parse_dates=True); d = d[~d.index.duplicated(keep="last")].sort_index().loc[:END]; d = d[(d.close > 0) & (d.adjclose > 0)]
        if len(d) < 60: continue
        f, kept, n = PO.once(d, PO.listed(f"{WORK}/edge26/data/div/{s}.SR.csv", END)); cnt += n; d["c"] = d.close * f; d["o"] = d.open.where(d.open > 0, d.close) * f; d["val"] = d.volume * d.close; D[s] = d; E += [(s, d.index[i], q) for i, q, _ in kept]
    P = pack(D, E, 3e6); P["fix"] = cnt.tolist(); return P


def pack(D, E, minval, el=None, tables=None):
    idx = sorted(set().union(*[x.index for x in D.values()])); al = lambda c: pd.DataFrame({s: D[s][c] for s in D}).reindex(idx); C, O, R, VAL = al("c"), al("o"), al("close"), al("val"); n = C.notna().sum(1); keep = n >= .3 * n.rolling(21, min_periods=1).median(); C, O, R, VAL = (x[keep] for x in (C, O, R, VAL))
    O = O.where((O / C - 1).abs() <= .25); O = O.fillna(C); j = (np.log(C.ffill()).diff().abs() > np.log(1.25)); val = VAL.fillna(0).rolling(60, min_periods=20).median(); e = C.notna() & (C.notna().cumsum() >= 120) & (val >= minval) if el is None else el[keep]
    Of = O.ffill(limit=5); m = (Of.shift(-1) / Of - 1).where(e & ~j & ~j.shift(-1).fillna(False)).clip(-.25, .25).mean(1).fillna(0).values                 # the market: the average share that can be traded, open to open
    return dict(d=C.index, s=list(C.columns), C=C.ffill().values, O=Of.values, raw=R.ffill().values, el=e.values, val=val.values, cum=np.r_[0, np.cumsum(np.log1p(m))], jump=j.values, E=pd.DataFrame(E, columns=["s", "date", "div"]).sort_values(["s", "date"]).reset_index(drop=True))


def events(P, first=(3, 1), last=(6, 30)):
    """one row a payout: D as a place in the calendar, yield on the close three sessions before, kind (assembly or board)."""
    E = P["E"].copy(); at = {s: i for i, s in enumerate(P["s"])}; o = []
    for s, g in E.groupby("s"):
        ds = g.date.values
        for x, v in zip(g.date, g["div"]):
            i = P["d"].searchsorted(x)
            if i < 25 or i + 3 >= len(P["d"]): continue
            n = int(((ds < np.datetime64(x)) & (ds >= np.datetime64(x - pd.Timedelta(days=330)))).sum()); j = at[s]; px = P["raw"][i - 3, j]; md = (x.month, x.day); o.append((s, j, i, x, v, v / px if px > 0 else np.nan, n, "assembly" if first <= md <= last and n <= 1 and not REIT(s) else "board", bool(P["d"][i] == x)))
    return pd.DataFrame(o, columns=["s", "j", "i", "date", "div", "y", "before", "kind", "exact"])


def trade(P, E, k, out, late=0, cost=COST):
    """buy at the open of D-k, sell at the open of D+out.  Only shares that could be traded at the close before the purchase, no broken price inside."""
    a = E.i.values - k + late; b = E.i.values + out; j = E.j.values; ok = P["el"][a - 1, j] & (b > a); r = P["O"][b, j] / P["O"][a, j] - 1; mk = np.exp(P["cum"][b] - P["cum"][a]) - 1; ok &= np.isfinite(r) & ~np.array([P["jump"][x:y + 1, z].any() for x, y, z in zip(a, b, j)])
    T = E.assign(a=a, b=b, r=(1 + r) * (1 - cost / 2) / (1 + cost / 2) - 1, m=mk)[ok].copy(); T["x"] = T.r - T.m; T["buy"] = P["d"][T.a.values]; return T


def tw(T, c="x"):
    """t-value counted by weeks: all payouts bought in one week together count as one surprise"""
    if len(T) < 5: return np.nan
    m = T[c].mean(); w = (T[c] - m).groupby(T.buy.dt.to_period("W-SAT")).sum(); return m / (np.sqrt((w ** 2).sum()) / len(T))


def gulf(mk):
    """Kuwait, Qatar or Dubai: round 121's cleaned prices, with every payout of the list counted exactly once (payouts121.py; see the correction in RESULTS.md)."""
    sys.path.insert(0, os.path.join(HERE, "../r121")); import lib121 as G, payouts121 as PO; assert G.OPEN == OPEN; Dd = {}; E = []; cnt = np.zeros(4, int)
    for p in sorted(glob.glob(os.path.join(G.RAW, "raw", mk, "*.csv"))):
        s = os.path.basename(p)[:-4]; d = G.read(p)
        if s in G.FUND or (d.volume > 0).sum() < 60: continue
        d = d[d.volume > 0].copy(); f, kept, n = PO.once(d, PO.listed(os.path.join(G.RAW, "div", f"{s}.csv"), END)); d["adjclose"] = d.close * f; cnt += n; E += [(s, d.index[i], q) for i, q, _ in kept]; c, _ = G.clean(d); c["val"] = c.volume * c.close * G.FX[mk]; Dd[s] = c
    idx = sorted(set().union(*[x.index for x in Dd.values()])); al = lambda k: pd.DataFrame({s: Dd[s][k] for s in Dd}).reindex(idx); C, V, SEG = al("c"), al("val"), al("seg"); bad = C.isna(); seg = SEG.ffill().fillna(0); age = C.notna().cumsum(); start = age.where(seg.diff().fillna(0) > 0).ffill().fillna(0)
    el = C.notna() & (age - start >= 250) & ((~bad).astype(float).rolling(60, min_periods=40).mean() >= .8) & (V.fillna(0).rolling(60, min_periods=40).median() >= 1e5); el = el & (el.sum(1) >= 10).values[:, None]
    P = pack(Dd, E, 0., el=el); P["fix"] = cnt.tolist(); return P
