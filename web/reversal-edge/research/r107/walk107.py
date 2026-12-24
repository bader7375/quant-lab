"""Round 107, step 24 (design years only): the yearly re-choice. Every January the settings with the best growth-for-fall so far are chosen from 54 neighbours, and used for one year."""
import pool107 as P, brake107 as B, saudi107 as SD, final107 as F7, numpy as np, pandas as pd, sys, os, itertools, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
import sim106 as S
GRID = [dict(entry=e, line=l, sell=s, cap=c, per_day=3, per_day2=2) for e, l, s, c in itertools.product((-1.25, -1.5, -2.), (.7, .8, .9), (.5, 1., 1.5), (10, 20))]
def job(a): s, k, side = a; W, g = G[s]; return s, k, side, W.go(F7.book(W, g, **GRID[k]), side=side)[0]
if __name__ == "__main__":
    ms, _ = SD.fundworld(); G = {}
    for s, mk in (("ALL 21", P.OLD), ("8 DEVELOPED", B.DEV)): W = P.World(mk); G[s] = (W, F7.gate(W, ms))
    with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex: Q = {(s, k, c): e for s, k, c, e in ex.map(job, [(s, k, c) for s in G for k in range(len(GRID)) for c in (.002, .004)])}
    base = GRID.index(dict(entry=-1.5, line=.8, sell=1., cap=20, per_day=3, per_day2=2)); ER = [("08-12", "2008-01-01", "2012-12-31"), ("13-16", "2013-01-01", "2016-12-31"), ("17-19", "2017-01-01", "2019-12-31"), ("08-19", "2008-01-01", "2019-12-31")]
    for s in G:
        for c in (.002, .004):
            E = pd.DataFrame({k: Q[(s, k, c)] for k in range(len(GRID))}).dropna(); R = E.pct_change().fillna(0); w = pd.Series(0., E.index); ch = {}
            for Y in range(2008, 2020):
                past = E.loc[:f"{Y-1}-12-31"]; f = [S.perf(past[k], "2004-01-01", f"{Y-1}-12-31")["ratio"] for k in E]; k = int(np.argmax(f)); ch[Y] = GRID[k]; m = E.index.year == Y; w[m] = R.loc[m, k]
            wf = (1 + w).cumprod(); f = lambda e: " ".join(f"{100*q['g']:+5.1f}/{100*q['dd']:4.1f}" for q in (S.perf(e, a, b) for _, a, b in ER)); al = [S.perf(E[k], "2008-01-01", "2019-12-31") for k in E]
            print(f"{s:12s} costs {200*c:.1f}%: re-chosen every year {f(wf)} | the fixed rule {f(E[base])} | all 54 neighbours 08-19: growth {100*min(x['g'] for x in al):+.1f} to {100*max(x['g'] for x in al):+.1f}, middle {100*np.median([x['g'] for x in al]):+.1f}; fall middle {100*np.median([x['dd'] for x in al]):.1f}, worst {100*max(x['dd'] for x in al):.1f}")
            if c == .002: print("   chosen: " + " ".join(f"{Y}:{v['entry']}/{v['line']}/{v['sell']}/{v['cap']}" for Y, v in ch.items()))
