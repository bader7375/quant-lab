"""Round 107, step 15 (design years only): the bad-weather half with the rebound exit, and stop-losses / single-market behaviour of the calm half."""
import pool107 as P, brake107 as B, robust107 as RB, numpy as np, pandas as pd, sys, os, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
MKS = P.OLD


def fear_variants(W):
    f = W["MS"] <= -.59; z3, z5, S_, own60 = W["z3"], W["z5"], W["S"], W["own60"]; wm, wf = B.world(W); up5 = W["m5"] > 0; A = dict(slots=20, w=.05, per_day=5); vol = W["vol"]; g = lambda c, r, x, cap, **k: W.eng(f & c, r, cap, exit=x, **{**A, **k}); o = {}
    o["fear: S<-1.5 & z3<-1.5, sell z3>1, max 20"] = g((S_ <= -1.5) & (z3 <= -1.5), -S_, z3 > 1, 20)
    o["  S<-2.22, sell z3>1"] = g(S_ <= -2.22, -S_, z3 > 1, 20); o["  S<-2.22, sell z5>1, max 30"] = g(S_ <= -2.22, -S_, z5 > 1, 30); o["  S<-2.22, sell S>0, max 40"] = g(S_ <= -2.22, -S_, S_ > 0, 40); o["  S<-2.22, market up over 5 days, sell z5>1"] = g((S_ <= -2.22) & up5, -S_, z5 > 1, 30); o["  S<-1.5, market up over 5 days, sell z5>1"] = g((S_ <= -1.5) & up5, -S_, z5 > 1, 30)
    o["  own60<-2, sell z5>1, max 30"] = g(own60 <= -2, -own60, z5 > 1, 30); o["  own60<-2, z3<-1, sell z3>1"] = g((own60 <= -2) & (z3 <= -1), -own60, z3 > 1, 20); o["  own60<-2, S<-1.5, sell S>0, max 40"] = g((own60 <= -2) & (S_ <= -1.5), -own60, S_ > 0, 40)
    o["  leaders z3<-1.5, sell z3>1"] = g((W["mom12"] >= .8) & (z3 <= -1.5), -z3, z3 > 1, 20); o["  any z3<-2.5, sell z3>1"] = g(z3 <= -2.5, -z3, z3 > 1, 20); o["  any z3<-2.5, market falling hard (m5<-1)"] = g((z3 <= -2.5) & (W["m5"] <= -1), -z3, z3 > 1, 20)
    sz = np.nan_to_num(.05 * np.clip(.015 / np.where(vol > 0, vol, np.nan), .2, 1.), nan=0.); o["  S<-2.22, sell z5>1, equal risk"] = g(S_ <= -2.22, -S_, z5 > 1, 30, size=sz); o["  S<-1.5 & z3<-1.5, sell z3>1, equal risk"] = g((S_ <= -1.5) & (z3 <= -1.5), -S_, z3 > 1, 20, size=sz)
    return o


def job(a): s, nm = a; W, V = G[s]; return s, nm, P.row(nm, W.go(V[nm]), wide=46)


def single(mk):
    """one market, one account: 10 places of 10% and 20 of 5%, with the market's own gates only."""
    W = P.World([mk]); calm = W["MS"] > -.59; z3 = W["z3"]; L = W["mom6"] >= .8; b = calm & L & (z3 <= -1.5); out = {}; E = lambda c, **k: W.eng(c, W["mom6"], 20, exit=z3 > 1, **{**dict(slots=10, w=.10, per_day=3), **k})
    C = W["C"]; V = {"own calm gate, 10 x 10%": E(b), "no gate": E(L & (z3 <= -1.5)), "calm + 20-day brake -1.5": E(b & (W["m20"] > -1.5)), "calm + 20-day brake -1.0": E(b & (W["m20"] > -1.)), "calm above 0": E(b & (W["MS"] > 0)), "calm + world gate": E(b & (B.world(P.World(MKS))[0][np.isin(P.World(MKS).dates, W.dates)] > -.59)) if False else E(b), "20 x 5%": E(b, slots=20, w=.05, per_day=5), "leader line .7": E(calm & (W["mom6"] >= .7) & (z3 <= -1.5)), "leader line .6, z3<-1.25": E(calm & (W["mom6"] >= .6) & (z3 <= -1.25))}
    for nm, e in V.items(): eq, inv, tr = W.go(e); q = [P.S.perf(eq, a, b) for _, a, b in P.ER]; out[nm] = [(x["g"], x["dd"]) for x in q] + [len(tr) / 16, (tr.net > 0).mean(), tr.net.mean(), inv.loc["2004":].mean()]
    return mk, out


if __name__ == "__main__":
    G = {}
    for s, mk in (("ALL 21", P.OLD), ("8 DEVELOPED", B.DEV)): W = P.World(mk); G[s] = (W, fear_variants(W))
    with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex:
        R = list(ex.map(job, [(s, n) for s in G for n in G[s][1]])); Q = dict(ex.map(single, MKS))
    for s in G: print(f"== BAD WEATHER ONLY, {s}: 20 places of 5%\n" + " " * 46 + " ".join(f"{e[0]:>10s}" for e in P.ER)); print("\n".join(x for q, n, x in R if q == s))
    print("== CALM DIPS IN ONE MARKET AT A TIME: median growth/fall over markets [markets that made money]" ); 
    for grp, ms in (("21 markets", MKS), ("8 developed", B.DEV)):
        print(grp + " " * 25 + " ".join(f"{e[0]:>14s}" for e in P.ER))
        for nm in Q[MKS[0]]: x = [Q[m][nm] for m in ms]; print(f"{nm:34s} " + " ".join(f"{100*np.nanmedian([v[i][0] for v in x]):+5.1f}/{100*np.nanmedian([v[i][1] for v in x]):4.1f}[{sum(v[i][0]>0 for v in x):2d}]" for i in range(5)) + f" | {np.mean([v[5] for v in x]):3.0f}/y {100*np.mean([v[6] for v in x]):.0f}% {100*np.mean([v[7] for v in x]):+.2f}% use {100*np.mean([v[8] for v in x]):.0f}%")
