"""Round 111: does the daily paper list, run once an evening on files CUT at that evening and carried forward through its own document, make the tested trades?
(a) evening by evening: rebound100.run on cut files, the document written to JSON and read back each time; (b) all evenings in one go; (c) the test's engine on the complete list, starting from an empty account on the same evening.
python3 checkpaper111.py <first evening> <last evening>"""
import os, sys, json, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../fable"))
import rebound100 as B, numpy as np, pandas as pd
a, b = sys.argv[1:3]; B.FIRST = a; B.GROW = "/nonexistent"; F = B.raw(); D = [str(d.date()) for d in F["IBM"].loc[a:b].index]; z = None; t0 = time.time(); FAST = os.environ.get("R111_FAST") == "1"                       # R111_FAST=1: only (b) against (c)
for d in ([] if FAST else D): z = json.loads(json.dumps(B.run(F, z, until=d), separators=(",", ":"), allow_nan=False))
one = B.run(F, None, until=b); z = z or one; t1 = time.time(); key = lambda q: (q["sym"], q["kind"], q["bought"], q["sold"]); A, O = {key(q): q["net"] for q in z["trades"]}, {key(q): q["net"] for q in one["trades"]}
print(f"{a} to {b}: {len(D)} evenings, {t1-t0:.0f} s, document {len(json.dumps(z))//1000} KB | evening by evening {len(A)} finished trades, in one go {len(O)}, the same {len(set(A) & set(O))}, largest difference in a result {max([abs(A[k]-O[k]) for k in set(A) & set(O)] or [0]):.4f}; orders the same on {sum(p == q for p, q in zip(z['said'], one['said']))} of {len(D)} evenings; account " + " / ".join(f"{x:.5f}" for x in z["eq"][-1][1:]) + " against " + " / ".join(f"{x:.5f}" for x in one["eq"][-1][1:]))
for p, q in zip(z["said"], one["said"]):
    if p != q: print("   ", p, q)
if os.environ.get("R111_ENGINE", "1") == "1":
    import world111 as W1, lab108 as L; W, _ = W1.long("all"); i = W.dates.get_loc(pd.Timestamp(a)); el = W.A["el"]; el[:i] = False; eq, inv, tr = W.go(L.book(W, W1.pearl(len(W.dates)), slots=8), start=a, end=b); T = {(W.names[t.j][3:], int(t.k), str(W.dates[t.d1].date()), str(W.dates[t.xo].date())): t.net for t in tr.itertuples() if t.xo > 0 and W.dates[t.xo] <= pd.Timestamp(b)}
    both = set(A) & set(T); print(f"    the test's engine: {len(T)} finished trades, the same {len(both)}, largest difference in a result {max([abs(A[k]-T[k]) for k in both] or [0]):.4f}; only daily: {sorted(set(A)-set(T))[:8]}; only test: {sorted(set(T)-set(A))[:8]}; account {float(eq.dropna().iloc[-1]):.5f}")
