"""Round 152, part B: every dip under the 20-session VWAP with what was known that evening. One row = one possible purchase.
A dip: the close is `depth` or more standard deviations under the 20-session VWAP and the evening before it was not. Bought at the next open, sold at the open after the first close at or above the line, or after 20 sessions.
record  the share's own average result over the average share in its dips (1.5 or deeper) of the last five years, pulled toward the average of its market (30 made-up average dips)
hits    how often those dips were back at the line within 20 sessions, pulled the same way        many  how many they were (log)
z       how deep   day  the share's move that day over the market   r5 r20 r250  its move over 5, 20, 250 sessions over the market   vol  its usual daily move   late  volume line over plain average   busy  money of the day against the usual day
mk5 mk20 mk60 the average share's move over 5, 20, 60 sessions in its own usual size   crowd  part of the shares that are 1.5 or deeper under their line   up  the average share above its own 60-session VWAP"""
import os, sys, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r151",)]
import family151 as F, lines151 as L
FACTS = "record hits many z day r5 r20 r250 vol late busy mk5 mk20 mk60 crowd up".split()


def back(X, n=1): return np.vstack([np.full((n, X.shape[1]), np.nan), X[:-n]])


def table(W, cost=.004, depths=(1.5, 2.), hold=20, line="m"):
    C, F_ = W.C, W.F; T_, N = C.shape; g = np.isfinite(C); none = np.zeros(C.shape, bool); m = W.R[line][0]; d = W.D[line, "s"]; o = []
    with np.errstate(all="ignore"):
        lr = np.log(F_ / back(F_)); lr = np.where(np.abs(lr) <= .4, lr, np.nan); a = np.nan_to_num(np.nanmean(np.where(W.el, lr, np.nan), 1)); ca = np.cumsum(a); vol = pd.DataFrame(lr).rolling(60, min_periods=40).std().values; mv = pd.Series(a).rolling(60, min_periods=40).std().values
        rel = lambda n: np.log(F_ / back(F_, n)) - (ca - np.r_[np.full(n, np.nan), ca[:-n]])[:, None]; mk = lambda n: (ca - np.r_[np.full(n, np.nan), ca[:-n]]) / (mv * np.sqrt(n)); late = m / L.rmean(W.P, 20, 16) - 1; busy = np.log(W.V / back(pd.DataFrame(np.where(W.V > 0, W.V, np.nan)).rolling(60, min_periods=30).median().values)); crowd = np.where(W.el & g & (d <= -1.5), 1, 0).sum(1) / np.maximum((W.el & g).sum(1), 1)
        R = {5: rel(5), 20: rel(20), 250: rel(250)}; M = {n: mk(n) for n in (5, 20, 60)}; out = np.nan_to_num(C >= m).astype(bool)
        for z in depths:
            now = d <= -z; sig = np.nan_to_num(now & ~np.vstack([none[:1], now[:-1]]) & W.el & g).astype(bool); B, J, K, X = F.run(sig, out, W.O, W.F, W.V, W.up, W.step, hold, T_); i = B - 1
            T = pd.DataFrame(dict(i=B, j=J, k=K, raw=X, avg=W.idx[K] / W.idx[B] - 1, depth=z, z=d[i, J], day=lr[i, J] - a[i], r5=R[5][i, J], r20=R[20][i, J], r250=R[250][i, J], vol=vol[i, J], late=late[i, J], busy=busy[i, J], mk5=M[5][i], mk20=M[20][i], mk60=M[60][i], crowd=crowd[i], up=W.mup[i].astype(float))); T["back"] = (K - B < hold).astype(float); o.append(T)
    T = pd.concat(o, ignore_index=True); T["net"] = F.net(T.raw, cost); T["on"] = T.net - T.avg; T["y"] = W.year[T.i.values - 1]; T["ys"] = W.year[T.k.values]; T["mon"] = (W.dates.year.values * 12 + W.dates.month.values)[T.i.values]; return T


def remember(T, back_=5, k=30, least=5):
    """add record, hits, many: from the dips of 1.5 sold before the year began"""
    T = T.copy(); [T.__setitem__(c, np.nan) for c in ("record", "hits", "many")]; P = T[T.depth == 1.5]
    for y in sorted(T.y.unique()):
        p = P[(P.y >= y - back_) & (P.ys < y)]
        if len(p) < 100: continue
        a = p.groupby("j").agg(s=("on", "sum"), h=("back", "sum"), n=("on", "size")); a = a[a.n >= least]; m, h = p.on.mean(), p.back.mean(); w = T.y == y; j = T.j[w]; T.loc[w, "record"] = j.map((a.s + k * m) / (a.n + k) - m).values; T.loc[w, "hits"] = j.map((a.h + k * h) / (a.n + k) - h).values; T.loc[w, "many"] = j.map(np.log(a.n)).values
    return T
