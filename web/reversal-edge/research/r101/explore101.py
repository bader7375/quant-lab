"""Round 101 exploration (design eras only: 2004-12 library, 2013-19 frozen live panel cut at 2019-12-31): short-term reversal
families, each buying at most 3 stocks a day at the next open, held 1-5 sessions or to the first up close. Judged per event day
(each day's trades average to one number) and, above all, for PERSISTENCE: the average must be above 0 in each of the four parts
of the design years (2004-08, 2009-12, 2013-16, 2017-19), the lesson of round 100.
Usage: cd <work>/r27 && RE_WORK=<work> python3 <repo>/research/r101/explore101.py > explore101.out"""
import os, sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r100")); sys.path.insert(0, os.path.join(HERE, "../strat26"))
import r100data as RD
from engine import first_touch
PARTS = {"2004-08": ("2004-01-01", "2008-12-31", "old"), "2009-12": ("2009-01-01", "2012-12-31", "old"), "2013-16": ("2013-01-01", "2016-12-31", "live"), "2017-19": ("2017-01-01", "2019-12-31", "live")}
HOLDS = (1, 2, 3, 5, "up")


def first(cond):
    c = np.nan_to_num(cond, nan=0).astype(bool); p = np.zeros_like(c); p[1:] = c[:-1]; return c & ~p


def tables(B, X):
    """market and stock tables every family needs, from data up to each close."""
    T, N = B.T, B.N; mr = np.nan_to_num(np.expm1(B.mret.values), nan=0.); MS = np.asarray(B.MS, float); storm = np.isfinite(MS) & (MS <= -1.18); calm = np.isfinite(MS) & (MS > -1.18)
    storm5 = pd.Series(storm.astype(float)).rolling(5, min_periods=1).max().values > 0
    lm = np.log1p(mr); m2 = np.expm1(lm + np.r_[0, lm[:-1]])
    idx = pd.Series(X["idx"]).ffill(); low20 = idx.rolling(20, min_periods=15).min(); dd = idx / idx.rolling(250, min_periods=120).max() - 1
    turn = ((idx / low20 - 1 >= .04) & (dd.rolling(20, min_periods=15).min() <= -.10)).values; turn_first = turn & ~(pd.Series(turn.astype(float)).shift(1).rolling(20, min_periods=1).max().fillna(0).values > 0)
    r1 = X["r1"]; C = B.C.values; r2 = C / np.vstack([np.full((2, N), np.nan), C[:-2]]) - 1; r5 = X["r5"]
    val = X["val"]; medv = np.nanmedian(np.where(B.EL, val, np.nan), axis=1); big = np.nan_to_num(val, nan=0) >= np.nan_to_num(medv, nan=9e18)[:, None]
    from sectors import industry
    sec = np.array([industry(str(c).split("~")[0]) for c in B.cols]); secret = np.full((T, N), np.nan)
    for g in np.unique(sec):
        m = sec == g; v = np.where(B.EL[:, m], r1[:, m], np.nan); cnt = np.isfinite(v).sum(1); avg = np.where(cnt >= 3, np.nanmean(v, axis=1), np.nan); secret[:, m] = avg[:, None]
    lim_dn = np.nan_to_num(r1, nan=0) <= -.095; prev_lim = np.vstack([np.zeros((1, N), bool), lim_dn[:-1]])
    return dict(mr=mr, m2=m2, storm=storm, calm=calm, storm5=storm5, turn_first=turn_first, r1=r1, r2=r2, r5=r5, big=big, secret=secret, prev_lim=prev_lim)


def families(B, X, Q):
    """name -> (candidate table, pick key (lower = picked first)). Candidates are liquid stocks at the close."""
    EL = B.EL; r1, r2, r5 = Q["r1"], Q["r2"], Q["r5"]; ZC = B.ZC.values; VOL = B.VOL; nan9 = lambda a: np.nan_to_num(a, nan=9.)
    fell = nan9(r1) < 0; F = {}
    cs = (Q["mr"] <= -.015) & Q["calm"]
    F["ref: calm shock 1.5%, biggest fall (round 100)"] = (cs[:, None] & fell & EL, nan9(r1))
    F["calm shock 1.5%, biggest fall, large stocks"] = (cs[:, None] & fell & EL & Q["big"], nan9(r1))
    F["calm shock 1.5%, biggest fall, uptrend"] = (cs[:, None] & fell & EL & np.asarray(X["up200"], bool), nan9(r1))
    F["calm shock 2.5%, biggest fall"] = (((Q["mr"] <= -.025) & Q["calm"])[:, None] & fell & EL, nan9(r1))
    for x in (.01, .015, .02):
        td = (Q["mr"] >= x) & Q["storm5"]
        F[f"relief day +{100 * x:.1f}% after a storm, most stretched"] = (td[:, None] & EL, nan9(ZC))
        F[f"relief day +{100 * x:.1f}% after a storm, biggest 5-day losers"] = (td[:, None] & EL, nan9(r5))
    F["turn-window opening, most stretched"] = (Q["turn_first"][:, None] & EL, nan9(ZC))
    tw = (Q["m2"] <= -.025) & Q["calm"]
    F["calm 2-day market drop 2.5%, biggest 2-day losers"] = (tw[:, None] & (nan9(r2) < 0) & EL, nan9(r2))
    ss = Q["calm"][:, None] & (np.nan_to_num(Q["secret"], nan=0) <= -.03) & ((np.nan_to_num(Q["secret"], nan=0) - Q["mr"][:, None]) <= -.02)
    F["sector shock 3% on a calm day, biggest fall"] = (ss & fell & EL, nan9(r1))
    F["first up day after limit-down, most volatile"] = (Q["prev_lim"] & (np.nan_to_num(r1, nan=-1) > 0) & EL, -np.nan_to_num(VOL, nan=-9))
    sw = first(np.nan_to_num(ZC, nan=9) <= -2.5) & Q["storm"][:, None] & EL
    F["swing cross -2.5 in a storm, most volatile (price only)"] = (sw, -np.nan_to_num(VOL, nan=-9))
    return F


def day_avgs(B, cand, key, a, b, hold, cost=.004, k=3):
    d = B.dates; ia, ib = np.searchsorted(d.values, np.datetime64(a)), np.searchsorted(d.values, np.datetime64(b), side="right")
    Of, Cf, T = B.Of, B.Cf, B.T; side = cost / 2; out = []
    for t in np.where(cand[ia:ib].any(1))[0] + ia:
        if t + 2 >= T: continue
        c = np.where(cand[t])[0]; js = c[np.argsort(key[t, c], kind="stable")[:k]]; d1 = t + 1; res = []
        for j in js:
            if hold == "up":
                xo = d1 + 5
                for q in range(5):
                    if d1 + q < T and Cf[d1 + q, j] > Cf[d1 + q - 1, j]: xo = d1 + q + 1; break
            else: xo = d1 + hold
            if xo < T and Of[d1, j] > 0: res.append(Of[xo, j] * (1 - side) / (Of[d1, j] * (1 + side)) - 1)
        if res: out.append((t, float(np.mean(res)), len(res)))
    return pd.DataFrame(out, columns=["t", "avg", "n"])


if __name__ == "__main__":
    P = {"old": RD.panel("old"), "live": RD.panel("live", end="2019-12-31")}; Q = {k: tables(*v) for k, v in P.items()}; FAM = {k: families(*P[k], Q[k]) for k in P}
    RES = {}; names = list(FAM["old"])
    print("per event day (each day counts once), 0.4% round trip: average in each part of the design years | days a year | 2013-19 at 0.8%")
    for nm in names:
        for hold in HOLDS:
            row = {}; line = []
            for part, (a, b, era) in PARTS.items():
                B, X = P[era]; cand, key = FAM[era][nm]; D = day_avgs(B, cand, key, a, b, hold); yrs = (pd.Timestamp(b) - pd.Timestamp(a)).days / 365.25
                row[part] = dict(days=len(D), py=len(D) / yrs, trades=float(D.n.sum() / yrs) if len(D) else 0, avg=float(D.avg.mean()) if len(D) else None)
                line.append(f"{part} {100 * row[part]['avg']:+5.2f}% ({row[part]['py']:4.1f}/yr)" if row[part]["avg"] is not None else f"{part}   n/a")
            B, X = P["live"]; cand, key = FAM["live"][nm]; D8 = day_avgs(B, cand, key, "2013-01-01", "2019-12-31", hold, cost=.008)
            row["2013-19 at 0.8%"] = float(D8.avg.mean()) if len(D8) else None
            ok = all(row[p]["avg"] is not None and row[p]["avg"] > 0 and row[p]["days"] >= 10 for p in PARTS) and (row["2013-19 at 0.8%"] or -1) > 0
            row["persistent"] = bool(ok); row["worst_part"] = min((row[p]["avg"] for p in PARTS if row[p]["avg"] is not None), default=None); RES[f"{nm} | hold {hold}"] = row
            print(f"{nm[:56]:56s} hold {str(hold):3s} | " + " | ".join(line) + f" | 0.8%: {100 * (row['2013-19 at 0.8%'] or 0):+5.2f}% | {'PERSISTENT' if ok else '-'}", flush=True)
    keep = sorted([k for k, v in RES.items() if v["persistent"]], key=lambda k: -RES[k]["worst_part"])
    print("\npersistent (every part above 0, at least 10 event days in each, 2013-19 above 0 at 0.8%), best worst part first:")
    for k in keep: print(f"  {k}: worst part {100 * RES[k]['worst_part']:+.2f}%, trades a year 2013-16 {RES[k]['2013-16']['trades']:.0f}, 2017-19 {RES[k]['2017-19']['trades']:.0f}")
    if not keep: print("  none")
    json.dump(RES, open(os.path.join(HERE, "explore101.json"), "w"), indent=1, default=float)
