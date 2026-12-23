"""Round 106, information only (PREREG.md, addendum 2; written after the exam): Strategy A with half Leaders and half trend book + ranker.
Usage: RE_WORK=<work folder> python3 both106.py -> r106_both.json next to this file"""
import os, json, numpy as np, pandas as pd
import mix106 as M, r106 as R6, leaders as L
B, X = R6.live_book(); D2 = json.load(open(f"{R6.OUT}/r106_d2.json")); loss = B.LOSS if D2["leave_out_losses"] else None; A = L.strategy_a(B, gated=True)
le, tr = (lambda s: L.engine(B, loss=loss, w=s / 10)), (lambda s: M.trend_engine(B, X, s)); go = lambda E, **k: L.run(B, E, **k)[0]; out = {}
for s in (.25, .50, .75):
    for nm, E in (("Leaders", [A, le(s)]), ("trend + ranker", [A, tr(s)]), ("half and half", [A, le(s / 2), tr(s / 2)]), ("half and half, trend book served first", [A, tr(s / 2), le(s / 2)])):
        o = dict(idle_nothing=M.nums(go(E)), idle_interest=M.nums(go(E, cash=True))); out[f"{nm} {s:.0%}"] = o
        print(f"A + {nm:40s} {s:.0%} | " + " | ".join(f"{p} {100 * v[0]:+5.1f}% / {100 * v[1]:4.1f}% ({v[0] / v[1]:.2f})" for p, v in o["idle_nothing"].items()) + " | with interest " + " | ".join(f"{100 * v[0]:+5.1f}% / {100 * v[1]:4.1f}%" for v in o["idle_interest"].values()), flush=True)
w = lambda e: e.resample("W-THU").last().pct_change(); a, b = w(go([le(.75)])), w(go([tr(.75)])); m = (a != 0) | (b != 0)
out["weekly_link"] = {p: round(float(a.loc[x:y][m.loc[x:y]].corr(b.loc[x:y][m.loc[x:y]])), 2) for p, x, y in M.PER}; print("link between the two engines' weekly results (1 = the same, 0 = unrelated):", out["weekly_link"])
y = {k: (1 + e.pct_change().fillna(0)).groupby(e.index.year).prod() - 1 for k, e in (("Leaders", go([A, le(.75)])), ("trend + ranker", go([A, tr(.75)])), ("half and half", go([A, le(.375), tr(.375)])))}
out["by_year"] = {k: {int(i): round(float(x), 4) for i, x in v.items() if i >= 2013} for k, v in y.items()}
for k, v in out["by_year"].items(): print(f"{k:16s}", " ".join(f"{i} {100 * x:+.0f}%" for i, x in v.items()))
json.dump(out, open(os.path.join(R6.HERE, "r106_both.json"), "w"), indent=1)
