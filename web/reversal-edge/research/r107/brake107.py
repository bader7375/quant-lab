"""Round 107, step 12 (design years only): cutting the fall of the dip book. Brakes, world weather, sizes, exits; all 21 markets, the 8 developed ones, and the median single market."""
import pool107 as P, numpy as np, pandas as pd, sys, os, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
DEV = ["australia", "canada", "france", "germany", "japan", "switzerland", "uk", "hongkong"]


def world(W):
    """world weather: the average market's day (each market once), read with the same 60- and 20-session gauges; yesterday's reading (time zones)."""
    m = pd.concat(W.m, axis=1).reindex(W.dates); w = m.mean(1); sd = w.rolling(60, min_periods=40).std(); a = w.rolling(60, min_periods=48).sum() / (sd.shift(60) * np.sqrt(60)); b = w.rolling(20, min_periods=16).sum() / (sd.shift(20) * np.sqrt(20)); return a.shift(1).values[:, None], b.shift(1).values[:, None]


def variants(W):
    calm = W["MS"] > -.59; lead = W["mom6"] >= .8; z3 = W["z3"]; base = calm & lead & (z3 <= -1.5); rk = W["mom6"]; wm, wf = world(W); N = z3.shape; o = {}; A = dict(slots=20, w=.05, per_day=5); m20, m5 = W["m20"], W["m5"]
    o["base (calm, leader, z3<-1.5, hold 10)"] = W.eng(base, rk, 10, **A)
    for x in (-1.5, -1.0, -.5, 0.): o[f"brake: market 20 days > {x}"] = W.eng(base & (m20 > x), rk, 10, **A)
    for x in (-.59, 0., .5): o[f"world 60 days > {x}"] = W.eng(base & (wm > x), rk, 10, **A)
    for x in (-1.5, -1., -.5): o[f"world 20 days > {x}"] = W.eng(base & (wf > x), rk, 10, **A)
    b2 = base & (m20 > -1.5) & (wm > -.59) & (wf > -1.5); o["all three brakes"] = W.eng(b2, rk, 10, **A); out = ~(calm & (m20 > -1.5)) | np.repeat((wm <= -.59) | (wf <= -1.5), N[1], 1)
    o["all three brakes, and sell when they close"] = W.eng(b2, rk, 10, exit=out, **A); o["market brakes only, sell when they close"] = W.eng(base & (m20 > -1.5), rk, 10, exit=~(calm & (m20 > -1.5)), **A)
    v = W["vol"]; 
    for t in (.015, .02, .025): o[f"three brakes + equal risk ({100*t:.1f}% a day)"] = W.eng(b2, rk, 10, size=np.nan_to_num(.05 * np.clip(t / np.where(v > 0, v, np.nan), .25, 1.5), nan=0.), **A)
    o["three brakes, sell when z3 > 0.5"] = W.eng(b2, rk, 20, exit=z3 > .5, **A); o["three brakes, sell when z3 > 1"] = W.eng(b2, rk, 20, exit=z3 > 1, **A); o["three brakes, sell when z5 > 1"] = W.eng(b2, rk, 30, exit=W["z5"] > 1, **A)
    o["three brakes, hold 5"] = W.eng(b2, rk, 5, **A); o["three brakes, hold 7"] = W.eng(b2, rk, 7, **A); o["three brakes, hold 15"] = W.eng(b2, rk, 15, **A); o["three brakes, hold 20"] = W.eng(b2, rk, 20, **A)
    o["three brakes, top tenth"] = W.eng(b2 & (rk >= .9), rk, 10, **A); o["three brakes, wild half"] = W.eng(b2 & (W["volp"] >= .5), rk, 10, **A); o["three brakes, max 3 a day"] = W.eng(b2, rk, 10, slots=20, w=.05, per_day=3); return o


def job(a):
    set_, nm = a; W, V = G[set_]; return set_, nm, P.row(nm, W.go(V[nm]))


if __name__ == "__main__":
    G = {}; 
    for s, mk in (("ALL 21", P.OLD), ("8 DEVELOPED", DEV)): W = P.World(mk); G[s] = (W, variants(W))
    J = [(s, nm) for s in G for nm in G[s][1]]
    with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex: R = list(ex.map(job, J))
    for s in G:
        print(f"== {s}: one account, 20 places of 5%, 0.4% a round trip\n" + " " * 56 + " ".join(f"{e[0]:>10s}" for e in P.ER)); print("\n".join(x for q, n, x in R if q == s))
