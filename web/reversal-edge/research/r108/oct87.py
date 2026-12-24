"""Round 108, after the exam: October 1987 day by day (what the account held and bought), and every fall of more than 8% in 47 years. Reads saved results; tests nothing."""
import exam108 as X, lab108 as L, numpy as np, pandas as pd, pickle, os, data107 as D
R = pickle.load(open(os.path.join(D.ROOT, "exam108_usold.pkl"), "rb")); eq = R["eq"]["THE RULE"]; inv = R["inv"]; tr = R["trades"]; W = X.world("usold"); ms, m5, m20 = (pd.Series(np.nanmax(W[k], 1), W.dates) for k in ("MS", "m5", "m20")); avg = X.X7.held(W)
print("date        account from 30 Sep | in use | list's average that day | market 60d, 20d, 5d reading | bought calm / bad (result) | sold")
for t in W.dates[(W.dates >= "1987-09-28") & (W.dates <= "1987-11-10")]:
    b = tr[tr.buy == t]; i = W.dates.get_loc(t); x = [b[b.k == k] for k in (0, 1)]; print(f"{t.date()} {100*(eq[t]/eq['1987-09-30']-1):+6.1f}% | {100*float(inv[t]):3.0f}% | {100*(avg[t]/avg.iloc[i-1]-1):+6.1f}% | {ms[t]:+5.2f} {m20[t]:+5.2f} {m5[t]:+5.2f} | " + " / ".join(f"{len(q)}" + (f" ({100*q.net.mean():+.0f}%)" if len(q) else "") for q in x) + f" | {(tr.xo == i).sum()}")
