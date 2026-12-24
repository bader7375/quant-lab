"""Round 109, line 7: no look-ahead, and a book that can be followed. python3 replay109.py trunc <evenings> | book <first day> <last day>"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../r108"))
import lab108 as L, stress108 as ST, data107 as D, clean107 as CL, pool107 as P, rebound109 as RB, numpy as np, pandas as pd, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
KEYS = ("el", "z3", "S", "mom6")
def full(): f = os.path.join(D.ROOT, "feat108", "us_top100.pkl"); import pickle; return pickle.load(open(f, "rb"))
def value(C):
    o = {}
    for s in C.columns: d = CL.read(os.path.join(D.ST, "us", s + ".csv")).loc["2002-01-01":]; d = d.loc[D.BAD[s]:] if s in D.BAD else d; o[s] = d.volume * d.close
    return pd.DataFrame(o).reindex(index=C.index, columns=C.columns).astype(float)
def trunc(day):
    y = ST.panel((), 20e6, 100, end=day); t = y["C"].index[-1]; com = [c for c in y["C"].columns if c in F_["C"].columns]; bad = {}
    for k in KEYS: u, v = y[k].loc[t, com].astype(float), F_[k].loc[t, com].astype(float); bad[k] = int((((u - v).abs() > 1e-4) | (u.isna() != v.isna())).sum())
    for k in ("MS",): bad[k] = int(abs(y[k].loc[t] - F_[k].loc[t]) > 1e-4)
    return str(t.date()), len(com) * len(KEYS) + 1, sum(bad.values()), int(y["el"].loc[t].sum())
def nights(a): return a[0], [RB.evening(C_.iloc[:t + 1], X_.iloc[:t + 1]) for t in range(*a)]


if __name__ == "__main__":
    F_ = full(); FK = mp.get_context("fork")
    if sys.argv[1] == "trunc":
        ix = F_["C"].index; ix = ix[ix >= "2004-06-01"]; days = [str(pd.Timestamp(d).date()) for d in np.random.default_rng(109).choice(ix.values, int(sys.argv[2]), replace=False)]
        with ProcessPoolExecutor(3, mp_context=FK) as ex: R = list(ex.map(trunc, days))
        print(f"cut files: {len(R)} random evenings ({', '.join(sorted(r[0] for r in R))}), {sum(r[1] for r in R)} readings, {sum(r[2] for r in R)} different")
    else:
        a, b = sys.argv[2:4]; C_ = F_["C"].loc[:b]; X_ = value(C_); W = P.World(["us"], {"us": F_}); G = np.full((len(W.dates), 1), 9.); i0, i1 = W.dates.searchsorted(pd.Timestamp(a)), W.dates.searchsorted(pd.Timestamp(b), side="right"); t0 = C_.index.get_loc(W.dates[i0]); cuts = np.linspace(t0, len(C_), 65).astype(int)
        with ProcessPoolExecutor(4, mp_context=FK) as ex: E = [e for _, o in sorted(ex.map(nights, list(zip(cuts[:-1], cuts[1:]))), key=lambda z: z[0]) for e in o]
        for nm, kw, pl, sz in (("THE RULE, 8 x 5% and 20 x 2.5%", dict(slots=8), (8, 20), (.05, .025)), ("twice the size, 8 x 10% and 20 x 5%", dict(slots=8, w=.10, w2=.05), (8, 20), (.10, .05)), ("round 108, 20 x 5% and 20 x 2.5%", {}, (20, 20), (.05, .025))):
            eq, inv, tr = W.go(L.book(W, G, **kw), start=a, end=b); d = RB.Desk(pl, sz); Of, Cl, Cf = W.pan["Of"], W.pan["Cl"], W.pan["Cf"]
            for q, t in enumerate(range(i0, i1)): d.morning(t, Of[t], np.isfinite(Cl[t])); d.night(t, Cf[t], E[q])
            A = {(h, j, x, y) for h, j, x, y, _ in d.trades}; B = {(int(x.k), int(x.j), int(x.d1), int(x.xo)) for x in tr.itertuples() if x.xo > 0}; h = pd.Series(dict(d.hist)); h.index = W.dates[h.index]
            print(f"{nm}, {a} to {b}: {i1-i0} evenings; trades by hand {len(A)}, in the test {len(B)}, the same {len(A & B)}; largest difference between the two accounts {float((h / eq.reindex(h.index) - 1).abs().max()):.1e}")
