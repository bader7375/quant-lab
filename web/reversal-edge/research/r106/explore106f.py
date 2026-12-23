"""Exploration F (design years): the weather line for the leaders, faster brakes, and the neighbourhood of the calm-only book. A 25% runs beside it."""
import numpy as np, pandas as pd, explore106c as C, explore106e as E, multi106 as MU, sim106 as S
P, d, el, fin, wx, last, Q, storm = C.P, C.d, C.el, C.fin, C.wx, C.last, C.Q, C.storm; q = Q["pred"]; A, L, show = E.A, E.L, E.show
ms = np.nan_to_num(P["ms"], nan=0.); ix = pd.Series(P["idx"].values); r = np.log(ix).diff(); sd = r.rolling(60, min_periods=40).std().shift(20)
m20 = (np.log(ix / ix.shift(20)) / (sd * np.sqrt(20))).values; m10 = (np.log(ix / ix.shift(10)) / (sd * np.sqrt(10))).values
ma = lambda n: ix.rolling(n, min_periods=int(.8 * n)).mean().values
if __name__ == "__main__":
    print("-- the weather line: leaders out when market momentum is at or below ...")
    for g in (-1.18, -.9, -.59, -.3, 0., .3): show(f"out at M <= {g}", [A(), L(out=ms <= g)])
    print("-- the same line, but only checked once a week (last close of the week)")
    for g in (-1.18, -.59, 0.): show(f"weekly check, out at M <= {g}", [A(), L(out=(ms <= g) & last)])
    print("-- two lines: out at -1.18 / no buys below"); 
    for g in (-.59, 0.): show(f"no buys at M <= {g}, out in storm", [A(), {**L(), "regime": ms > g}])
    print("-- faster brakes on top of calm-only")
    base = ms <= -.59
    for lab, x in (("20-day market move <= -1.0 units", m20 <= -1.), ("20-day market move <= -1.5 units", m20 <= -1.5), ("10-day market move <= -2 units", m10 <= -2), ("market below its 50-day average", ix.values < ma(50)), ("market below its 20-day average", ix.values < ma(20)), ("market below its 100-day average", ix.values < ma(100))):
        show("calm-only + out: " + lab.replace("market", "mkt"), [A(), L(out=base | x)]); show("storm-out + out: " + lab.replace("market", "mkt"), [A(), L(out=storm | x)])
    print("-- calm-only neighbourhood (weekly)")
    for n in (8, 10, 12, 20): show(f"{n} stocks", [A(), L(out=base, n=n)])
    for a, b in ((.9, .3), (.9, .4), (.9, .6), (.95, .5), (.8, .5), (.8, .3)): show(f"buy {a} sell {b}", [A(), L(out=base, ent=a, ext=b)])
    print("-- calm-only, other scores and daily decisions"); al = np.ones(len(d), bool)
    for nm in ("p5", "p10", "p20", "p60"): show(f"{nm} weekly", [A(), L(out=base, score=Q[nm])])
    for nm in ("p5", "p10", "p20", "pred"): show(f"{nm} daily", [A(), L(out=base, score=Q[nm], when=al)])
    show("pred daily, 10 stocks", [A(), L(out=base, when=al, n=10)]); show("pred daily, buys at most 2 a day", [A(), L(out=base, when=al, per_day=2)])
