"""Round 101 exploration b (design eras only): the relief day. After a storm (market momentum -1.18 or lower at a close in the
last few sessions), the market's first strong up day: buy the 3 most stretched liquid stocks at the next open, hold h sessions.
Where did it fail (2004-08) and where did it work (2009-19)? Splits by the market's depth (fall from its 1-year high), the
market's 1-year trend, and the storm's age; per event day, per part of the design years, per year.
Usage: cd <work>/r27 && RE_WORK=<work> python3 <repo>/research/r101/explore101b.py > explore101b.out"""
import os, sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "../r100")); sys.path.insert(0, os.path.join(HERE, "../strat26"))
import r100data as RD
from explore101 import tables, day_avgs, PARTS


def relief(B, X, Q, x=.015, look=5, first_only=False, depth=None, trend=None):
    MS = np.asarray(B.MS, float); storm = np.isfinite(MS) & (MS <= -1.18)
    rec = pd.Series(storm.astype(float)).rolling(look, min_periods=1).max().values > 0
    day = (Q["mr"] >= x) & rec
    if first_only:                                                             # only the first such day after the storm
        prev = pd.Series(day.astype(float)).shift(1).rolling(10, min_periods=1).max().fillna(0).values > 0; day = day & ~prev
    idx = pd.Series(X["idx"]).ffill(); fall = (idx / idx.rolling(250, min_periods=120).max() - 1).values; yr = (idx / idx.shift(250) - 1).values
    if depth is not None: day = day & (np.nan_to_num(fall, nan=0) > -depth)
    if trend is not None: day = day & (np.nan_to_num(yr, nan=0) > trend)
    return day[:, None] & B.EL, np.nan_to_num(B.ZC.values, nan=9.), fall, yr


if __name__ == "__main__":
    P = {"old": RD.panel("old"), "live": RD.panel("live", end="2019-12-31")}; Q = {k: tables(*v) for k, v in P.items()}; RES = {}
    fm = lambda v: f"{100 * v:+5.2f}%" if v is not None else "  n/a"
    def row(nm, kw, hold):
        out = {}; line = []
        for part, (a, b, era) in PARTS.items():
            B, X = P[era]; cand, key, _, _ = relief(B, X, Q[era], **kw); D = day_avgs(B, cand, key, a, b, hold); yrs = (pd.Timestamp(b) - pd.Timestamp(a)).days / 365.25
            out[part] = dict(days=len(D), py=len(D) / yrs, avg=float(D.avg.mean()) if len(D) else None, years={int(y): float(v) for y, v in D.groupby(B.dates[D.t].year).avg.mean().items()} if len(D) else {})
            line.append(f"{part} {fm(out[part]['avg'])} ({out[part]['py']:4.1f}/yr)")
        B, X = P["live"]; cand, key, _, _ = relief(B, X, Q["live"], **kw); D8 = day_avgs(B, cand, key, "2013-01-01", "2019-12-31", hold, cost=.008)
        out["c8"] = float(D8.avg.mean()) if len(D8) else None
        out["persistent"] = bool(all(out[p]["avg"] is not None and out[p]["avg"] > 0 and out[p]["days"] >= 8 for p in PARTS) and (out["c8"] or -1) > 0)
        RES[f"{nm} | hold {hold}"] = out
        print(f"{nm:58s} hold {hold:2d} | " + " | ".join(line) + f" | 2013-19 at 0.8% {fm(out['c8'])} | {'PERSISTENT' if out['persistent'] else '-'}", flush=True)
        return out
    print("== the relief day by depth and trend (most stretched 3, market +1.5% within 5 sessions of a storm close)")
    for hold in (3, 5, 10):
        row("all", dict(), hold)
        for dep in (.20, .25, .30, .35): row(f"market less than {int(100 * dep)}% below its 1-year high", dict(depth=dep), hold)
        for tr in (-.30, -.20, -.10): row(f"market's 1-year change above {int(100 * tr)}%", dict(trend=tr), hold)
        row("first relief day only", dict(first_only=True), hold)
        for x in (.01, .02): row(f"market +{100 * x:.1f}%", dict(x=x), hold)
        row("storm within 10 sessions", dict(look=10), hold)
        print()
    print("== where the 2004-08 losses came from (hold 5, all relief days): per year, 2004-19")
    for era, (a, b) in (("old", ("2004-01-01", "2012-12-31")), ("live", ("2013-01-01", "2019-12-31"))):
        B, X = P[era]; cand, key, fall, yr = relief(B, X, Q[era]); D = day_avgs(B, cand, key, a, b, 5); D["year"] = B.dates[D.t].year; D["fall"] = fall[D.t]; D["yr"] = yr[D.t]
        for y, g in D.groupby("year"): print(f"  {y}: {len(g):2d} days, average {100 * g.avg.mean():+6.2f}%, market fall from its high {100 * g.fall.mean():5.1f}%, market 1-year change {100 * g.yr.mean():+6.1f}%")
    json.dump(RES, open(os.path.join(HERE, "explore101b.json"), "w"), indent=1, default=float)
