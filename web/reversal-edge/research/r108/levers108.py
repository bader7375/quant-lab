"""Round 108, step 2 (opened data): one change at a time. What cuts the falls more than it cuts the growth?"""
import lab108 as L, numpy as np, sys
c = np.clip
V = {"THE RULE (3 + 2 a day, 20 x 5% and 20 x 2.5%)": {},
     "calm half: 15 places": dict(slots=15), "calm half: 12 places": dict(slots=12), "calm half: 10 places": dict(slots=10), "calm half: 8 places": dict(slots=8), "bad half: 10 places": dict(slots2=10), "10 + 10 places": dict(slots=10, slots2=10),
     "buys a day 2 + 1": dict(per_day=2, per_day2=1), "buys a day 1 + 1": dict(per_day=1, per_day2=1), "bad half places 1.25%": dict(w2=.0125), "bad half places 5%": dict(w2=.05),
     "size by the market's swing, 20 days, 1% a day = full": dict(size=lambda W: c(.01 / W["mv20"], .2, 1), size2=lambda W: c(.01 / W["mv20"], .2, 1)), "size by the market's swing, 10 days, 1% a day = full": dict(size=lambda W: c(.01 / W["mv10"], .2, 1), size2=lambda W: c(.01 / W["mv10"], .2, 1)),
     "size by the market's swing against its normal, 20 days": dict(size=lambda W: c(1 / W["mr20"], .2, 1), size2=lambda W: c(1 / W["mr20"], .2, 1)), "same, 10 days": dict(size=lambda W: c(1 / W["mr10"], .2, 1), size2=lambda W: c(1 / W["mr10"], .2, 1)),
     "bad half only: size by the share's 10-day swing (3% = full)": dict(size2=lambda W: c(.03 / W["v10"], .1, 1)), "bad half only: size by the market's swing (1% = full)": dict(size2=lambda W: c(.01 / W["mv10"], .2, 1)),
     "both halves: size by the share's 20-day swing (2% = full)": dict(size=lambda W: c(.02 / W["v20"], .1, 1), size2=lambda W: c(.02 / W["v20"], .1, 1)),
     "no calm buys if the market fell hard in 5 days (< -1)": dict(c_and=lambda W, G: W["m5"] > -1), "no calm buys if the market fell hard in 5 days (< -2)": dict(c_and=lambda W, G: W["m5"] > -2), "no calm buys if the market fell in 20 days (< -1)": dict(c_and=lambda W, G: W["m20"] > -1), "no calm buys if the market fell in 20 days (< 0)": dict(c_and=lambda W, G: W["m20"] > 0),
     "weather turned: sell at the first z3 > 0": dict(sell_turn=0.), "weather turned: sell at the first z3 > 0.5": dict(sell_turn=.5), "weather turned: sell at once": dict(sell_turn=-9.),
     "own dip: share fell 1 more than its market (z3 - m5 < -1)": dict(c_and=lambda W, G: W["z3"] - W["m5"] < -1), "own dip: market itself up over 5 days": dict(c_and=lambda W, G: W["m5"] > 0), "only with the market: market down over 5 days": dict(c_and=lambda W, G: W["m5"] < 0),
     "not the wildest tenth": dict(c_and=lambda W, G: W["volp"] <= .9), "not the wildest third": dict(c_and=lambda W, G: W["volp"] <= .667), "leaders above their 200-day average": dict(c_and=lambda W, G: W["up"]), "leaders within 15% of the 1-year high": dict(c_and=lambda W, G: W["hi"] >= -.15),
     "bad half: storms only (< -1.18)": dict(storm_ms=-1.18), "bad half: deep storms only (< -2.53)": dict(storm_ms=-2.53), "bad half: S <= -3": dict(storm=-3.), "bad half: after an up day (close in the upper half)": dict(b_and=lambda W, G: W["ibs"] > .5), "bad half: not in the first days (market 5 days > -2)": dict(b_and=lambda W, G: W["m5"] > -2),
     "sell at +0.5": dict(sell=.5), "sell at 0": dict(sell=0.), "longest hold 10": dict(cap=10), "world and market above 0": dict(calm=0.)}
if __name__ == "__main__": L.table(sys.argv[1], V, workers=int(sys.argv[2]))
