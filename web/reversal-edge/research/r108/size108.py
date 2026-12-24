"""Round 108, step 5 (opened data): does the rebound pay better in the most traded shares? US: trades of the exam sorted by how much money the share turns over; the rule on the N most traded.
Other countries: the most traded half of each market's list against the other half (their ranks and market readings made inside the half)."""
import lab108 as L, stress108 as ST, data107 as D, strict107 as ST2, pool107 as P, final107 as F7, numpy as np, pandas as pd, sys, os, glob, pickle, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
KEEP = os.path.join(D.ROOT, "feat108"); os.makedirs(KEEP, exist_ok=True); START = "2002-01-01"


def half(mk, which):
    """readings of one country with only its more ('hi') or less ('lo') traded half allowed. (The strict loader's panel, from the start of its files.)"""
    f = os.path.join(KEEP, f"{mk}_{which}.pkl")
    if os.path.exists(f): return pickle.load(open(f, "rb"))
    q = D.panel(mk); el = q["elig"]; val = (q["C"] * q["V"]).fillna(0).rolling(60, min_periods=40).median().where(el); r = val.rank(axis=1, ascending=False, pct=True); k = (r <= .5) if which == "hi" else (r > .5)
    X = P.readings(q["C"], q["O"], q["H"], q["L"], q["V"], el & k); pickle.dump(X, open(f, "wb")); return X


def us(top):
    f = os.path.join(KEEP, f"us_top{top}.pkl")
    if os.path.exists(f): return pickle.load(open(f, "rb"))
    X = ST.panel((), 20e6, top); pickle.dump(X, open(f, "wb")); return X


def run(a):
    nm, mks, which, kw = a; X = {m: (us(which) if m == "us" else half(m, which)) for m in mks}; W = P.World(mks, X); G = F7.gate(W, D.gauge()); r = W.go(L.book(W, G, **kw)); return L.line(nm, r[0], r[2], r[1])


if __name__ == "__main__":
    if sys.argv[1] == "make":
        with ProcessPoolExecutor(3, max_tasks_per_child=4) as ex: list(ex.map(half, *zip(*[(m, w) for m in D.NEW + P.OLD for w in ("hi", "lo")])))
        with ProcessPoolExecutor(2, max_tasks_per_child=1) as ex: list(ex.map(us, [100, 150, 200, 300, 400]))
    if sys.argv[1] == "table":
        J = [(f"US, {n} most traded: {t}", ["us"], n, k) for n in (100, 150, 200, 300, 400) for t, k in (("the rule", {}), ("calm half alone", dict(halves="calm")), ("bad half alone", dict(halves="bad")))] + [(f"{s}, {b}: {t}", m, w, k) for s, m in (("18 new", D.NEW), ("21 old", P.OLD)) for w, b in (("hi", "more traded half"), ("lo", "less traded half")) for t, k in (("the rule", {}), ("calm half alone", dict(halves="calm")), ("bad half alone", dict(halves="bad")))]
        with ProcessPoolExecutor(3, max_tasks_per_child=5) as ex: print(" " * 58 + " ".join(f"{e[0]:>10s}" for e in L.ERAS) + "\n" + "\n".join(ex.map(run, J)))
    if sys.argv[1] == "trades":
        tr = pickle.load(open(os.path.join(D.ROOT, "exam_us.pkl"), "rb"))["trades"]; val = {}; W = None
        for s in {x[3:] for x in tr.stock}: d = pd.read_csv(os.path.join(D.ST, "us", s + ".csv"), index_col=0, parse_dates=True); d = d[~d.index.duplicated(keep="last")].sort_index(); val[s] = (d.close * d.volume).rolling(60, min_periods=40).median()
        for f in glob.glob(os.path.join(D.ST, "us", "*.csv")):
            s = os.path.basename(f)[:-4]
            if s not in val and s not in D.DROP: d = pd.read_csv(f, index_col=0, parse_dates=True); d = d[~d.index.duplicated(keep="last")].sort_index(); val[s] = (d.close * d.volume).rolling(60, min_periods=40).median()
        R = pd.DataFrame({s: v.loc["2003":] for s, v in val.items()}).rank(axis=1, ascending=False); tr["rank"] = [R[x[3:]].asof(b - pd.Timedelta(days=1)) for x, b in zip(tr.stock, tr.buy)]; tr["era"] = np.select([tr.buy < "2013", tr.buy < "2020"], ["04-12", "13-19"], "20-26"); tr["size"] = pd.cut(tr["rank"], [0, 50, 100, 200, 300, 400, 600, 1000]).astype(str)
        B = ["(0.0, 50.0]", "(50.0, 100.0]", "(100.0, 200.0]", "(200.0, 300.0]", "(300.0, 400.0]", "(400.0, 600.0]", "(600.0, 1000.0]"]; b2 = {str(x) for x in tr["size"]}; B = sorted((x for x in b2 if x != "nan"), key=lambda z: float(z[1:].split(",")[0])) + ["all"]
        for k, nm in ((0, "calm half"), (1, "bad half")):
            print(f"US {nm}: mean trade after costs by how much the share is traded (rank by money turned over; number of trades)")
            for z in B: x = tr[(tr.k == k) & ((tr["size"] == z) | (z == "all"))]; print(f"  rank {z:16s} " + "  ".join(f"{e}: {100*y.mean():+5.2f}% ({len(y)})" for e in ("04-12", "13-19", "20-26", "all") for y in [x.net[(x.era == e) | (e == "all")]]))
