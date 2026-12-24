"""Round 107, step 17 (design years only): both halves in one account. Calm: the leader's dip. Bad weather: the deep fall, at smaller sizes."""
import pool107 as P, brake107 as B, robust107 as RB, numpy as np, pandas as pd, sys, os, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
def fear(W, line=-2.22, sell=1., cap=30, w=.05, slots=20, per_day=5, z3in=None, m5=None, risk=.015, deep=None):
    f = W["MS"] <= -.59; vol = W["vol"]; c = f & (W["S"] <= line)
    if z3in is not None: c = c & (W["z3"] <= z3in)
    if m5 is not None: c = c & (W["m5"] <= m5)
    if deep is not None: c = c & (W["MS"] <= deep)
    k = dict(size=np.nan_to_num(w * np.clip(risk / np.where(vol > 0, vol, np.nan), .2, 1.), nan=0.)) if risk else {}
    return W.eng(c, -W["S"], cap, slots=slots, w=w, per_day=per_day, exit=W["z5"] > sell, **k)
def variants(W):
    c = RB.rule(W); o = {"calm half alone": [c]}
    o["bad-weather half alone (S<-2.22, equal risk)"] = [fear(W)]; o["both"] = [c, fear(W)]
    o["both, bad half 10 places"] = [c, fear(W, slots=10, per_day=2)]; o["both, bad half 2 a day, 20 places"] = [c, fear(W, per_day=2)]; o["both, bad half 1 a day, 20 places"] = [c, fear(W, per_day=1)]
    o["both, bad half risk 1.0%"] = [c, fear(W, risk=.010)]; o["both, bad half risk 0.75%"] = [c, fear(W, risk=.0075)]
    o["both, bad half S<-2.5"] = [c, fear(W, line=-2.5)]; o["both, bad half S<-1.87"] = [c, fear(W, line=-1.87)]; o["both, bad half S<-1.5 & z3<-1.5"] = [c, fear(W, line=-1.5, z3in=-1.5)]; o["both, bad half on hard-falling days (m5<-1)"] = [c, fear(W, m5=-1)]; o["both, bad half only in storms (M<-1.18)"] = [c, fear(W, deep=-1.18)]; o["both, bad half sells z5>0.5"] = [c, fear(W, sell=.5)]; o["both, bad half sells z5>1.5"] = [c, fear(W, sell=1.5)]
    o["calm half with 30 places of 5% (never more than cash)"] = [RB.rule(W, slots=20)]; return o
def job(a): s, nm, side = a; W, V = G[s]; return s, nm, side, P.row(nm, W.go(V[nm], side=side), wide=50)
if __name__ == "__main__":
    G = {}
    for s, mk in (("ALL 21", P.OLD), ("8 DEVELOPED", B.DEV)): W = P.World(mk); G[s] = (W, variants(W))
    with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex: R = {(s, n, c): x for s, n, c, x in ex.map(job, [(s, n, c) for s in G for n in G[s][1] for c in (.002, .004)])}
    for s in G: print(f"== {s}\n" + " " * 50 + " ".join(f"{e[0]:>10s}" for e in P.ER)); print("\n".join(R[(s, n, .002)] + "  || 0.8%:" + R[(s, n, .004)][50 + 44:50 + 55] for n in G[s][1]))
