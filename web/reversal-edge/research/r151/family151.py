"""Round 151: the family of rules. 8 lines x 2 widths x 3 levels x 5 behaviours x 3 market states, long only, seen at the close, bought at the next open.
d = (close - line) / width. A level is how rare d was in the years before (10, 5 or 2 of 100 evenings of all easily traded shares), so no number is chosen by hand.
  r below    first close under the low level            sold at the open after a close at or above the line, or after 20 sessions
  i back     first close back above the low level after a close under it in the last 10 sessions      sold the same way
  a above    first close over the high level            sold at the open after a close under the line, or after 40 sessions
  t touch    the line rose over 10 sessions, the last 10 closes stood above it, today's low touched it and the close held      sold after a close more than one ATR under the line, or after 10 / 20 / 40 sessions
  x cross    first close above the line after 20 closes under it      sold the same way as touch
Market: any | up = the average share stands above its own 60-session VWAP | down = below it"""
import numpy as np, pandas as pd
from numba import njit
import lines151 as L
LEVELS = (10, 5, 2); HOLDS = (10, 20, 40); WX = ("any", "up", "down")
def names(which=L.LINES): return [(b, k, w, v, m) for b in "ria" for k in which for w in "sa" for v in LEVELS for m in WX] + [(b, k, "-", h, m) for b in "tx" for k in which for h in HOLDS for m in WX]


@njit(cache=True)
def run(sig, out, O, F, V, up, step, hold, end):
    """sig: evenings with a signal; out: evenings after which a holder leaves. -> rows (bought, share, sold, result before costs). One place a share: a new signal while holding is ignored."""
    T, N = sig.shape; z = int(sig.sum()) + 1; B, J, K, X, n_ = np.empty(z, np.int64), np.empty(z, np.int64), np.empty(z, np.int64), np.empty(z), 0
    for j in range(N):
        t = 0
        while t < end - 1:
            if not sig[t, j]: t += 1; continue
            i = t + 1; o = O[i, j]; pc = F[t, j]
            if not np.isfinite(o) or V[i, j] <= 0 or o >= pc * (1 + .94 * up[i]): t += 1; continue
            k = i
            while k < end - 1 and not out[k, j] and k - i + 1 < hold: k += 1
            s = k + 1; n = 0
            while s < end and n < 10 and (not np.isfinite(O[s, j]) or O[s, j] <= F[s - 1, j] * (1 - .94 * up[s])): s += 1; n += 1
            if s >= end: break
            big = 0.
            for q in range(i, s + 1):
                if step[q, j] > big: big = step[q, j]
            if big <= .25: B[n_] = i; J[n_] = j; K[n_] = s; X[n_] = (O[s, j] if np.isfinite(O[s, j]) else F[s, j]) / o - 1; n_ += 1
            t = k + 1 if k > t else t + 1
    return B[:n_], J[:n_], K[:n_], X[:n_]


class World:
    """one market with everything a rule may know at each close"""
    def __init__(s, O, H, Lo, C, V, el, dates, up=None, weight=True, which=L.LINES):
        s.O, s.H, s.L, s.C, s.V, s.el, s.dates = O, H, Lo, C, np.nan_to_num(V), el, pd.DatetimeIndex(dates); s.year = s.dates.year.values; s.F = L.ffill(C); s.up = np.full(len(C), 9.) if up is None else up
        st = np.abs(np.diff(np.log(s.F), axis=0, prepend=np.nan)); s.step = np.where(np.isfinite(st), st, 0.); el0 = np.vstack([np.zeros((1, C.shape[1]), bool), el[:-1]])
        with np.errstate(all="ignore"):
            oo = O[1:] / O[:-1] - 1; oo = np.where(el[:-1] & (np.abs(oo) <= .25), oo, np.nan); s.idx = np.r_[1., np.cumprod(1 + np.nan_to_num(np.nanmean(oo, 1)))]                              # the average share, open to open
            r = np.where(el0 & (s.step <= .25), np.diff(np.log(s.F), axis=0, prepend=np.nan), np.nan); m = np.exp(np.cumsum(np.nan_to_num(np.nanmean(r, 1)))); mv = np.where(el0, s.V, 0).sum(1)
        q = np.r_[0, np.cumsum(mv / m)]; v = np.r_[0, np.cumsum(mv)]; t = np.arange(1, len(m) + 1); a = np.maximum(t - 60, 0); s.mline = (v[t] - v[a]) / np.maximum(q[t] - q[a], 1e-12); s.mup = m >= s.mline; s.m = m
        s.R, s.A, s.P = L.lines(dict(H=H, L=Lo, C=C, V=V), s.year, weight, which); s.which = which; s.D = {}
        for k, (c, sd) in s.R.items():
            with np.errstate(all="ignore"): s.D[k, "s"] = ((C - c) / sd).astype("float32"); s.D[k, "a"] = ((C - c) / s.A).astype("float32")

    def levels(s, a, b):
        """the rare distances among easily traded shares between two days: {(line, width): (low levels, high levels)}"""
        w = s.el & ((s.dates >= a) & (s.dates <= b))[:, None]; return {q: (np.nanpercentile(d[w], LEVELS), np.nanpercentile(d[w], [100 - x for x in LEVELS])) for q, d in s.D.items()}

    def rule(s, v, lev, a, b, tail=0):
        """all trades of variant v whose evening lies between a and b and which are sold by b (or up to `tail` sessions later: for the year that is traded, not for the years that teach)"""
        (h, k, w, x, m), T = v, len(s.dates); c = s.R[k][0]; C = s.C; i0, i2 = np.searchsorted(s.dates, pd.Timestamp(a)), np.searchsorted(s.dates, pd.Timestamp(b), side="right"); i1 = min(i2 + tail, T); z = max(0, i0 - 60); S = slice(z, i1); el = s.el[S]; e = np.isfinite(C[S])
        with np.errstate(all="ignore"):
            if h in "ria":
                d = s.D[k, w][S]; lv = lev[k, w][0 if h in "ri" else 1][LEVELS.index(x)]; now = d <= lv if h in "ri" else d >= lv; before = np.vstack([np.zeros((1, d.shape[1]), bool), now[:-1]])
                if h == "i": had = np.zeros_like(now); [had.__ior__(np.vstack([np.zeros((q, d.shape[1]), bool), now[:-q]])) for q in range(1, 11)]; sig = ~now & had & before & np.isfinite(d)
                else: sig = now & ~before
                out = C[S] >= c[S] if h in "ri" else C[S] < c[S]; hold = 20 if h in "ri" else 40
            else:
                above = C[S] > c[S]; g = np.where(np.isfinite(C[S]) & np.isfinite(c[S]), above, False); u = np.where(np.isfinite(C[S]) & np.isfinite(c[S]), ~above, False); cs = lambda q, n: np.cumsum(q, 0) - np.vstack([np.zeros((n, q.shape[1]), int), np.cumsum(q, 0)[:-n]]); sh = lambda q: np.vstack([np.zeros((1, q.shape[1]), q.dtype), q[:-1]])
                if h == "t": rise = c[S] > np.vstack([np.full((10, c.shape[1]), np.inf), c[S][:-10]]); sig = rise & (sh(cs(g, 10)) >= 10) & (s.L[S] <= c[S]) & above
                else: sig = above & (sh(cs(u, 20)) >= 20)
                out = C[S] < c[S] - s.A[S]; hold = x
        sig = sig & el & e; sig[: i0 - z] = False; sig[i2 - z:] = False
        if m != "any": sig = sig & (s.mup[S] if m == "up" else ~s.mup[S])[:, None]
        B, J, K, X = run(sig, out, s.O[S], s.F[S], s.V[S], s.up[S], s.step[S], hold, i1 - z)
        if len(B) == 0: return pd.DataFrame(dict(i=[], j=[], k=[], raw=[], avg=[], z=[]))
        i, k_ = B + z, K + z; zz = s.D[k, "s" if w == "-" else w][i - 1, J]; return pd.DataFrame(dict(i=i, j=J, k=k_, raw=X, avg=s.idx[k_] / s.idx[i] - 1, z=zz))


def net(r, cost=.004): return (1 + r) * (1 - cost / 2) / (1 + cost / 2) - 1


def tmonth(x, month):
    """average of trades and its t, trades of one month counted as one group"""
    n = len(x)
    if n < 2: return np.nan, np.nan
    m = x.mean(); g = pd.Series(x - m).groupby(np.asarray(month)).sum().values; v = (g ** 2).sum() / n ** 2 * len(g) / max(len(g) - 1, 1); return m, m / np.sqrt(v) if v > 0 else np.nan
