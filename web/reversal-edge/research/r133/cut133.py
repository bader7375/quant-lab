"""Round 133: the cut-data test. Prices and reports are cut off at a day in the past, the facts are worked out again, and the last evenings must be the same as in the full table (no look-ahead).
python3 cut133.py YYYY-MM-DD        (needs the cut tables of ../r131/cut131.py; makes them if they are missing)"""
import os, sys, json, pickle, subprocess, numpy as np
END = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); R131 = os.path.join(HERE, "../r131")
if os.environ.get("R131_END") != END:
    env = dict(os.environ, R131_END=END); d = os.path.join(os.path.dirname(os.environ["RE_WORK"].rstrip("/")), "r131", "cut" + END.replace("-", ""))
    if not os.path.exists(f"{d}/facts.npz"): [subprocess.run([sys.executable, os.path.join(R131, f)], env=env, check=True, stdout=subprocess.DEVNULL) for f in ("panel131.py", "facts131.py")]
    sys.exit(subprocess.run([sys.executable, os.path.abspath(__file__), END], env=env).returncode)
sys.path.insert(0, R131); import facts133 as W, panel131 as P
# the reports: only those that had arrived by the last close of the cut table
dates, cols, _ = P.load("c"); close = np.datetime64(str(dates[-1].date()) + "T22:00:00"); full = pickle.load(open(f"{P.TOP}/r133/reports.pkl", "rb")); cut = {}
for k, (t, form, rs) in full.items(): g = t <= close; cut[k] = (t[g], form[g], rs[g])
real = W.pickle.load; W.pickle.load = lambda f: cut; W.table(); W.pickle.load = real
a, b = np.load(f"{W.ROOT}/why.npz"), np.load(f"{P.TOP}/r133/design/why.npz"); A, B = np.load(f"{P.DIR}/facts.npz"), np.load(f"{P.ROOT}/design/facts.npz"); cb = json.load(open(f"{P.ROOT}/design/axes.json"))["cols"]; n = bad = 0; last = np.unique(A["ti"])[-12:]
for t in last:
    i, j = np.flatnonzero(A["ti"] == t), np.flatnonzero(B["ti"] == t); x = {cols[A["si"][k]]: k for k in i}; y = {cb[B["si"][k]]: k for k in j}; s = sorted(set(x) & set(y)); bad += len(set(x) ^ set(y)); i, j = np.array([x[q] for q in s]), np.array([y[q] for q in s])
    for q in ("F", "Z"): u, v = a[q][i], b[q][j]; w = (np.isnan(u) & np.isnan(v)) | (np.abs(u - v) <= 1e-3); n += w.size; bad += (~w).sum()
    for q in ("last", "known"): w = a[q][i] == b[q][j]; n += w.size; bad += (~w).sum()
print(f"cut at {END}: {sum(len(v[0]) for v in full.values()) - sum(len(v[0]) for v in cut.values())} later reports taken out, last {len(last)} evenings {dates[last[0]].date()} to {dates[last[-1]].date()}, {n} figures compared, {bad} different"); sys.exit(int(bad > 0))
