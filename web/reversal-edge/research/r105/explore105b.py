"""Round 105 exploration, part 2, DESIGN YEARS ONLY (cut at 2019-12-31): the ML stock ranker (walk-forward, frozen in the snapshot)
as a filter or order for the trend book, and what the ranker says about the trend book's own signals."""
import os, sys, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r104"))
import r104data as D, trendsim as TS
from r104 import entries, universe, EXITS
B, X = D.live(end="2019-12-31"); d = B.dates
P = [("2013-19", "2013-01-01", "2019-12-31"), ("2013-16", "2013-01-01", "2016-12-31"), ("2017-19", "2017-01-01", "2019-12-31")]
sig = entries(X)["B120"] & universe(B, X, "paid"); storm = X["wx"] >= 2; pct = np.nan_to_num(B.PCT, nan=-1.0); rk = -np.nan_to_num(X["vol"], nan=9)
s0 = np.searchsorted(d, pd.Timestamp("2013-01-01"))
v = pct[s0:][sig[s0:]]; v = v[v >= 0]
print(f"# the ranker's reading of the trend signals 2013-19: median rank {np.median(v):.0%}; share at 50%+ {np.mean(v >= .5):.0%}, at 70%+ {np.mean(v >= .7):.0%}")
sh = TS.shadow(B, X, sig, **EXITS["MA100"], start="2013-01-01"); sh["pct"] = pct[sh.i.values, sh.j.values]
sh = sh[sh.pct >= 0]; sh["q"] = pd.qcut(sh.pct, 4, labels=["lowest quarter", "second", "third", "highest quarter"])
for p, a, b in P:
    m = (d[sh.d1.values] >= pd.Timestamp(a)) & (d[sh.d1.values] <= pd.Timestamp(b)); g = sh[m].groupby("q", observed=True).net.agg(["count", "mean", lambda x: (x > 0).mean()])
    print(f"  {p} every signal as a trade, by ranker quarter: " + " | ".join(f"{q} n{int(r['count'])} {r['mean']:+.1%} ({r['<lambda_0>']:.0%} won)" for q, r in g.iterrows()))
def go(nm, cand, rank):
    eq, inv, tr = TS.simulate(B, X, cand, rank, **EXITS["MA100"], start="2013-01-01", slots=20, w=.05, per_day=3, force_exit=storm, regime=~storm)
    r = TS.row(eq, inv, tr, B, *P[0][1:]); h = [TS.perf(eq, a, b) for _, a, b in P[1:]]
    print(f"  {nm:40s} {r['g']:+.1%} / {r['dd']:.1%} / {r['ratio']:.2f} | {r['n']:4d} trades | invested {r['exp']:.0%} | 13-16 {h[0]['g']:+.1%}/{h[0]['dd']:.1%} 17-19 {h[1]['g']:+.1%}/{h[1]['dd']:.1%}")
print("\n# the trend book, growth / worst fall / ratio, 2013-19")
go("round 104 rule (calmest first)", sig, rk)
go("ranker order (highest first)", sig, pct)
for th in (.3, .5, .7): go(f"only ranker {th:.0%}+", sig & (pct >= th), rk)
