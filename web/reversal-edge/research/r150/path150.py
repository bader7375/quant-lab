"""Round 150, a picture and no rule: the average path of the shares that index funds had to buy (and of those they had to sell), from ten sessions before the index day to ten after, less the average share.
Closes only. 0 = the close six sessions before the index day, the evening before the rule buys. One path a day (the average of its shares), then the average of the days. The same list as the exam.
R147_OPEN=1 R150_OPEN=1 python3 path150.py        -> path150.json (only after the exam)"""
import os, json, numpy as np, pandas as pd
import index150 as I
assert os.environ.get("R150_OPEN") == "1" and os.environ.get("R147_OPEN") == "1" and os.path.exists(os.path.join(I.HERE, "exam150.json")); BEFORE, AFTER, ZERO = 10, 10, -6


def path(p, E, a, b):
    """-> average path in points over the average share, days, shares; and on how many days of 100 the path stood above 0"""
    D = {}
    for j, x, r in E:
        if x - BEFORE < 1 or x + AFTER >= len(p.dates) or not (np.datetime64(a) <= p.dates.values[x] <= np.datetime64(b)): continue
        w = slice(x - BEFORE, x + AFTER + 1); f = p.F[w, j]
        if I.holes(p)[x] and not np.isfinite(p.C[x, j]): continue
        if not np.isfinite(f).all() or np.abs(np.diff(np.log(f))).max() > .25: continue
        z = x + ZERO; e = p.el[z] & np.isfinite(p.F[w]).all(0); m = p.F[w][:, e] / p.F[z, e] - 1; m = np.where(np.abs(m) < .6, m, np.nan); D.setdefault(x, []).append(100 * (f / p.F[z, j] - 1 - np.nanmean(m, 1)))
    M = np.array([np.mean(v, 0) for v in D.values()]); return dict(days=len(M), shares=sum(map(len, D.values())), path=[round(float(v), 2) for v in M.mean(0)], up=[int(round(100 * float(v))) for v in (M > 0).mean(0)]) if len(M) > 3 else dict(days=len(M))


p = I.P("live"); L = pd.read_csv(os.path.join(I.HERE, "list150.csv"), dtype=str, keep_default_na=False); L["complete"] = L.complete == "yes"; e = str(p.dates[-1].date()); O = {"from": -BEFORE, "to": AFTER, "zero": ZERO}
for lab, act, whole in (("added", ("add", "up"), True), ("taken off", ("delete", "down"), False)):
    E, _ = I.events(p, L, actions=act, complete=whole)
    for w, a, b in (("2020-26", "2020-01-01", e), ("2020-22", "2020-01-01", "2022-12-31"), ("2023-26", "2023-01-01", e)): O[f"{lab} {w}"] = path(p, E, a, b); print(lab, w, O[f"{lab} {w}"])
json.dump(O, open(os.path.join(I.HERE, "path150.json"), "w"), indent=1)
