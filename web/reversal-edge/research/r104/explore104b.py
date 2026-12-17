"""Round 104 exploration, part 2, DESIGN YEARS ONLY (live panel cut at 2019-12-31): where the trend book's falls happen and what
lowers them (storm exit, more and smaller positions, sizing by volatility, the pick order, random picks)."""
import numpy as np, pandas as pd
import r104data as D, trendsim as TS
from explore104 import sets, LIVE

B, X = D.live(end="2019-12-31"); U, E = sets(B, X); P = LIVE; a0 = P[0][1]
rk_vol = -np.nan_to_num(X["vol"], nan=9)


def episodes(eq, a, b, k=3):
    x = eq.loc[a:b].dropna(); dd = x / x.cummax() - 1; out = []; used = np.zeros(len(x), bool)
    for _ in range(k):
        m = np.where(used, 0, dd.values).argmin()
        if dd.values[m] >= -0.03: break
        pk = x.iloc[:m + 1].values.argmax(); rec = np.where(x.values[m:] >= x.values[pk])[0]; r = m + rec[0] if len(rec) else len(x) - 1
        used[pk:r + 1] = True; out.append(f"{dd.values[m]:.1%} {x.index[pk].date()} -> {x.index[m].date()} (back {x.index[r].date() if len(rec) else 'not yet'})")
    return "; ".join(out)


def show(nm, eq, inv, tr):
    r = TS.row(eq, inv, tr, B, *P[0][1:]); h = [TS.perf(eq, a, b) for _, a, b in P[1:]]
    print(f"  {nm:34s} | {TS.fmt(r)} | 13-16 {h[0]['g']:+.1%}/{h[0]['dd']:.0%} 17-19 {h[1]['g']:+.1%}/{h[1]['dd']:.0%}")


MAIN = [("B55", "ATR5", dict(exit_kind="atr", k_atr=5.0)), ("B120", "MA100", dict(exit_kind="ma", ma_key="sma100")),
        ("B250", "MA100", dict(exit_kind="ma", ma_key="sma100")), ("B250", "ATR5", dict(exit_kind="atr", k_atr=5.0))]
print("# worst falls, 20 x 5%, paid, lowest volatility first")
for en, ex, kw in MAIN:
    eq, inv, tr = TS.simulate(B, X, E[en] & U["paid"], rk_vol, **kw, start=a0); print(f"  {en} {ex}: {episodes(eq, a0, P[0][2])}")
eqm = (1 + pd.Series(np.nan_to_num(np.diff(np.log(X['idx']), prepend=np.nan)), index=B.dates).pipe(np.expm1)).cumprod()
print(f"  equal-weight market: {episodes(eqm, a0, P[0][2])}")

storm = X["wx"] >= 2; deep = X["wx"] >= 3; v = X["vol"]; medv = np.nanmedian(np.where(B.EL, v, np.nan), axis=1)[:, None]
vsz = np.clip(0.05 * medv / v, 0.025, 0.075)
print("\n# what lowers the fall (paid universe)")
for en, ex, kw in MAIN:
    c = E[en] & U["paid"]; print(f" {en} {ex}")
    show("base 20x5%, low vol first", *TS.simulate(B, X, c, rk_vol, **kw, start=a0))
    show("storm: sell all, no buys", *TS.simulate(B, X, c, rk_vol, **kw, start=a0, force_exit=storm, regime=~storm))
    show("deep: sell all, no buys", *TS.simulate(B, X, c, rk_vol, **kw, start=a0, force_exit=deep, regime=~deep))
    show("30 x 3.3%", *TS.simulate(B, X, c, rk_vol, **kw, start=a0, slots=30, w=1 / 30))
    show("36 x 2.8%", *TS.simulate(B, X, c, rk_vol, **kw, start=a0, slots=36, w=1 / 36))
    show("20 x 5%, 1 buy a day", *TS.simulate(B, X, c, rk_vol, **kw, start=a0, per_day=1))
    show("size by volatility (2.5-7.5%)", *TS.simulate(B, X, c, rk_vol, **kw, start=a0, size=vsz))
    show("strongest 6 months first", *TS.simulate(B, X, c, np.nan_to_num(X["m120"], nan=-9), **kw, start=a0))
    show("ML rank first", *TS.simulate(B, X, c, np.nan_to_num(B.PCT, nan=-1), **kw, start=a0))
    show("most volatile first", *TS.simulate(B, X, c, -rk_vol, **kw, start=a0))
    rng = np.random.default_rng(104); g = []; d = []
    for s in range(30):
        eq, inv, tr = TS.simulate(B, X, c, rng.random(c.shape), **kw, start=a0); p = TS.perf(eq, *P[0][1:]); g.append(p["g"]); d.append(p["dd"])
    print(f"  {'random order (30 draws)':34s} | growth {np.mean(g):+.1%} (range {min(g):+.1%}..{max(g):+.1%}), DD {np.mean(d):.1%} (range {min(d):.1%}..{max(d):.1%})")
