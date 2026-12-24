"""Round 111, before the test: the same company under two symbols? Pairs of files whose daily moves are the same (correlation above 0.97 in any 3-year window with at least 250 common days). Names of funds among the new shares. No rule, no result."""
import world111 as W1, numpy as np, pandas as pd, json, re
from concurrent.futures import ProcessPoolExecutor
a, b = W1.files(); F = {**a, **b}; K = json.load(open(W1.KEEP)); idx = W1.read(("IBM", a["IBM"]))[1].loc["1970-01-01":].index; Z = json.load(open(W1.PICK))
def ret(s): d = W1.read((s, F[s]))[1]; k, _ = W1.CL.fix(d); return s, np.log(d.close * k).diff().reindex(idx).astype("float32")
with ProcessPoolExecutor(4) as ex: R = pd.DataFrame(dict(ex.map(ret, K, chunksize=20))).clip(-.3, .3)
seen = {}
for y in range(1972, 2027, 2):
    q = R.loc[f"{y}":f"{y+2}"]; q = q.loc[:, q.notna().sum() >= 250]; x = q.fillna(0).values; x = x - x.mean(0); x /= np.sqrt((x ** 2).sum(0)) + 1e-9; c = x.T @ x; i, j = np.where(np.triu(c, 1) > .97)
    for p, r in zip(i, j): seen.setdefault((q.columns[p], q.columns[r]), []).append((y, round(float(c[p, r]), 3)))
for (p, r), v in seen.items(): print(p, "new" if p in b else "mine", "|", r, "new" if r in b else "mine", "|", v[:4], "|", Z.get(p, {}).get("name", ""), "/", Z.get(r, {}).get("name", ""))
print("funds by name among the new shares that matter:", [(s, Z[s]["name"]) for s in K if s in b and re.search(r"\bfunds?\b|closed|income trust|municipal", Z[s]["name"].lower())])
