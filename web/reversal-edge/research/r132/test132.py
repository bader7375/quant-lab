"""Round 132: the reading of the accounts, checked on a made-up company whose true numbers are known.   python3 test132.py"""
import numpy as np, pandas as pd, facts132 as F
rng = np.random.default_rng(3); q = pd.period_range("2010Q1", "2016Q4", freq="Q"); n = len(q); rev = 100 + 3 * np.arange(n) + rng.normal(0, 4, n); cogs = .6 * rev + rng.normal(0, 1, n); ni = .1 * rev + rng.normal(0, 1, n); cfo = .15 * rev; assets = 400 + 5. * np.arange(n); eq = .5 * assets; sh = 50 - .2 * np.arange(n); L = []
S0 = [p.start_time.normalize() for p in q]; E0 = [p.end_time.normalize() for p in q]
for i, p in enumerate(q):
    f = E0[i] + pd.Timedelta(days=40 if p.quarter < 4 else 60); acc = f"a{i}"; ys = i - (p.quarter - 1)
    for nm, x in (("rev", rev), ("cogs", cogs), ("ni", ni)):
        for k, o in ((i, 0), (i - 4, 4)):                                       # each filing repeats the same quarter a year before
            if k < 0: continue
            y0 = k - (p.quarter - 1)
            if p.quarter < 4: L.append((f, nm, 0, S0[k], E0[k], x[k], acc))                    # quarterly reports: the quarter alone and the year so far
            if y0 >= 0: L.append((f, nm, 0, S0[y0], E0[k], x[y0:k + 1].sum(), acc))
    for k in (i, i - 4):
        y0 = k - (p.quarter - 1)
        if y0 >= 0: L.append((f, "cfo", 0, S0[y0], E0[k], cfo[y0:k + 1].sum(), acc))           # cash flow: only the year so far
        if k >= 0 and p.quarter < 4: L.append((f, "shd", 0, S0[k], E0[k], sh[k], acc))
        if y0 >= 0 and p.quarter == 4: L.append((f, "shd", 0, S0[y0], E0[k], sh[y0:k + 1].mean(), acc))
    for nm, x in (("assets", assets), ("equity", eq)): L.append((f, nm, 0, pd.NaT, E0[i], x[i], acc)); L.append((f, nm, 0, pd.NaT, E0[max(0, i - 4)], x[max(0, i - 4)], acc))
d0 = pd.DataFrame(L, columns=["filed", "name", "p", "start", "end", "val", "accn"]); bad = 0; d1 = d0.copy(); new = (d1["name"] == "rev") & (d1.filed < "2014-04-01"); d1.loc[new, "p"] = 2          # second run: the sales line has another name before 2014
for what, d in (("one name", d0), ("a new name for sales in 2014", d1)):
  _, out = F.company((1, d)); assert len(out) == n
  for i in range(8, n):
      fd, E, z = out[i]; T = lambda x, k=i: x[k - 3:k + 1].sum(); want = dict(gpa=(T(rev) - T(cogs)) / assets[i], cash=T(cfo) / assets[i], roe=T(ni) / ((eq[i] + eq[i - 4]) / 2), accr=(T(ni) - T(cfo)) / assets[i], dmargin=(T(rev) - T(cogs)) / T(rev) - (T(rev, i - 4) - T(cogs, i - 4)) / T(rev, i - 4), growth=assets[i] / assets[i - 4] - 1, ni=T(ni), rev=T(rev))
      want["dshares"] = sh[i] / sh[i - 4] - 1 if q[i].quarter < 4 else sh[i - 3:i + 1].mean() / sh[i - 7:i - 3].mean() - 1
      if i >= 13: g = np.array([ni[k] - ni[k - 4] for k in range(max(4, i - 8), i + 1)]); want["sue"] = (g[-1] - g[:-1].mean()) / g[:-1].std(ddof=1)
      for k, v in want.items():
          if z.get(k) is None or abs(z[k] - v) > 1e-9 * max(1, abs(v)): bad += 1; print(what, q[i], k, z.get(k), v)
print("made-up company:", n, "filings,", "all figures right" if not bad else f"{bad} WRONG"); assert not bad
print("a figure is used only after its filing day:", all(o[0] == pd.Timestamp(E0[i] + pd.Timedelta(days=40 if q[i].quarter < 4 else 60)).to_datetime64().astype("datetime64[D]") for i, o in enumerate(out)))
