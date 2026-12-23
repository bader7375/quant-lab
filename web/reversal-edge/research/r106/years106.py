"""Round 106: year by year, money at work and longest waits, for the report. Information only; nothing is chosen here.
Usage: RE_WORK=<work folder> python3 years106.py -> r106_years.json next to this file"""
import os, json, numpy as np, pandas as pd
import mix106 as M, r106 as R6, leaders as L
B, X = R6.live_book(); D2 = json.load(open(f"{R6.OUT}/r106_d2.json")); loss = B.LOSS if D2["leave_out_losses"] else None; A = L.strategy_a(B, gated=True)
DAYS = pd.DatetimeIndex(B.dates); le, tr = (lambda s: L.engine(B, loss=loss, w=s / 10)), (lambda s: M.trend_engine(B, X, s)); BOOKS = {"Strategy A alone": [A], "A + Leaders 75%": [A, le(.75)], "A + trend book with ranker 75%": [A, tr(.75)], "A + half of each 75%": [A, le(.375), tr(.375)]}; out = {}
for nm, E in BOOKS.items():
    eq, inv, t, _ = L.run(B, E); eq = eq[eq.index >= "2013-01-01"]; inv = pd.Series(np.asarray(inv).reshape(len(DAYS), -1).sum(1), DAYS)[eq.index]; pk = eq.cummax(); under, best, st = eq < pk * .9999, 0, None
    for d, u in under.items():
        if u and st is None: st = d
        if (not u or d == eq.index[-1]) and st is not None: best = max(best, (d - st).days); st = None if not u else st
    y = (1 + eq.pct_change().fillna(0)).groupby(eq.index.year).prod() - 1
    out[nm] = dict(by_year={int(i): round(float(v), 4) for i, v in y.items()}, losing_years=int((y < 0).sum()), longest_wait_months=round(best / 30.44, 1), below_high_now=round(float(1 - eq.iloc[-1] / pk.iloc[-1]), 4), invested={p: round(float(inv.loc[a:b].mean()), 3) for p, a, b in M.PER})
    print(f"{nm:32s}", " ".join(f"{i} {100 * v:+.1f}" for i, v in y.items()), "|", {k: v for k, v in out[nm].items() if k != "by_year"}, flush=True)
on = pd.Series(np.ravel(L.engine(B, loss=loss)["regime"]), DAYS); out["calm_share_of_days"] = {p: round(float(on.loc[a:b].mean()), 3) for p, a, b in M.PER}; print("share of days with the Leaders' weather IN:", out["calm_share_of_days"])
json.dump(out, open(os.path.join(R6.HERE, "r106_years.json"), "w"), indent=1)
