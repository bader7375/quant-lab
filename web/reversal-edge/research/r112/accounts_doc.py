"""Round 112: the yearly accounts for the screen's company check-up (document lab/accounts of the Fable terminal). The eight checks are the ones health112.py measured, by the same rules.
R112_OPEN=1 python3 accounts_doc.py <out.json>      nothing of it is committed: it holds company figures"""
import sys, json, numpy as np, lib112 as L, health112 as H
assert L.OPEN, "needs R112_OPEN=1"
B = L.load("sa"); i = len(B["dates"]) - 1; A = H.accounts("sa", B["cols"]); HS, CH, K = H.scores(B, "sa", [i]); t = L.day(B["dates"].values)[i]; m = lambda v: None if not np.isfinite(v) else round(float(v) / 1e6, 1 if abs(v) < 1e8 else 0); o = {}
for j, s in enumerate(B["cols"]):
    a = A.get(s)
    if a is None: continue
    q = np.flatnonzero(a["ye"] + np.timedelta64(91, "D") <= t)
    if not len(q) or a["cur"][q[-1]] != "SAR": continue
    q = q[-4:]; r = dict(y=[int(str(a["ye"][k])[:4]) for k in q], end=str(a["ye"][q[-1]])[:7], s=[m(a["rev"][k]) for k in q], p=[m(a["ni"][k]) for k in q], c=[m(a["ocf"][k]) for k in q], d=[m(a["debt"][k]) for k in q])
    if B["el"][i][j]: r["k"] = [None if not np.isfinite(v) else int(v) for v in K[i][:, j]]; r["ch"] = None if not np.isfinite(CH[i][j]) else round(float(CH[i][j]), 2)
    o[str(s)] = r
D = dict(v=1, asof=str(t), checks=H.CHECKS, note="four yearly accounts per company from Yahoo, millions of riyals", stocks=o); json.dump(D, open(sys.argv[1], "w"), separators=(",", ":")); k = [r["k"] for r in o.values() if "k" in r]
print(len(o), "companies,", len(k), "with checks,", len(json.dumps(D)) // 1024, "KB; last year ends", sorted({r["end"] for r in o.values()})[-6:]); print("share of yes per check:", {c: f"{100*np.mean([x[n] for x in k if x[n] is not None]):.0f}% of {sum(x[n] is not None for x in k)}" for n, c in enumerate(H.CHECKS)})
