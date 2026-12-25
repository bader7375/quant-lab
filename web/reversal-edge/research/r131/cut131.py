"""Round 131: the cut-data test. The files are cut off at a day in the past, the whole table is built again from the raw prices, and the last evenings must show the same 48 facts as the full table (no look-ahead).
python3 cut131.py YYYY-MM-DD"""
import os, sys, json, subprocess, numpy as np, pandas as pd
END = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
if os.environ.get("R131_END") != END: env = dict(os.environ, R131_END=END); [subprocess.run([sys.executable, os.path.join(HERE, f)] + a, env=env, check=True, stdout=subprocess.DEVNULL) for f, a in (("panel131.py", []), ("facts131.py", []))]; sys.exit(subprocess.run([sys.executable, os.path.abspath(__file__), END], env=env).returncode)
import panel131 as P, facts131 as F
full = os.path.join(P.ROOT, "design"); a, b = np.load(f"{P.DIR}/facts.npz"), np.load(f"{full}/facts.npz"); ca, cb = (json.load(open(f"{d}/axes.json"))["cols"] for d in (P.DIR, full)); da = json.load(open(f"{P.DIR}/axes.json"))["dates"]; names = list(F.FACTS); last = a["wk"][-12:]; bad = 0; n = 0; w = {}
for t in last:
    i, j = np.flatnonzero(a["ti"] == t), np.flatnonzero(b["ti"] == t); A = pd.DataFrame(a["F"][i], index=[ca[k] for k in a["si"][i]], columns=names); B = pd.DataFrame(b["F"][j], index=[cb[k] for k in b["si"][j]], columns=names)
    if set(A.index) != set(B.index): print(da[t], "other shares on the list:", sorted(set(A.index) ^ set(B.index))[:6]); bad += len(set(A.index) ^ set(B.index))
    c = A.index.intersection(B.index); x, y = A.loc[c].values, B.loc[c].values; d = ~((np.isnan(x) & np.isnan(y)) | (np.abs(x - y) <= 1e-4 * np.maximum(1, np.abs(y)))); n += d.size; bad += d.sum()
    for k in np.flatnonzero(d.any(0)): w[names[k]] = w.get(names[k], 0) + int(d[:, k].sum())
print(f"cut at {END}: last {len(last)} evenings {da[last[0]]} to {da[last[-1]]}, {n} facts compared, {bad} different", w or ""); sys.exit(int(bad > 0))
