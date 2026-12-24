"""Round 108, step 1 (data already opened in round 107: 2004-26). What did the account hold and buy when the crashes started? Reads the exam's saved trades; changes nothing."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../r107"))
import data107 as D, pool107 as P, exam107 as X, final107 as F7, numpy as np, pandas as pd, pickle
W = P.World(["us"], {"us": D.features("us")}); G = F7.gate(W, D.gauge()); R = pickle.load(open(os.path.join(D.ROOT, "exam_us.pkl"), "rb")); tr = R["trades"]; eq = R["eq"]["THE RULE"]; inv = R["inv"]; ms = W["MS"][:, 0]; m5 = W["m5"][:, 0]; m20 = W["m20"][:, 0]; day = W.dates
for a, b in (("2020-02-18", "2020-03-25"), ("2025-02-05", "2025-04-10"), ("2021-11-15", "2022-01-28"), ("2008-09-18", "2008-11-21"), ("2018-09-12", "2018-12-26")):
    i0, i1 = day.searchsorted(pd.Timestamp(a)), day.searchsorted(pd.Timestamp(b)); print(f"== {a} to {b}\n  date       account  in use | market 60d  20d   5d | world | bought calm/bad (their mean result) | sold")
    for t in range(i0, i1 + 1, 1 if i1 - i0 < 30 else 3):
        x = tr[(tr.d1 >= t) & (tr.d1 < t + (1 if i1 - i0 < 30 else 3))]; c = x[x.k == 0]; d = x[x.k == 1]; s = tr[(tr.xo >= t) & (tr.xo < t + (1 if i1 - i0 < 30 else 3))]
        print(f"  {day[t].date()} {100*(eq.iloc[t]/eq.iloc[i0]-1):+6.1f}%  {100*float(inv.iloc[t]):4.0f}% | {ms[t]:+5.2f} {m20[t]:+5.2f} {m5[t]:+5.2f} | {G[t,0]:+5.2f} | {len(c)} ({100*c.net.mean() if len(c) else 0:+.0f}%) / {len(d)} ({100*d.net.mean() if len(d) else 0:+.0f}%) | {len(s)}")
