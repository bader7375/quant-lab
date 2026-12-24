"""Round 107, step 19 (design years only): making it simple. One exit for every trade, flat half sizes in bad weather, buys a day, and what happens when the stocks move together (Europe only, Asia only)."""
import pool107 as P, brake107 as B, saudi107 as SD, numpy as np, pandas as pd, sys, os, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor


def book(W, gate, entry=-1.5, line=.8, sell=1., cap=20, slots=20, w=.05, per_day=5, storm=-2.22, w2=.025, slots2=20, per_day2=5, calm=-.59, risk=None, sell2=None, cap2=None, halves="both", rk="mom6"):
    """gate: the world gauge (days x 1). Returns the engines [calm half, bad-weather half]."""
    z3 = W["z3"]; ok = W["MS"] > calm; x = z3 > sell; vol = W["vol"]; e = []
    if halves in ("both", "calm"): e.append(W.eng(ok & (gate > calm) & (W[rk] >= line) & (z3 <= entry), W[rk], cap, slots=slots, w=w, per_day=per_day, exit=x))
    if halves in ("both", "bad"):
        k = dict(size=np.nan_to_num(w * np.clip(risk / np.where(vol > 0, vol, np.nan), .2, 1.), nan=0.)) if risk else {}
        e.append(W.eng(np.isfinite(W["MS"]) & ~ok & (W["S"] <= storm), -W["S"], cap2 or cap, slots=slots2, w=w2, per_day=per_day2, exit=(W["z5"] > sell2) if sell2 is not None else x, **k))
    return e


def gate(W, ms): return ms.reindex(W.dates.union(ms.index)).ffill().shift(1).reindex(W.dates).values[:, None]


V = {"complex: bad half 1% risk, sells z5>1, max 30": dict(risk=.010, sell2=1., cap2=30), "same exit for both, 1% risk sizes": dict(risk=.010), "SIMPLE: same exit, bad half flat 2.5%": {}, "  bad half flat 5%": dict(w2=.05), "  bad half 2 a day": dict(per_day2=2), "  calm half 3 a day": dict(per_day=3), "  3 and 2 a day": dict(per_day=3, per_day2=2), "  2 and 1 a day": dict(per_day=2, per_day2=1),
     "  10 places of 10% / 5%, 3 and 2 a day": dict(slots=10, w=.10, slots2=10, w2=.05, per_day=3, per_day2=2), "  15 places of 5%": dict(slots=15), "  12 places of 5%": dict(slots=12), "  calm half alone": dict(halves="calm"), "  bad half alone": dict(halves="bad"), "  longest hold 30": dict(cap=30), "  leaders by 12-1 months": dict(rk="mom12"), "  sell at +0.5": dict(sell=.5), "  sell at +1.5": dict(sell=1.5), "  dip -1.25": dict(entry=-1.25), "  dip -2": dict(entry=-2.), "  leader line .7": dict(line=.7), "  leader line .9": dict(line=.9), "  storm line -1.87": dict(storm=-1.87), "  storm line -2.62": dict(storm=-2.62), "  calm line 0": dict(calm=0.), "  calm line -1.18": dict(calm=-1.18)}
def job(a): s, nm, side = a; W, g = G[s]; return s, nm, side, P.row(nm, W.go(book(W, g, **V[nm]), side=side), wide=48)
if __name__ == "__main__":
    ms, _ = SD.fundworld(); G = {}
    for s, mk in (("ALL 21", P.OLD), ("8 DEVELOPED", B.DEV), ("EUROPE ONLY (uk, germany, france, switzerland)", ["uk", "germany", "france", "switzerland"]), ("ASIA ONLY (hongkong, china, taiwan, korea, japan)", ["hongkong", "china", "taiwan", "korea", "japan"])): W = P.World(mk); G[s] = (W, gate(W, ms))
    with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex: R = {(s, n, c): x for s, n, c, x in ex.map(job, [(s, n, c) for s in G for n in V for c in (.002, .004)])}
    for s in G: print(f"== {s}: {len(G[s][0].names)} stocks\n" + " " * 48 + " ".join(f"{e[0]:>10s}" for e in P.ER)); print("\n".join(R[(s, n, .002)] + "  || 0.8%:" + R[(s, n, .004)][48 + 44:48 + 55] for n in V))
