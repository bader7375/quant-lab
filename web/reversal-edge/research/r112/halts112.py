"""Round 112, a check found by the page: on a day a stock did not trade, the research carried its last OPENING price forward; the page uses its last CLOSE (better), and in real life
such a stock could not be bought at all. Does any answer change?   A = as judged, B = last close, C = last close and no buy on a day without trade.
R112_OPEN=1 python3 halts112.py"""
import json, os, numpy as np, pandas as pd, lib112 as L, design112 as D, after112 as A
assert L.OPEN, "needs R112_OPEN=1"
J = json.load(open(D.OUT)); W, ST = J["weights"], J["storm"]; MAKE = dict(sa_old=L.saudi_old, sa=L.saudi, us=L.us); BB = {}; OLD = L.load
for mk in ("sa_old", "sa", "us"):
    B = OLD(mk); M = MAKE[mk](); assert list(M["C"].columns) == list(B["cols"]) and len(M["C"]) == len(B["dates"]); C = M["C"].astype(float); O = M["O"].astype(float); of2 = O.fillna(C.ffill()).values.astype("float32"); no = (O.isna() & C.isna()).values
    a = B["Of"]; both = np.isfinite(a) & np.isfinite(of2); T = len(a); buy = np.zeros(a.shape, bool); buy[:-1] = no[1:]; sell = np.zeros(a.shape, bool); sell[:-41] = no[41:]; el = B["el"] & (np.arange(T)[:, None] < T - 41)
    print(f"{mk:7s} days on which the two prices differ: {(np.abs(a / of2 - 1) > 1e-6)[both].mean()*100:.2f}% of all; on the judged list: no trade on the buying day {100*buy[el].mean():.2f}%, on the selling day {100*sell[el].mean():.2f}%"); BB[mk] = dict(A=B, B=dict(B, Of=of2), C=dict(B, Of=of2, el=B["el"] & ~buy))
P = [("13-19", "2013-01-01", "2019-12-31"), ("20-26", "2020-01-01", "2026-12-31"), ("23-26", "2023-01-01", "2026-12-31")]
print("\nlink x 100 / heavy third minus light third in points")
for mk in ("sa", "us"):
    H = {b: D.height(BB[mk]["A"], b, W, ST) for b in ("B0", "B2")}
    for b in ("B0", "B2"):
        for v in "ABC":
            q = BB[mk][v]; X = L.result(q, 40); r = ""
            for n, x, y in P: z = L.judge(H[b], X, q["el"], L.weeks(q, x, y, 40)); r += f"   {n} {100*np.nanmean(z[:, 1]):+6.2f}/{100*z[:, 2].mean():+5.2f}"
            print(f"  {mk} {'the model alone' if b == 'B0' else 'the weight     '} {v}{r}")
G = {}
for v in "ABC":
    L.load = lambda mk, v=v: BB[mk][v]
    R = {n: A.patches(A.rows(m, a, b)) for n, m, a, b in A.PER + [A.EXTRA]}; val = lambda n, k: float(R[n].above[k]) if k in R[n].index and R[n].n[k] >= 50 else np.nan; K = sorted(set().union(*[set(R[n].index) for n in R]))
    G[v] = {k: [val(n, k) for n, *_ in A.PER + [A.EXTRA]] for k in K}
L.load = OLD; ok = lambda x: np.isfinite(x[:3]).all() and len(set(np.sign(x[:3]))) == 1; base = {k for k in G["A"] if ok(G["A"][k])}
print("\nthe ground, Saudi:"); [print(f"  {v}: {sum(ok(x) for x in G[v].values())} of 42 patches agree in all three periods; the same patches as judged: {len(base & {k for k in G[v] if ok(G[v][k])})} of {len(base)}; largest change of any painted period {max(abs(a - b) for k in base for a, b in zip(G[v][k][:3], G['A'][k][:3])):.2f} points") for v in "ABC"]
for v in "BC":
    d = {k for k in G[v] if ok(G[v][k])} ^ base
    for k in sorted(d): print("   changes:", v, A.WN[k[0]], A.SN[k[1]], A.HN[k[2]], "from", [round(x, 2) for x in G["A"][k]], "to", [round(x, 2) for x in G[v][k]])
