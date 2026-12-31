"""Round 152, the money question: does a share's own past tell which way of trading fits it next year?
Nine simple ways, one trade at a time in a share, seen at the close, bought at the next open, result over the average share on the same days, after 0.4%.
Each January, for every share and way: the average result of the last five years, pulled toward the average of all shares (weight n / (n + 30)). A share trades, for one year, its best way if that mark is above 0.
Compared with (a) the same number of trades from the way that was best for ALL shares, (b) the same machine with the names mixed up: a share gets another share's past."""
import os, sys, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r151", "../r147")]
import lines151 as L, family151 as F
WAYS = {"dip": "2 standard deviations under its 20-session VWAP, held until it is back at the line, 20 sessions at most", "shake": "false break: under its 20-session low during the day, closed back above; held 10 sessions", "high": "first close above its 20-session high; held 20 sessions", "touch": "falls back to its rising 60-session VWAP and holds; held 10 sessions",
        "cross": "first close above its 60-session VWAP after 20 closes under it; held 20 sessions", "bigup": "up 3% or more on three times the usual money; held 10 sessions", "bigdown": "down 3% or more on three times the usual money; held 10 sessions", "quiet": "closes above its 20-session high after its quietest month of the year; held 20 sessions", "weak": "the worst week of the market's shares (lowest tenth of 5 sessions); held 5 sessions"}


def back(X, n=1): return np.vstack([np.full((n, X.shape[1]), np.nan), X[:-n]])
def roll(X, n, how, least=None): return getattr(pd.DataFrame(X).rolling(n, min_periods=least or n), how)().values
def past(B, n): c = np.cumsum(B, 0); return (np.vstack([np.zeros((1, B.shape[1]), int), c[:-1]]) - np.vstack([np.zeros((n + 1, B.shape[1]), int), c[:-n - 1]]))          # how many of the n sessions before


def signals(W):
    C, H, Lo, V, O = W.C, np.where(np.isfinite(W.H), W.H, W.C), np.where(np.isfinite(W.L), W.L, W.C), W.V, W.O; g = np.isfinite(C); F_ = W.F; S = {}
    with np.errstate(all="ignore"):
        r = np.log(F_ / back(F_)); r = np.where(g & (np.abs(r) <= .25), r, np.nan); lo20, hi20 = back(roll(Lo, 20, "min", 15)), back(roll(H, 20, "max", 15)); q = W.R["q"][0]; m = W.R["m"][0]; busy = V / back(roll(np.where(V > 0, V, np.nan), 60, "median", 30)); none = np.zeros(C.shape, bool)
        d = W.D["m", "s"]; now = d <= -2; S["dip"] = (now & ~np.vstack([none[:1], now[:-1]]), C >= m, 20); s = (Lo < lo20) & (C > lo20) & (back(Lo) >= back(lo20)); S["shake"] = (s, none, 10); top = C > hi20; first = top & (past(top, 10) == 0); S["high"] = (first, none, 20)
        ab, un = np.where(np.isfinite(q), C > q, False), np.where(np.isfinite(q), C <= q, False); S["touch"] = ((q > back(q, 10)) & (past(ab, 10) >= 10) & (Lo <= q) & ab, none, 10); S["cross"] = (ab & (past(un, 20) >= 20), none, 20); S["bigup"] = ((r >= np.log(1.03)) & (busy >= 3), none, 10); S["bigdown"] = ((r <= np.log(.97)) & (busy >= 3), none, 10)
        sd = roll(r, 20, "std", 15); q10 = back(roll(sd, 250, "quantile" if False else "min", 120)); S["quiet"] = (first & (back(sd) <= q10 * 1.15), none, 20); r5 = np.log(F_ / back(F_, 5)); e = np.where(W.el & np.isfinite(r5), r5, np.nan); cut = np.nanpercentile(np.where(np.isfinite(e).sum(1)[:, None] >= 30, e, 9.), 10, axis=1); S["weak"] = (e <= cut[:, None], none, 5)
    return {k: (np.nan_to_num(a).astype(bool) & W.el & g, np.nan_to_num(b).astype(bool), h) for k, (a, b, h) in S.items()}


def trades(W, S):
    o = []
    for w, (sig, out, h) in S.items():
        B, J, K, X = F.run(sig, out, W.O, W.F, W.V, W.up, W.step, h, len(W.dates)); o.append(pd.DataFrame(dict(way=w, i=B, j=J, k=K, raw=X, avg=W.idx[K] / W.idx[B] - 1)))
    T = pd.concat(o, ignore_index=True); T["net"] = F.net(T.raw); T["on"] = T.net - T.avg; T["y"] = W.year[T.i.values - 1]; T["ys"] = W.year[T.k.values]; T["mon"] = (W.dates.year.values * 12 + W.dates.month.values)[T.i.values]; return T


def machine(T, N, years, back_=5, k=30, names=None, minmark=0.):
    """-> rows of the traded years. names: a mix of the share numbers (the past of share names[j] is used for share j)"""
    ways = list(WAYS); wi = {w: a for a, w in enumerate(ways)}; W_, J, Y, YS, ON = T.way.map(wi).values, T.j.values, T.y.values, T.ys.values, T.on.values; got = []
    for y in years:
        p = (Y >= y - back_) & (YS < y); s = np.zeros((len(ways), N)); n = np.zeros((len(ways), N)); np.add.at(s, (W_[p], J[p]), ON[p]); np.add.at(n, (W_[p], J[p]), 1); al = s.sum(1) / np.maximum(n.sum(1), 1); mark = (s + k * al[:, None]) / (n + k)
        if names is not None: mark = mark[:, names]
        best = mark.argmax(0); ok = mark.max(0) > minmark; now = np.flatnonzero(Y == y); take = now[(best[J[now]] == W_[now]) & ok[J[now]]]; got.append(take)
    return np.concatenate(got)


def pooled(T, years, back_=5):
    got = []
    for y in years: p = T[(T.y >= y - back_) & (T.ys < y)].groupby("way").on.mean(); w = p.idxmax(); got.append(np.flatnonzero((T.y == y) & (T.way == w)) if p.max() > 0 else np.zeros(0, int))
    return np.concatenate(got)
