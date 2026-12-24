"""Round 107, step 11 (design years only): the calm-weather dip book as ONE account over all 21 markets: which dips first, how many places, how long to hold."""
import pool107 as P, numpy as np, sys, os
from concurrent.futures import ProcessPoolExecutor
W = None


def cands(W):
    calm = W["MS"] > -.59; z3 = W["z3"]; L6 = W["mom6"] >= .8; o = {}
    o["base"] = calm & L6 & (z3 <= -1.5); o["top tenth"] = calm & (W["mom6"] >= .9) & (z3 <= -1.5); o["wild half"] = o["base"] & (W["volp"] >= .5); o["ibs<.3"] = o["base"] & (W["ibs"] < .3); o["both lists"] = o["base"] & (W["mom12"] >= .8)
    o["tenth+wild"] = o["top tenth"] & (W["volp"] >= .5); o["tenth+ibs"] = o["top tenth"] & (W["ibs"] < .3); o["z3<-2"] = calm & L6 & (z3 <= -2); return o


def ranks(W): return {"deepest z3": -W["z3"], "biggest % drop": -W["r3"], "best momentum": W["mom6"], "wildest": W["vol"], "random": np.random.default_rng(7).random(W["z3"].shape)}


def job(a):
    nm, c, rk, h, sl, pd_ = a; r = W.go(W.eng(cands_[c], ranks_[rk], h, slots=sl, w=1 / sl, per_day=pd_)); return P.row(nm, r)


if __name__ == "__main__":
    W = P.World(P.OLD); cands_ = cands(W); ranks_ = ranks(W); J = []
    for rk in ranks_: J.append((f"base, {rk} first, hold 10, 20 places", "base", rk, 10, 20, 5))
    for c in cands_: J.append((f"{c}, biggest % drop, hold 10, 20 places", c, "biggest % drop", 10, 20, 5))
    for h in (3, 5, 7, 15, 20, 30): J.append((f"base, biggest % drop, hold {h}, 20 places", "base", "biggest % drop", h, 20, 5))
    for h in (3, 5, 7, 15, 20, 30): J.append((f"base, best momentum, hold {h}, 20 places", "base", "best momentum", h, 20, 5))
    for sl, p in ((10, 3), (15, 4), (30, 8), (40, 10)): J.append((f"base, biggest % drop, hold 10, {sl} places", "base", "biggest % drop", 10, sl, p))
    print(f"one account, {len(W.names)} stocks of 21 markets, 0.4% a round trip, money at work up to 100%\n" + " " * 56 + " ".join(f"{e[0]:>10s}" for e in P.ER))
    import multiprocessing as mp
    with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex:
        for x in ex.map(job, J): print(x, flush=True)
