"""Round 153: the ladder of 1901 once more, share by share with plain loops (nothing shared with ladder153.py but the price table).   python3 second153.py"""
import os, sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("", "../r151", "../r152", "../r147", "../tadawul")]
import library as LB
D = LB.panel(start="2001-01-01", end="2019-12-31"); C, O = D["C"], D["O"]; el = (D["elig"] & (D["VAL"].rolling(60, min_periods=20).median() >= 3e6)); days = C.index; out = []
for s in C.columns:
    c, o, e = C[s].values, O[s].values, el[s].values; f = C[s].ffill().values; m = C[s].rolling(250, min_periods=200).mean().values; t = max(251, days.searchsorted(pd.Timestamp("2004-01-01"))); last = len(c) - 2
    while t < last:
        if not (e[t] and c[t] < m[t] and f[t - 1] >= m[t - 1]): t += 1; continue
        top = m[t]; buys = []; level = 1; u = t; sold = None; deep = 0.
        while u < min(len(c) - 1, t + 750):
            u += 1
            if sold == "tomorrow": sold = u; break
            if np.isfinite(o[u]):
                while len(buys) < level: buys.append(o[u])
            deep = min(deep, sum(f[u] / (b * 1.002) - 1 for b in buys) / 21)
            if np.isfinite(c[u]):
                if c[u] >= top: sold = "tomorrow"
                fall = 100 * (1 - c[u] / top); level = max(level, min(21, 1 + int(fall + 1e-7)))
        done = isinstance(sold, int) or sold == "tomorrow"; p = o[u] if np.isfinite(o[u]) else f[u]; out.append((s, days[t], u - t, len(buys), sum(p * .998 / (b * 1.002) - 1 for b in buys) / 21, deep, isinstance(sold, int), u >= len(c) - 2 and not isinstance(sold, int))); t = u + 1
R = pd.DataFrame(out, columns="share day held lots res deep back open".split()); R = R[~R.open]; w = R.res > 0
print(len(R), "ladders | won", round(100 * w.mean()), "of 100 | gain when won", round(100 * R.res[w].mean(), 2), "| loss when not", round(100 * R.res[~w].mean(), 2), "| result", round(100 * R.res.mean(), 2), "| deepest", round(100 * R.deep.min(), 1), "| losses eat", round(-100 * R.res[~w].sum() / R.res[w].sum()), "of 100 won")
g = R.groupby(pd.cut(R.lots, [0, 1, 3, 6, 10, 20, 21])); print(pd.DataFrame(dict(ladders=g.size(), won=(100 * g.res.agg(lambda x: (x > 0).mean())).round(), result=(100 * g.res.mean()).round(2), held=g.held.mean().round())).to_string())
