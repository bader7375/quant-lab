"""Round 108, step 13 (opened data, US 1980-2026): more trades for the same risk? Longer lists with more and smaller places. Money cap for calm weather 40% (or 60%), bad weather 50% (or 25%).
python3 places108.py <list>"""
import guard108 as G8, lab108 as L, numpy as np, pandas as pd, sys, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
import sim106 as S
C = {"calm 8 x 5%, bad 20 x 2.5%": dict(slots=8), "calm 16 x 2.5%, bad 20 x 2.5%": dict(slots=16, w=.025), "calm 16 x 2.5% 4 a day, bad 20 x 2.5%": dict(slots=16, w=.025, per_day=4), "calm 24 x 2.5%, bad 20 x 2.5%": dict(slots=24, w=.025), "calm 24 x 2.5% 5 a day, bad 20 x 2.5%": dict(slots=24, w=.025, per_day=5), "calm 20 x 2%, bad 20 x 2%": dict(slots=20, w=.02, w2=.02), "calm 30 x 2% 5 a day, bad 30 x 2% 3 a day": dict(slots=30, w=.02, per_day=5, slots2=30, w2=.02, per_day2=3),
     "calm 8 x 10%, bad 20 x 5%": dict(slots=8, w=.10, w2=.05), "calm 16 x 5%, bad 20 x 5%": dict(slots=16, w2=.05), "calm 8 x 7.5%, bad 20 x 3.75%": dict(slots=8, w=.075, w2=.0375), "calm 12 x 5%, bad 20 x 3.75%": dict(slots=12, w2=.0375)}
def one(k): e, i, t = W.go(L.book(W, FR, **C[k]), start="1980-01-01"); return k, e, i, t
def line(n, k, e, i, t):
    q = [S.perf(e, a, b) for _, a, b in G8.E4]; m = np.log(e.dropna()).resample("ME").last().diff().dropna(); y = e.resample("YE").last().pct_change().dropna()
    return f"{n:4d} list  {k:44s} " + " ".join(f"{100*x['g']:+5.1f}/{100*x['dd']:4.1f}" for x in q) + f" | Sharpe {m.mean()/m.std()*12**.5:4.2f} | {len(t)/46.98:3.0f}/y {100*(t.net>0).mean():2.0f}% {100*t.net.mean():+5.2f}% use {100*float(i.mean()):2.0f}% most {100*float(i.max()):3.0f}% | worst year {100*y.min():+5.1f}% losing years {(y<0).sum()} | falls " + " ".join(f"{c}: {G8.fall(e, a, b):4.1f}" for c, a, b in G8.CR)
if __name__ == "__main__":
    n = int(sys.argv[1]); W, FR = G8.lworld(n if n else None) if n else G8.lworld(1000); print(" " * 56 + " ".join(f"{e[0]:>10s}" for e in G8.E4))
    with ProcessPoolExecutor(3, mp_context=mp.get_context("fork")) as ex: print("\n".join(line(n, *r) for r in ex.map(one, C)))
