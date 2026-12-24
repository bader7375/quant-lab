"""Round 107, step 25 (design years only): the design again on repaired prices. If the find came from wrong dividend corrections it would shrink here."""
import data107 as D, pool107 as P, brake107 as B, saudi107 as SD, final107 as F7, numpy as np, pandas as pd, sys, os, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
R3 = dict(per_day=3, per_day2=2); V = {"RULE 3 + 2 a day": R3, "calm half alone": dict(R3, halves="calm"), "bad half alone": dict(R3, halves="bad"), "dip -1.25": dict(R3, entry=-1.25), "dip -2": dict(R3, entry=-2.), "leaders .7": dict(R3, line=.7), "leaders .9": dict(R3, line=.9), "sell +0.5": dict(R3, sell=.5), "sell +1.5": dict(R3, sell=1.5)}
def job(a): s, n, c, late = a; W, g = G[s]; return a, P.row(n, W.go(F7.book(W, g, **V[n]), side=c, late=late), wide=34)
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: list(ex.map(D.features, P.OLD))
    ms = D.gauge(); G = {}
    for s, mk in (("ALL 21", P.OLD), ("8 DEVELOPED", B.DEV)):
        W = P.World(mk); G[s + " | prices as Yahoo gives them"] = (W, F7.gate(W, ms)); W = P.World(mk, {m: D.features(m) for m in mk}); G[s + " | repaired, strict loader (real crashes stay in)"] = (W, F7.gate(W, ms))
    J = [(s, n, .002, 0) for s in G for n in V] + [(s, "RULE 3 + 2 a day", .004, 0) for s in G] + [(s, "RULE 3 + 2 a day", .002, 1) for s in G]
    with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex: Q = dict(ex.map(job, J))
    for s in G:
        print(f"== {s}: {len(G[s][0].names)} shares\n" + " " * 34 + " ".join(f"{e[0]:>10s}" for e in P.ER))
        for n in V: print(Q[(s, n, .002, 0)])
        print("0.8% a round trip:".ljust(34) + Q[(s, "RULE 3 + 2 a day", .004, 0)][34:]); print("a day late:".ljust(34) + Q[(s, "RULE 3 + 2 a day", .002, 1)][34:])
