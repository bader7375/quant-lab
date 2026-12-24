"""does the daily producer (3.5 years of fresh prices) give the tested trades when both start from an empty account on the same evening?"""
import sys, os, pickle, numpy as np, pandas as pd
RP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
for p in ("research/r109", "research/r108", "research/r107", "fable"): sys.path.insert(0, os.path.join(RP, p))
import rebound100 as Q, lab108 as L, pool107 as P, data107 as D
Q.FIRST = sys.argv[1]; Q.OUT = "/nonexistent"; z = None
import json
real = Q.json.load
C, O, X, raw = Q.panel(); print("panel", C.shape, C.index[0].date(), C.index[-1].date(), flush=True)
Q.panel = lambda folder=None: (C, O, X, raw)
cut = z = Q.run(); T = {(t["sym"], t["kind"], t["bought"], t["sold"]): t["net"] for t in z["trades"]}
print("evenings", len(z["eq"]), "trades", z["count"], "account", z["eq"][-1])
W = P.World(["us"], {"us": pickle.load(open(os.path.join(D.ROOT, "feat108/us_top100.pkl"), "rb"))}); G = np.full((len(W.dates), 1), 9.); i0 = [str(d.date()) for d in W.dates].index(Q.FIRST)
eq, inv, tr = W.go(L.book(W, G, slots=8), start=str(W.dates[i0].date())); ds = [str(d.date()) for d in W.dates]
U = {(W.names[r.j][3:], int(r.k), ds[int(r.d1)], ds[int(r.xo)]): r.net for r in tr.itertuples() if r.xo > 0 and int(r.d1) > i0}
print("tested trades", len(U), "account", round(float(eq.iloc[-1] / eq.iloc[0]), 5)); a, b = set(list(T)), set(U)
print("the last 60 of the producer: in the test", sum(k in b for k in a), "of", len(a)); print("only producer:", sorted(a - b)[:6]); m = min(k[3] for k in a); print("only test since", m, ":", sorted(k for k in b - a if k[3] > m)[:6]); print("largest difference in result", max(abs(T[k] - U[k]) for k in a & b))
