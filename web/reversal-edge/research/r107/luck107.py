"""Round 107, step 23 (design years only): against luck. 200 accounts that buy OTHER stocks on the same days as the rule, the same number, sold after the same number of days as the rule's own trades.
Two kinds of luck: any eligible stock of the same market; any LEADER of the same market (so only the dip is left out)."""
import pool107 as P, brake107 as B, saudi107 as SD, final107 as F7, numpy as np, pandas as pd, sys, os, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
import sim106 as S
RULE = dict(per_day=3, per_day2=2)


def swap(W, tr, pool, seed):
    """the rule's trades with the stock replaced by a random one of the same market out of `pool` on the signal day; same buy day, same sale day, same size. Mean trade and the account's yearly growth (same money used every day)."""
    rng = np.random.default_rng(seed); Of, Cl = W.pan["Of"], W.pan["Cl"]; net = np.full(len(tr), np.nan); i, j, d1, xo, e = (tr[k].values for k in ("i", "j", "d1", "xo", "xe"))
    for q in range(len(tr)):
        c = np.flatnonzero(pool[i[q]] & (W.mk == W.mk[j[q]]) & np.isfinite(Cl[d1[q]]) & np.isfinite(Of[e[q]]))
        if len(c): z = rng.choice(c); net[q] = Of[e[q], z] * .998 / (Of[d1[q], z] * 1.002) - 1
    return net


def job(a):
    s, kind, seed = a; W, tr, pools = G[s]; n = swap(W, tr, pools[kind], seed); y = W.dates.year.values[tr.d1.values]; per = [(2004, 2008), (2009, 2012), (2013, 2016), (2017, 2019), (2004, 2019)]
    return s, kind, [np.nansum(n[(y >= a) & (y <= b)] * tr.w.values[(y >= a) & (y <= b)]) / (b - a + 1) for a, b in per] + [np.nanmean(n)]


if __name__ == "__main__":
    ms, _ = SD.fundworld(); G = {}
    for s, mk in (("ALL 21", P.OLD), ("8 DEVELOPED", B.DEV)):
        W = P.World(mk); g = F7.gate(W, ms); eq, inv, tr = W.go(F7.book(W, g, **RULE)); tr["xe"] = np.where(tr.xo > 0, tr.xo, len(W.dates) - 1); el = W["el"]; G[s] = (W, tr, {"any stock": el, "any leader": el & (W["mom6"] >= .8), "any leader without the dip": el & (W["mom6"] >= .8) & (W["z3"] > -.5)})
    J = [(s, k, x) for s in G for k in G[s][2] for x in range(100)]
    with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex: R = list(ex.map(job, J, chunksize=5))
    lab = ["04-08", "09-12", "13-16", "17-19", "04-19", "mean trade"]
    for s in G:
        W, tr, _ = G[s]; y = W.dates.year.values[tr.d1.values]; me = [(tr.net * tr.w)[(y >= a) & (y <= b)].sum() / (b - a + 1) for a, b in ((2004, 2008), (2009, 2012), (2013, 2016), (2017, 2019), (2004, 2019))] + [tr.net.mean()]
        print(f"== {s}: money made a year (share of the account, no compounding), and the mean trade | " + "  ".join(lab)); print(f"{'the rule':28s} " + " ".join(f"{100*x:+7.2f}" for x in me))
        for k in G[s][2]:
            x = np.array([r for q, kk, r in R if q == s and kk == k]); print(f"{k:28s} " + " ".join(f"{100*v:+7.2f}" for v in x.mean(0)) + "  | best of 100: " + " ".join(f"{100*v:+7.2f}" for v in x.max(0)) + "  | the rule beats " + " ".join(f"{100*(x[:, c] < me[c]).mean():.0f}%" for c in range(6)))
