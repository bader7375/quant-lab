"""Round 109: part of the money in the Saudi plan, part in the capped US rule (arithmetic on accounts that were already tested). Each part runs its own rule with its own cash; shares set back once a year in January;
idle money earns nothing; the riyal is fixed to the dollar, so no currency move."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../r108"))
import together108 as T, lab108 as L, guard108 as G8, risk109 as RK, data107 as D, numpy as np, pandas as pd, pickle
import sim106 as S
R = pickle.load(open(RK.F, "rb")); q = pickle.load(open(os.path.join(D.ROOT, "saudi_accounts.pkl"), "rb")); q = q if isinstance(q, pd.DataFrame) else pd.DataFrame(q); fund = pickle.load(open(os.path.join(D.ROOT, "fund109.pkl"), "rb"))
U = {"1x": "8 x 5% + 20 x 2.5%", "1.5x": "8 x 7.5% + 20 x 3.75%", "2x": "8 x 10% + 20 x 5%"}; us = {k: R[(v, .002, 0)][0].loc["2012-12-31":] for k, v in U.items()}
if __name__ == "__main__":
    print("Saudi accounts:", list(q.columns)); print(" " * 74 + " ".join(f"{e[0]:>10s}" for e in T.E3)); sh = lambda n, e: T.show(n, e, wide=74)
    for c in q.columns: sh("Saudi alone: " + c, q[c].dropna())
    for k in us: sh(f"US Rebound 100 alone, {U[k]}", us[k])
    sh("S&P 500 fund", fund.loc["2012-12-31":]); M = pd.concat([q, pd.DataFrame(us)], axis=1, sort=True).ffill().loc["2013":].resample("ME").last().pct_change().dropna(); print("how much they move together (monthly):\n" + M.corr().round(2).to_string())
    for s in (.25, .5, .75):
        for c in q.columns:
            for k in us: sh(f"{100*(1-s):.0f}% Saudi ({c}) + {100*s:.0f}% US ({k})", T.mix([(1 - s, q[c].dropna()), (s, us[k])]))
    print("\nstress: US costs 0.8%, and US one more day late (Saudi as tested)")
    for c in q.columns:
        for nm, key in (("US costs 0.8%", (U["2x"], .004, 0)), ("US one day late", (U["2x"], .002, 1)), ("US costs 0.1%", (U["2x"], .0005, 0))): sh(f"50% Saudi ({c}) + 50% US (2x), {nm}", T.mix([(.5, q[c].dropna()), (.5, R[key][0].loc["2012-12-31":])]))
