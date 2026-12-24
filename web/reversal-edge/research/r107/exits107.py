"""Round 107, step 13 (design years only): buy the dip in a leader, sell the rebound. Entry depth x leader line x exit line x longest hold, at 0.4% and 0.8% costs."""
import pool107 as P, brake107 as B, numpy as np, pandas as pd, sys, os, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
def variants(W):
    calm = W["MS"] > -.59; z3, z5, rk = W["z3"], W["z5"], W["mom6"]; wm, wf = B.world(W); ok = calm & (wm > -.59); A = dict(slots=20, w=.05, per_day=5); o = {}; C = pd.DataFrame(W["C"]); a5, a10 = [(C > C.rolling(k, min_periods=k - 1).mean()).values for k in (5, 10)]
    f = lambda c, x, cap, r=rk: W.eng(ok & c, r, cap, exit=x, **A); L = rk >= .8
    o["BASE z3<-1.5, leader .8, sell z3>1, max 20"] = f(L & (z3 <= -1.5), z3 > 1, 20)
    for e in (-1., -1.25, -1.75, -2., -2.5): o[f"  entry z3<{e}"] = f(L & (z3 <= e), z3 > 1, 20)
    for q in (.6, .7, .9): o[f"  leader line {q}"] = f((rk >= q) & (z3 <= -1.5), z3 > 1, 20)
    o["  leader by 12-1 months"] = f((W["mom12"] >= .8) & (z3 <= -1.5), z3 > 1, 20, W["mom12"]); o["  not a leader (.4-.8)"] = f((rk >= .4) & (rk < .8) & (z3 <= -1.5), z3 > 1, 20)
    for x in (0., .5, 1.5, 2.): o[f"  sell z3>{x}"] = f(L & (z3 <= -1.5), z3 > x, 20)
    for x in (.5, 1., 1.5): o[f"  sell z5>{x}"] = f(L & (z3 <= -1.5), z5 > x, 20)
    o["  sell above its 5-day average"] = f(L & (z3 <= -1.5), a5, 20); o["  sell above its 10-day average"] = f(L & (z3 <= -1.5), a10, 20)
    for c in (10, 15, 30, 40): o[f"  longest hold {c}"] = f(L & (z3 <= -1.5), z3 > 1, c)
    o["  entry z5<-1.5"] = f(L & (z5 <= -1.5), z3 > 1, 20); o["  entry z5<-1.5, sell z5>1, max 30"] = f(L & (z5 <= -1.5), z5 > 1, 30); o["  entry own z5<-1.5"] = f(L & (W["own5"] <= -1.5), z3 > 1, 20)
    o["  entry with close near the low (IBS<.3)"] = f(L & (z3 <= -1.5) & (W["ibs"] < .3), z3 > 1, 20); o["  wild half only"] = f(L & (z3 <= -1.5) & (W["volp"] >= .5), z3 > 1, 20); o["  order: biggest % drop"] = f(L & (z3 <= -1.5), z3 > 1, 20, -W["r3"]); o["  order: wildest"] = f(L & (z3 <= -1.5), z3 > 1, 20, W["vol"]); o["  order: random"] = f(L & (z3 <= -1.5), z3 > 1, 20, np.random.default_rng(3).random(z3.shape))
    o["  no world gate"] = W.eng(calm & L & (z3 <= -1.5), rk, 20, exit=z3 > 1, **A); o["  no weather gate at all"] = W.eng(L & (z3 <= -1.5), rk, 20, exit=z3 > 1, **A); o["  only in bad weather, any stock"] = W.eng(~calm & (z3 <= -1.5), -W["z3"], 20, exit=z3 > 1, **A); o["  only in bad weather, any stock, S<-1.5"] = W.eng(~calm & (z3 <= -1.5) & (W["S"] <= -1.5), -W["S"], 20, exit=z3 > 1, **A)
    return o
def job(a): s, nm, side = a; W, V = G[s]; return s, nm, side, P.row(nm, W.go(V[nm], side=side), wide=46)
if __name__ == "__main__":
    G = {}
    for s, mk in (("ALL 21", P.OLD), ("8 DEVELOPED", B.DEV)): W = P.World(mk); G[s] = (W, variants(W))
    J = [(s, nm, c) for s in G for nm in G[s][1] for c in (.002, .004)]
    with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex: R = {(s, n, c): x for s, n, c, x in ex.map(job, J)}
    for s in G:
        print(f"== {s}: one account, 20 places of 5% | at 0.4% a round trip, then growth/fall 2004-19 at 0.8%\n" + " " * 46 + " ".join(f"{e[0]:>10s}" for e in P.ER))
        for nm in G[s][1]: x = R[(s, nm, .004)]; print(R[(s, nm, .002)] + "  || 0.8%:" + x[46 + 4 * 11:46 + 5 * 11])
