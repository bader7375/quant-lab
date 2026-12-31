"""Round 151: the average price paid (VWAP) in eight forms, two widths, and what a share does around them.
Everything at session t uses sessions up to t only. Price of a day = (high + low + close) / 3; weight = shares traded (money / price of the day). weight=False gives the plain average: the same machine without volume.
Lines:  m = last 20 sessions, q = last 60, y = last 250, c = since the first session of the calendar year, l = since the lowest low of the last 250 sessions, h = since the highest high,
        b = since the day with the most money of the last 250 sessions, k = the holders' average cost (every day the day's buyers replace the same part of all holders; a usual year of trading replaces about two thirds)
Widths: s = standard deviation of the prices paid around the line (at least half an ATR), a = ATR, the usual daily range of 14 sessions. A price that stands still has no width (unknown)."""
import numpy as np
LINES = "m q y c l h b k".split(); ROLL = dict(m=20, q=60, y=250); LOOK = 250


def price(H, L, C): return (np.where(np.isfinite(H), H, C) + np.where(np.isfinite(L), L, C) + C) / 3


def atr(H, L, C, n=14):
    F = ffill(C); pc = np.vstack([np.full((1, C.shape[1]), np.nan), F[:-1]]); h, l = np.where(np.isfinite(H), H, C), np.where(np.isfinite(L), L, C); tr = np.fmax(h, pc) - np.fmin(l, pc); tr = np.where(np.isfinite(C), tr, np.nan); return rmean(tr, n, n // 2)


def ffill(X):
    ix = np.where(np.isfinite(X), np.arange(len(X))[:, None], 0); np.maximum.accumulate(ix, axis=0, out=ix); Y = X[ix, np.arange(X.shape[1])]; return Y


def rmean(X, n, least):
    g = np.isfinite(X); s = np.cumsum(np.where(g, X, 0.), 0); k = np.cumsum(g, 0); s0 = np.vstack([np.zeros((n, X.shape[1])), s[:-n]]) if len(X) > n else np.zeros_like(s); k0 = np.vstack([np.zeros((n, X.shape[1]), int), k[:-n]]) if len(X) > n else np.zeros_like(k)
    a, b = s - s0[:len(X)], k - k0[:len(X)]; return np.where(b >= least, a / np.maximum(b, 1), np.nan)


def extreme(X, n=LOOK, low=True):
    """index of the lowest (highest) value of the last n sessions, the newest one if equal"""
    T, N = X.shape; Y = np.where(np.isfinite(X), X, np.inf if low else -np.inf); Y = Y if low else -Y; best = np.zeros((T, N), int); at = np.zeros(N, int); val = Y[0].copy(); cols = np.arange(N)
    for t in range(1, T):
        gone = at < t - n + 1
        if gone.any(): a = max(0, t - n + 1); w = Y[a:t, gone]; k = len(w) - 1 - np.argmin(w[::-1], 0); at[gone] = a + k; val[gone] = w[k, np.arange(k.size)]
        new = Y[t] <= val; at[new] = t; val[new] = Y[t][new]; best[t] = at
    return best


def lines(p, year, weight=True, which=LINES):
    """p: dict H L C V (money). year: calendar year of every session. -> {name: (line, sd)}, atr, the day's price"""
    P = price(p["H"], p["L"], p["C"]); g = np.isfinite(P) & (np.nan_to_num(p["V"]) > 0); q = np.where(g, np.nan_to_num(p["V"]) / np.where(g, P, 1.), 0.) if weight else g.astype(float); x = np.where(g, P, 0.); T, N = P.shape; A = atr(p["H"], p["L"], p["C"]); col = np.arange(N)
    base = np.where(g.any(0), P[g.argmax(0), col], 1.); z = np.where(g, x / base, 0.); c0 = np.vstack([np.zeros((1, N)), np.cumsum(q, 0)]); c1 = np.vstack([np.zeros((1, N)), np.cumsum(q * z, 0)]); c2 = np.vstack([np.zeros((1, N)), np.cumsum(q * z * z, 0)]); cn = np.vstack([np.zeros((1, N), int), np.cumsum(g, 0)])
    def span(a, least):                                                          # a: first session of the window, for every session and share
        t = np.arange(1, T + 1)[:, None]; w = c0[t, col] - c0[a, col]; m = (c1[t, col] - c1[a, col]) / np.where(w > 0, w, np.nan); v = (c2[t, col] - c2[a, col]) / np.where(w > 0, w, np.nan) - m * m; n = cn[t, col] - cn[a, col]; ok = n >= least; return np.where(ok, m * base, np.nan), np.where(ok, np.sqrt(np.maximum(v, 0)) * base, np.nan)
    O = {}
    for k in which:
        if k in ROLL: n = ROLL[k]; a = np.maximum(np.arange(T) - n + 1, 0)[:, None] + np.zeros(N, int); O[k] = span(a, int(.8 * n))
        elif k == "c": first = np.r_[0, np.flatnonzero(np.diff(year)) + 1]; a = first[np.searchsorted(first, np.arange(T), side="right") - 1][:, None] + np.zeros(N, int); O[k] = span(a, 10)
        elif k == "l": O[k] = span(extreme(p["L"], low=True), 5)
        elif k == "h": O[k] = span(extreme(p["H"], low=False), 5)
        elif k == "b": O[k] = span(extreme(np.where(g, p["V"], np.nan), low=False), 3)
        elif k == "k":
            s = rmean(np.where(g, q, np.nan), LOOK, 120) * LOOK; w = np.where(g & (s > 0), np.minimum(q / np.where(s > 0, s, 1.), .5), 0.); m, v = np.full(N, np.nan), np.full(N, np.nan); M, V = np.full((T, N), np.nan), np.full((T, N), np.nan)
            for t in range(T):
                go = ~np.isfinite(m) & (w[t] > 0); m[go], v[go] = z[t][go], z[t][go] ** 2; m = m + w[t] * (z[t] - m); v = v + w[t] * (z[t] ** 2 - v); M[t], V[t] = m, v
            born = np.cumsum(g, 0) >= 250; O[k] = np.where(born, M * base, np.nan), np.where(born, np.sqrt(np.maximum(V - M * M, 0)) * base, np.nan)
    return {k: (m, np.where(np.fmax(s, .5 * A) > 1e-4 * m, np.fmax(s, .5 * A), np.nan)) for k, (m, s) in O.items()}, np.where(A > 1e-4 * P, A, np.nan), P          # a price that does not move has no band
