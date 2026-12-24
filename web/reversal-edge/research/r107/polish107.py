"""Round 107, step 22 (design years only): last questions before the rule is frozen. Sizes by risk in the calm half, a cap per market, brakes for new buys, and where the worst falls came from."""
import pool107 as P, brake107 as B, saudi107 as SD, final107 as F7, numpy as np, pandas as pd, sys, os, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
BASE = dict(per_day=3, per_day2=2)
def variants(W, g):
    b = lambda **k: F7.book(W, g, **{**BASE, **k}); vol = W["vol"].astype(float); wf = B.world(W)[1]; o = {"RULE: 3 + 2 buys a day": b()}
    def mod(e, **k): return [{**e[0], **k}, e[1]]
    rs = lambda r, lo, hi: np.nan_to_num(.05 * np.clip(r / np.where(vol > 0, vol, np.nan), lo, hi), nan=0.)
    e = b(); o["calm half: equal risk, 2% day = full 5%"] = mod(e, size=rs(.02, .3, 1.)); o["calm half: equal risk 1.5%, up to 7.5%"] = mod(e, size=rs(.015, .3, 1.5))
    c = e[0]["cand"]; o["no new calm buys if the market fell hard in 20 days (<-1)"] = mod(e, cand=c & (W["m20"] > -1.)); o["no new calm buys if the world fell hard in 20 days (<-1)"] = mod(e, cand=c & (wf > -1.)); o["no new calm buys if the market fell hard in 5 days (<-1.5)"] = mod(e, cand=c & (W["m5"] > -1.5)); o["only after the market fell in 5 days (<0)"] = mod(e, cand=c & (W["m5"] < 0))
    o["only stocks within 15% of the 1-year high"] = mod(e, cand=c & (W["hi"] > -.15)); o["not the wildest tenth"] = mod(e, cand=c & (W["volp"] < .9)); o["not the calmest third"] = mod(e, cand=c & (W["volp"] > .33))
    o["order: deepest dip first"] = mod(e, rank=np.nan_to_num(-W["z3"].astype(float), nan=-9e9)); o["order: momentum + depth"] = mod(e, rank=np.nan_to_num(W["mom6"].astype(float) - .2 * W["z3"], nan=-9e9))
    o["4 + 2 a day, 25 places of 4%"] = b(slots=25, w=.04, per_day=4); o["3 + 2 a day, 15 places of 6.7%"] = b(slots=15, w=1 / 15); o["3 + 2 a day, 10 places of 10% + 10 of 5%"] = b(slots=10, w=.1, slots2=10, w2=.05); o["2 + 1 a day, 10 places of 7.5% + 10 of 3.75%"] = b(slots=10, w=.075, slots2=10, w2=.0375, per_day=2, per_day2=1)
    o["bad half only when the world is bad too"] = [e[0], {**e[1], "cand": e[1]["cand"] & (g <= -.59)}]; o["bad half: storms only (M<-1.18)"] = [e[0], {**e[1], "cand": e[1]["cand"] & (W["MS"] <= -1.18)}]; o["bad half: no more than 10 places"] = b(slots2=10); return o
def job(a): s, nm, side = a; W, V = G[s]; r = W.go(V[nm], side=side); return s, nm, side, P.row(nm, r, wide=60), (r[0] if nm.startswith("RULE") and side == .002 else None)
if __name__ == "__main__":
    ms, _ = SD.fundworld(); G = {}
    for s, mk in (("ALL 21", P.OLD), ("8 DEVELOPED", B.DEV)): W = P.World(mk); G[s] = (W, variants(W, F7.gate(W, ms)))
    with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex: Q = list(ex.map(job, [(s, n, c) for s in G for n in G[s][1] for c in (.002, .004)])); R = {(s, n, c): x for s, n, c, x, _ in Q}
    for s in G: print(f"== {s}\n" + " " * 60 + " ".join(f"{e[0]:>10s}" for e in P.ER)); print("\n".join(R[(s, n, .002)] + "  || 0.8%:" + R[(s, n, .004)][60 + 44:60 + 55] for n in G[s][1]))
    for s, n, c, x, eq in Q:
        if eq is None: continue
        q = eq.dropna(); dd = q / q.cummax() - 1; k = []; d = dd.copy()
        for _ in range(6):
            lo = d.idxmin(); pk = q.loc[:lo].idxmax(); rec = q.loc[lo:][q.loc[lo:] >= q[pk]]; en = rec.index[0] if len(rec) else q.index[-1]; k.append(f"{pk.date()} to {lo.date()} {100*d[lo]:.1f}% (back {en.date()})"); d.loc[pk:en] = 0
        print(f"{s} worst falls: " + "; ".join(k)); y = q.resample("YE").last().pct_change(); y.iloc[0] = q.loc["2004"].iloc[-1] - 1; print("  by year: " + " ".join(f"{t.year}:{100*v:+.0f}" for t, v in y.items() if t.year >= 2004)); mm = q.resample("ME").last().pct_change().dropna(); print(f"  months won {100*(mm>0).mean():.0f}%, worst month {100*mm.min():.1f}%, longest time under water {max((q.index[i]-q.index[j]).days for i,j in [(b,a) for a,b in zip(np.flatnonzero(dd.values==0)[:-1], np.flatnonzero(dd.values==0)[1:])])} days")
