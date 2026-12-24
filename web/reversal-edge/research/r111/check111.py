"""Round 111, before the test: are the new files sound? New shares that ever were among the 100 most traded (raw, by money): how many days, first and last, price range, and signs of wrong prices. No rule, no result."""
import world111 as W1, numpy as np, pandas as pd, json
from concurrent.futures import ProcessPoolExecutor
a, b = W1.files(); idx = W1.read(("IBM", a["IBM"]))[1].loc["1970-01-01":].index; K = json.load(open(W1.KEEP)); F = {**a, **b}
with ProcessPoolExecutor(4) as ex: X = dict(ex.map(W1.val, [(s, F[s]) for s in K], chunksize=20))
M = pd.DataFrame({s: X[s].reindex(idx).fillna(0).values for s in K}, idx, dtype="float32"); med = M.rolling(60, min_periods=40).median(); r = med.rank(axis=1, ascending=False).where(med > 0); Z = json.load(open(W1.PICK)); R = []
for s in K:
    if s not in b: continue
    q = r[s]; t = q.index[q <= 100]
    if not len(t): continue
    d = W1.read((s, b[s]))[1]; k, rep = W1.CL.fix(d); c = d.close * k; lr = np.log(c).diff(); zero = float((d.volume.loc[t[0]:t[-1]] <= 0).mean()); jump = int((lr.loc[t[0]:t[-1]].abs() > np.log(1.6)).sum()); back = sum(abs(lr.iloc[i] + lr.iloc[i+1:i+6].sum()) < .25 * abs(lr.iloc[i]) for i in np.flatnonzero(lr.abs().values > np.log(1.4))); R.append((len(t), s, Z[s]["name"][:34], t[0].date(), t[-1].date(), f"{d.close.loc[t].min():.2f}-{d.close.loc[t].max():.0f}", rep, jump, back, f"{100*zero:.0f}%", int((d.close.loc[t[0]:t[-1]].diff() == 0).mean() * 100)))
R.sort(reverse=True); print(len(R), "new shares were ever among the 100 (raw)\ndays symbol name first last | price range then | dividend repairs, jumps >60% in that time, jumps undone within a week, days without volume, % of days with an unchanged close")
for x in R: print(*x)
