"""Round 105 exploration, DESIGN YEARS ONLY (live panel cut at 2019-12-31): can a market model decide how much money each engine
gets? (1) how well the live market model (walk-forward, frozen in the snapshot) predicts the next 20 sessions of the market;
(2) the trend book steered by it instead of / besides the weather; (3) the same with a simple volatility dial (no model)."""
import os, sys, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r104")); sys.path.insert(0, os.path.join(HERE, "../r99"))
import r104data as D, trendsim as TS
from r104 import entries, universe, EXITS
from scipy.stats import spearmanr

B, X = D.live(end="2019-12-31"); T = B.T; d = B.dates
P = [("2013-19", "2013-01-01", "2019-12-31"), ("2013-16", "2013-01-01", "2016-12-31"), ("2017-19", "2017-01-01", "2019-12-31")]
idx = pd.Series(X["idx"], index=d).ffill(); fwd = idx.shift(-20) / idx - 1; pm = pd.Series(B.PM, index=d); ms = pd.Series(X["ms"], index=d)
print("# (1) the market model against the next 20 sessions of the equal-weight market (close to close)")
for p, a, b in P:
    m = pm.loc[a:b].notna() & fwd.loc[a:b].notna(); x, y = pm.loc[a:b][m], fwd.loc[a:b][m]
    ic = spearmanr(x, y).correlation; icm = spearmanr(-ms.loc[a:b][m], y).correlation
    q = pd.qcut(x, 5, labels=False); tab = y.groupby(q).mean()
    print(f"  {p}: rank correlation {ic:+.3f} (market momentum alone, reversed: {icm:+.3f}) | next 20 sessions by model fifth, lowest -> highest: "
          + " ".join(f"{v:+.1%}" for v in tab.values) + f" | model > 0 on {np.mean(x > 0):.0%} of days: {y[x > 0].mean():+.1%} vs {y[x <= 0].mean():+.1%}")

sig = entries(X)["B120"] & universe(B, X, "paid"); rk = -np.nan_to_num(X["vol"], nan=9); storm = X["wx"] >= 2; pmv = np.nan_to_num(B.PM, nan=0.0)
lv = pd.Series(B.mret.values, index=d).rolling(20, min_periods=15).std().values * np.sqrt(250)
def go(nm, **kw):
    eq, inv, tr = TS.simulate(B, X, sig, rk, **EXITS["MA100"], start="2013-01-01", slots=20, w=.05, per_day=3, **kw)
    r = TS.row(eq, inv, tr, B, *P[0][1:]); h = [TS.perf(eq, a, b) for _, a, b in P[1:]]
    print(f"  {nm:52s} {r['g']:+.1%} / {r['dd']:.1%} / {r['ratio']:.2f} | {r['n']:4d} trades | invested {r['exp']:.0%} | 13-16 {h[0]['g']:+.1%}/{h[0]['dd']:.1%} 17-19 {h[1]['g']:+.1%}/{h[1]['dd']:.1%}")
    return eq
print("\n# (2)-(3) the trend book (round 104 rule), growth / worst fall / ratio, 2013-19")
go("T0 weather handoff (round 104)", force_exit=storm, regime=~storm)
go("no handoff", )
go("T1 weather handoff + buy only when the model > 0", force_exit=storm, regime=~storm & (pmv > 0))
go("T2 model handoff: out when the model < 0", force_exit=pmv < 0, regime=pmv > 0)
go("T3 either: out in storm or when the model < 0", force_exit=storm | (pmv < 0), regime=~storm & (pmv > 0))
for q in (.2, .33):
    th = np.nanquantile(pmv[np.searchsorted(d, pd.Timestamp("2013-01-01")):], q)
    go(f"T4 weather + out when the model is in its lowest {q:.0%}", force_exit=storm | (pmv < th), regime=~storm & (pmv >= th))
for tv in (.10, .15, .20):
    sz = np.repeat(np.clip(.05 * tv / np.where(lv > 0, lv, np.nan), .0125, .05)[:, None], B.N, 1); sz = np.nan_to_num(sz, nan=.05)
    go(f"V volatility dial (target {tv:.0%} a year), weather handoff", force_exit=storm, regime=~storm, size=sz)
