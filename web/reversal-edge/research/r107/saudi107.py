"""Round 107, step 18 (design years only): (1) the two-weather rule in Saudi, with the learned ranker as the leader list; (2) the world gate read from US-listed country and sector funds instead of 21 markets."""
import pool107 as P, brake107 as B, robust107 as RB, both107 as BO, lib107 as M, fbooks107 as FB, numpy as np, pandas as pd, sys, os, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor


def saudi():
    import r106; X = RB.saudi_feats(); L = r106.library_book(); q = pd.DataFrame(L.PCT, L.dates, X["C"].columns if len(X["C"].columns) == L.PCT.shape[1] else L.C.columns).reindex(index=X["C"].index, columns=X["C"].columns); W = P.World(["saudi"], {"saudi": X}, start="2002-06-01")
    W.A["rk"] = q.where(X["el"]).rank(axis=1, pct=True).reindex(W.dates).values; return W


def sv(W):
    calm = W["MS"] > -.59; z3, z5, rk, S_, hi = W["z3"], W["z5"], np.nan_to_num(W["rk"], nan=-1.), W["S"], W["hi"]; A = dict(slots=10, w=.10, per_day=3); E = lambda c, x, cap, r=rk: W.eng(calm & c, r, cap, exit=x, **A); o = {}
    o["6m leaders, z3<-1.5, sell z3>1, max 20"] = E((W["mom6"] >= .8) & (z3 <= -1.5), z3 > 1, 20, W["mom6"])
    for q in (.7, .8, .9): o[f"ranker {q}, z3<-1.5, sell z3>1, max 20"] = E((rk >= q) & (z3 <= -1.5), z3 > 1, 20)
    o["ranker .8, z3<-1, sell z3>1, max 20"] = E((rk >= .8) & (z3 <= -1), z3 > 1, 20); o["ranker .8, z3<-1, sell z3>1, max 40"] = E((rk >= .8) & (z3 <= -1), z3 > 1, 40); o["ranker .8, z3<-1, sell when ranker<.5"] = E((rk >= .8) & (z3 <= -1), rk < .5, 60)
    o["ranker .9, no dip needed, sell when ranker<.5"] = E(rk >= .9, rk < .5, 60); o["ranker .8, near high 10%, z3<-1, sell z3>1, max 40"] = E((rk >= .8) & (hi >= -.10) & (z3 <= -1), z3 > 1, 40); o["ranker .8, near high 10%, z3<-.5, max 40"] = E((rk >= .8) & (hi >= -.10) & (z3 <= -.5), z3 > 9, 40)
    st = W["MS"] <= -1.18; vol = W["vol"]; sz = lambda w, r: np.nan_to_num(w * np.clip(r / np.where(vol > 0, vol, np.nan), .2, 1.), nan=0.); g = lambda c, r, x, cap, **k: W.eng(st & c, r, cap, exit=x, **{**dict(slots=10, w=.10, per_day=2), **k})
    o["storm S<-2.22, sell z5>1, max 30"] = g(S_ <= -2.22, -S_, z5 > 1, 30); o["storm S<-2.22, hold 40"] = g(S_ <= -2.22, -S_, None, 40); o["storm S<-2.22 & ranker>.5, hold 40"] = g((S_ <= -2.22) & (rk >= .5), -S_, None, 40); o["storm S<-2.22 & ranker>.5, sell z5>1, max 40"] = g((S_ <= -2.22) & (rk >= .5), -S_, z5 > 1, 40); o["storm S<-2.22 & ranker>.5, sell S>0, max 60"] = g((S_ <= -2.22) & (rk >= .5), -S_, S_ > 0, 60)
    o["storm S<-2.22 & ranker>.8, hold 40"] = g((S_ <= -2.22) & (rk >= .8), rk, None, 40); return o


def fundworld():
    x = FB.F(groups=M.EQ); return pd.Series(np.asarray(x.MS), x.dates), x.m


def job(a): s, nm = a; W, V = G[s]; return s, nm, P.row(nm, W.go(V[nm]), wide=52)


if __name__ == "__main__":
    G = {}; W = saudi(); G["SAUDI library, 10 places of 10%"] = (W, sv(W)); ms, fm = fundworld()
    for s, mk in (("ALL 21", P.OLD), ("8 DEVELOPED", B.DEV)):
        W = P.World(mk); wm = B.world(W)[0]; gf = ms.reindex(W.dates.union(ms.index)).ffill().shift(1).reindex(W.dates).values[:, None]; base = (W["MS"] > -.59) & (W["mom6"] >= .8) & (W["z3"] <= -1.5); A = dict(slots=20, w=.05, per_day=5, exit=W["z3"] > 1); f = BO.fear(W, risk=.010)
        G[s] = (W, {"calm half, world gate from the 21 markets": [W.eng(base & (wm > -.59), W["mom6"], 20, **A)], "calm half, world gate from the funds": [W.eng(base & (gf > -.59), W["mom6"], 20, **A)], "calm half, no world gate": [W.eng(base, W["mom6"], 20, **A)], "calm half, funds above 0": [W.eng(base & (gf > 0), W["mom6"], 20, **A)], "both halves, funds gate": [W.eng(base & (gf > -.59), W["mom6"], 20, **A), f], "both halves, 21-market gate": [W.eng(base & (wm > -.59), W["mom6"], 20, **A), f]})
    with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex: R = list(ex.map(job, [(s, n) for s in G for n in G[s][1]]))
    for s in G: print(f"== {s}\n" + " " * 52 + " ".join(f"{e[0]:>10s}" for e in P.ER)); print("\n".join(x for q, n, x in R if q == s))
