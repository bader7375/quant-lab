"""Round 111, information only: every trade of the test since 2004 worked out again straight from Yahoo's raw files (raw open x that day's adjusted close / close), without any of the test's cleaning or engine.
Also: was the share really traded on both days, does the open lie between the day's low and high, and how much would the results lose if every buy filled at the day's high or every sale at the day's low.
python3 audit111.py"""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import world111 as W1, lab108 as L, numpy as np, pandas as pd

W, _ = W1.long("all"); eq, inv, tr = W.go(L.book(W, W1.pearl(len(W.dates)), slots=8), start="2004-01-02", end=W1.END); tr = tr[tr.xo > 0]; a, b = W1.files(); F = {**a, **b}; R = {}; o = []
for t in tr.itertuples():
    s = W.names[t.j][3:]
    if s not in R: d = pd.read_csv(F[s], index_col=0, parse_dates=True); R[s] = d[~d.index.duplicated(keep="last")]
    d = R[s]; x, y = W.dates[t.d1], W.dates[t.xo]
    if x not in d.index or y not in d.index: o.append((s, x, y, t.net, np.nan, 0, 0, np.nan)); continue
    p, q = d.loc[x], d.loc[y]; fp, fq = p.adjclose / p.close, q.adjclose / q.close; c = .998 / 1.002; raw = q.open * fq / (p.open * fp) * c - 1; tick = .0002; inside = lambda z: z.low * (1 - tick) <= z.open <= z.high * (1 + tick)
    o.append((s, x, y, t.net, raw, int(p.volume > 0 and q.volume > 0), int(inside(p) and inside(q)), (q.close * fq) / (p.close * fp) * c - 1))
A = pd.DataFrame(o, columns="stock buy sell test raw traded inside close".split()); g = (A.test - A.raw).abs()
print(f"{len(A)} finished trades 2004-01-02 to {W1.END}; found in the raw files: {A.raw.notna().sum()}; both days traded: {A.traded.sum()}; open between that day's low and high on both days: {A.inside.sum()}")
print(f"difference between the test's result and the raw one: none (under 0.05 points) in {(g < .0005).sum()}, up to 0.5 points in {((g >= .0005) & (g < .005)).sum()}, more in {(g >= .005).sum()}; largest {100*g.max():.2f} points")
print(f"mean trade: test {100*A.test.mean():+.3f}%, straight from the raw files {100*A.raw.mean():+.3f}%; won {100*(A.test > 0).mean():.1f}% and {100*(A.raw > 0).mean():.1f}%; bought and sold at the closes of the same days instead of the opens: {100*A.close.mean():+.3f}%")
if (g >= .005).any():
  for r in A[g >= .005].assign(d=g).sort_values("d", ascending=False).head(12).itertuples(): print(f"   {r.stock:6s} {r.buy.date()} to {r.sell.date()}: test {100*r.test:+.2f}%, raw {100*r.raw:+.2f}%")
