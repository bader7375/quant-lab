"""Round 151, part C: three footprints of big money, joined into one mark. Nothing is learned: three equal votes, directions fixed on the practice years.
  late    the 20-session VWAP over the plain average of the same days: above 0 = most shares changed hands at the high prices of the month, those buyers are trapped            vote: low is good
  day     the close against the VWAP since the biggest-money day of the last 250 sessions, in standard deviations: above 0 = the buyers of that day are winning                vote: high is good
  breaks  how often in 60 sessions the price broke the low of the 20 sessions before and closed back above it, weighted by the money of the day                               vote: few is good
Mark = the average of the three places among the evening's easily traded shares (-0.5 worst, +0.5 best). An unknown fact counts as the middle; at least two must be known.
usual(W): eight ordinary signs (falls and rises of 5, 20, 60, 250 sessions, usual daily move, money, busy week, biggest day). beyond = what is left of the mark after they are taken out each evening."""
import numpy as np, pandas as pd, lines151 as L, facts151 as FA
VOTES = dict(late=-1, day=1, breaks=-1)


def feet(W):
    C, F, V = W.C, W.F, np.where(W.V > 0, W.V, np.nan); Lo = np.where(np.isfinite(W.L), np.fmin(W.L, C), C)
    with np.errstate(all="ignore"):
        late = W.R["m"][0] / L.rmean(W.P, 20, 16) - 1; day = W.D["b", "s"].astype(float); lo20 = FA.back(FA.roll(Lo, 20, "min"), 1); w = V / FA.roll(V, 60, "mean"); br = FA.roll(np.where((Lo < lo20) & (C > lo20), w, 0.), 60)
    return dict(late=late, day=day, breaks=br)


def usual(W):
    F, C = W.F, W.C
    with np.errstate(all="ignore"):
        lr = np.log(F / FA.back(F, 1)); lr = np.where(np.isfinite(C) & (np.abs(lr) <= .25), lr, np.nan); U = {f"r{n}": np.log(F / FA.back(F, n)) for n in (5, 20, 60, 250)}; V = np.where(W.V > 0, W.V, np.nan); U["vol"] = FA.roll(lr, 60, "std", 40); U["money"] = np.log(FA.roll(V, 20, "median", 10)); U["busy"] = np.log(FA.roll(V, 5, "mean", 3) / FA.roll(V, 60, "mean", 30)); U["maxd"] = FA.roll(lr, 20, "max", 15)
    return U


def place(x): r = pd.Series(x).rank().values; n = np.isfinite(x).sum(); return (r - .5) / max(n, 1) - .5


def evening(X, U, el, t):
    """-> shares, mark, beyond, the three places"""
    e = np.flatnonzero(el[t]); M = np.array([s * place(X[k][t, e]) for k, s in VOTES.items()]); known = np.isfinite(M).sum(0) >= 2; mark = np.where(known, np.nan_to_num(M).mean(0), np.nan)
    if U is None: return e, mark, None, M
    B = np.c_[np.ones(len(e)), *[np.nan_to_num(place(u[t, e])) for u in U.values()]]; g = np.isfinite(mark); rest = np.full(len(e), np.nan)
    if g.sum() > 20: z = place(np.where(g, mark, np.nan)); rest[g] = z[g] - B[g] @ np.linalg.lstsq(B[g], z[g], rcond=None)[0]
    return e, mark, rest, M


def judge(W, h=20, step=5, a=None, b=None, X=None, U=None, need=30, cost=None):
    """every `step` sessions: rank correlation of mark, beyond and each vote with the result of the next h sessions (next open to open); best and worst fifth over the average share"""
    X = X or feet(W); U = U or usual(W); T = len(W.dates); i0 = 0 if a is None else np.searchsorted(W.dates, pd.Timestamp(a)); i1 = T if b is None else np.searchsorted(W.dates, pd.Timestamp(b), side="right"); o = []
    for t in range(i0, min(i1, T - h - 1), step):
        e, mark, rest, M = evening(X, U, W.el, t); r = W.O[t + 1 + h, e] / W.O[t + 1, e] - 1; g = np.isfinite(r) & np.isfinite(mark) & (np.abs(r) < .8)
        if g.sum() < need: continue
        R = place(np.where(g, r, np.nan)); c = lambda x: float(np.corrcoef(place(np.where(g, x, np.nan))[g & np.isfinite(x)], R[g & np.isfinite(x)])[0, 1]) if (g & np.isfinite(x)).sum() > 10 else np.nan; q = place(np.where(g, mark, np.nan)); q2 = place(np.where(g, rest, np.nan)); av = r[g].mean()
        o.append((W.dates[t], int(g.sum()), c(mark), c(rest), *[c(m) for m in M], r[g & (q > .3)].mean() - av, r[g & (q < -.3)].mean() - av, r[g & (q2 > .3)].mean() - av))
    return pd.DataFrame(o, columns=["date", "n", "ic", "beyond", *VOTES, "best", "worst", "best_b"]).set_index("date")


def tell(D, h=20, step=5):
    """averages and t (windows that overlap counted as one group)"""
    k = max(1, int(np.ceil(h / step))); m = len(D) // k; g = lambda x: x[:m * k].reshape(m, k); o = {}
    for c in D.columns[1:]: x = D[c].values.astype(float); z = np.nanmean(g(x), 1); z = z[np.isfinite(z)]; o[c] = (100 * np.nanmean(x), z.mean() / z.std(ddof=1) * np.sqrt(len(z)) if len(z) > 2 else np.nan)
    return o
