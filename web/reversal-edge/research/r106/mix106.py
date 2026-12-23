"""Round 106, information after the judged run (nothing here is judged): exact day-by-day numbers for the terminal's mixer.
  1. check: the trend book with the ranker (round 105) in the several-engine account gives round 105's trades;
  2. Strategy A plus a calm engine at 0, 5 ... 75% of the account: the trend book with the ranker, the Leaders, or half of each (addendum 2 of
     PREREG.md: looked at after the exam); and the same with idle money earning the T-bill rate, "interest";
  3. the yardstick: all the money at the T-bill rate and no strategy; Strategy A alone at other position sizes.
One account, one pot of cash, Strategy A served first, 0.2% a side, idle money earns nothing.
Usage: RE_WORK=<work folder> python3 mix106.py -> <work>/r106/r106_mix.json"""
import os, sys, json, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("../r104", "../../fable", "."): sys.path.insert(0, os.path.join(HERE, _p))
import leaders as L, sim106 as S, r106 as R6
from r104 import entries, universe
PER = [("2013-19", "2013-01-01", "2019-12-31"), ("2020-26", "2020-01-01", "2026-12-31"), ("2023-26", "2023-01-01", "2026-12-31")]


def trend_engine(B, X, share=1.0, ml=.50):
    """round 105's rule as one engine: 20 places, 3 buys a day, calmest first, out below the 100-session average or in a storm."""
    storm = X["wx"] >= 2; C, ma = X["C"], X["sma100"]; sig = entries(X)["B120"] & universe(B, X, "paid") & (np.nan_to_num(B.PCT, nan=-1.) >= ml) & np.isfinite(X["atr"])
    ex = (np.isfinite(C) & np.isfinite(ma) & (C < ma)) | storm[:, None]
    return dict(cand=sig, rank=-np.nan_to_num(X["vol"], nan=9), exit=ex, regime=~storm, slots=20, w=share / 20, per_day=3)


def nums(eq): return {p: [round(float(v["g"]), 4), round(float(v["dd"]), 4)] for p, a, b in PER for v in [S.perf(eq, a, b)]}


def main():
    B, X = R6.live_book(); out = {}
    ref = json.load(open(os.path.join(HERE, "../r105/r105_trades.json"))); d = B.dates; k = int(np.searchsorted(d.values, np.datetime64(ref["asof"]), side="right"))
    e, _, t, _ = L.run(B, [trend_engine(B, X)]); day = lambda n: str(d[n].date())
    mine = {(day(r.i), str(B.cols[r.j]), day(r.d1), day(r.xo) if 0 <= r.xo < k else None) for r in t.itertuples() if r.d1 < k}
    theirs = {(a, s, b, x if x is not None and x <= ref["asof"] else None) for a, s, b, _, x, _ in ref["trades"]}
    out["check_r105"] = dict(trades=len(theirs), different=len(mine ^ theirs), alone=nums(e)); print("round 105 in this engine:", out["check_r105"])
    D2 = json.load(open(f"{R6.OUT}/r106_d2.json")); loss = B.LOSS if D2["leave_out_losses"] else None
    A = L.strategy_a(B, gated=True); out["mix"] = {"trendR": {}, "leaders": {}, "both": {}}; out["interest"] = {"trendR": {}, "leaders": {}, "both": {}}; out["missed"] = {}
    le, te = (lambda s: L.engine(B, loss=loss, w=s / 10)), (lambda s: trend_engine(B, X, s))
    for nm, mk in (("trendR", lambda s: [te(s)]), ("leaders", lambda s: [le(s)]), ("both", lambda s: [le(s / 2), te(s / 2)])):
        for s in range(0, 80, 5):
            E = [A] if s == 0 else [A] + mk(s / 100); e, _, t, miss = L.run(B, E); out["mix"][nm][str(s)] = nums(e); out["missed"][f"{nm} {s}"] = int(miss); out["interest"][nm][str(s)] = nums(L.run(B, E, cash=True)[0])
        print(nm, {s: out["mix"][nm][s] for s in ("0", "25", "50", "75")}, "buys missed for lack of cash at 75%:", out["missed"][nm + " 75"]); print("   with interest", {s: out["interest"][nm][s] for s in ("0", "25", "50", "75")})
    cash = pd.Series(np.cumprod(1 + np.nan_to_num(np.ravel(B.rate))), B.dates); out["cash"] = nums(cash); print("all the money at the T-bill rate, no strategy:", out["cash"])
    out["sizes"] = []
    for w in (.01, .015, .02, .025, .03, .04, .05, .075, .10):
        e, _, _, _ = L.run(B, [L.strategy_a(B, gated=True, size=w)]); out["sizes"].append(dict(mult=round(w / .025, 2), pos=w, most=round(10 * w, 3), eras=nums(e))); print("Strategy A at", w, out["sizes"][-1]["eras"])
    json.dump(out, open(f"{R6.OUT}/r106_mix.json", "w"), indent=1)


if __name__ == "__main__": main()
