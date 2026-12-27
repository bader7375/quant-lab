"""Round 150, plain counts for the page, no rule: how many shares rose or fell before and after they joined or left an index, and in how many of the weeks the average share fell.
Before costs. One number a day (the average of its shares) for the averages; single shares for the counts of 100.
R147_OPEN=1 R150_OPEN=1 python3 facts150.py        -> facts150.json (only after the exam)"""
import os, json, numpy as np, pandas as pd
import index150 as I
assert os.environ.get("R150_OPEN") == "1" and os.environ.get("R147_OPEN") == "1" and os.path.exists(os.path.join(I.HERE, "exam150.json"))
p = I.P("live"); L = pd.read_csv(os.path.join(I.HERE, "list150.csv"), dtype=str, keep_default_na=False); L["complete"] = L.complete == "yes"; A = "2020-01-01"; O = {}


def count(lab, E, **k):
    d, _ = I.trades(p, E, **k); d = d[d.day >= A]; O[lab] = {}
    for w, q in (("2020-26", d), ("2023-26", d[d.day >= "2023-01-01"])):
        D = q.groupby("x"); h = lambda v: int(round(100 * float(v.mean()))); O[lab][w] = dict(shares=len(q), days=int(q.x.nunique()), share=round(100 * float(D.raw.mean().mean()), 2), over=round(100 * float(D.over.mean().mean()), 2), rose=h(q.raw > 0), fell=h(q.raw < 0), behind=h(q.over < 0), market=round(100 * float(D.avg.mean().mean()), 2), market_fell=int((D.avg.mean() < 0).sum()))
    print(lab, O[lab])


after = dict(first=1, last=5, sell="open"); add, _ = I.events(p, L); out, _ = I.events(p, L, actions=("delete",), complete=False); down, _ = I.events(p, L, actions=("down",), complete=False)
count("joined, the five sessions before", add); count("joined, the five sessions after", add, **after); count("left, the five sessions before", out); count("left, until the open of the index day", out, last=-1, sell="open"); count("left, the five sessions after", out, **after); count("moved down, the five sessions before", down)
for lab, E in (("joined", add), ("left", out), ("moved down", down)):                              # the index day alone, close to close, less the average share
    D = {}; [D.setdefault(x, []).append(100 * (np.expm1(p.r[x, j]) - p.pct[x])) for j, x, _ in E if str(p.dates[x].date()) >= A and np.isfinite(p.C[x, j]) and np.isfinite(p.r[x, j])]
    O[lab + ", the index day alone"] = dict(days=len(D), over=round(float(np.mean([np.mean(v) for v in D.values()])), 2)); print(lab, O[lab + ", the index day alone"])
json.dump(O, open(os.path.join(I.HERE, "facts150.json"), "w"), indent=1)
