"""Round 152: every Saudi share's habits, measured once a year from its own prices, volume and (to 2019) number of trades.
A habit is only a habit if it lasts: the order of the shares in one year must look like their order in the next year.
Everything is relative to the average easily traded share where that makes sense. A year counts for a share with at least 150 sessions of price and 100 as easily traded."""
import os, sys, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r151", "../r147", "../tadawul", "../strat26")]
import lines151 as L
NAME = {  # name -> plain words
    "beta": "moves with the market (a 1% market day moves it by this much)", "alone": "part of its moves that has nothing to do with the market", "calm": "usual daily move", "jumps": "part of the year's movement made on its 5 wildest days", "limit": "days it closed at the daily limit, per year",
    "lumps": "part of the year's money that came on its 10 busiest days", "night": "part of its movement that happens between close and open", "shake": "false breaks downward: broke its 20-session low and was back above within 3 sessions", "trap": "false breaks upward: broke its 20-session high and was back below within 3 sessions",
    "fill": "opening gaps of 1% or more closed the same day", "push": "how far the last price stands above the day's average price", "keep": "part of a big jump (5% over the market on heavy money) still there 10 sessions later", "snap": "how much of a 3% fall against the market is won back in 5 sessions", "turn1": "tomorrow answers today (minus = turns back, plus = goes on)",
    "defend": "falls less on bad market days than it rises on good ones", "spread": "estimated gap between buyer and seller", "ticket": "average trade in riyals", "illiq": "price moved per million riyals", "wick": "lower shadows longer than upper ones"}


def roll(X, n, how, least=None): return getattr(pd.DataFrame(X).rolling(n, min_periods=least or n), how)().values
def back(X, n=1): return np.vstack([np.full((n, X.shape[1]), np.nan), X[:-n]])
def ahead(X, n=1): return np.vstack([X[n:], np.full((n, X.shape[1]), np.nan)])


def daily(O, H, Lo, C, V, el, up, trades=None):
    """everything the habits need, by day and share"""
    F = L.ffill(C); g = np.isfinite(C); O = np.where(np.isfinite(O), O, C); H = np.fmax(np.where(np.isfinite(H), H, C), np.fmax(O, C)); Lo = np.fmin(np.where(np.isfinite(Lo), Lo, C), np.fmin(O, C)); D = {}
    with np.errstate(all="ignore"):
        r = np.log(F / back(F)); r = np.where(g & (np.abs(r) <= .25), r, np.nan); el0 = np.vstack([np.zeros((1, C.shape[1]), bool), el[:-1]]); m = np.nanmean(np.where(el0, r, np.nan), 1); D["r"], D["m"] = r, m; x = r - m[:, None]
        n = np.log(O / back(F)); n = np.where(g & (np.abs(n) <= .25), n, np.nan); d = np.log(C / O); D["n"], D["d"] = n, d; D["P"] = (H + Lo + C) / 3; rng = np.where(H > Lo, H - Lo, np.nan)
        lo20, hi20 = back(roll(Lo, 20, "min", 15)), back(roll(H, 20, "max", 15)); brk = g & (Lo < lo20) & (back(Lo) >= back(lo20)); top = g & (H > hi20) & (back(H) <= back(hi20)); c3 = np.fmax(np.fmax(ahead(C, 1), ahead(C, 2)), np.fmax(ahead(C, 3), C)); c3l = np.fmin(np.fmin(ahead(C, 1), ahead(C, 2)), np.fmin(ahead(C, 3), C))
        D["shake"] = np.where(brk, (c3 > lo20).astype(float), np.nan); D["trap"] = np.where(top, (c3l < hi20).astype(float), np.nan); gap = np.where(np.abs(n) >= .01, np.where(n > 0, (Lo <= back(F)).astype(float), (H >= back(F)).astype(float)), np.nan); D["fill"] = np.where(g, gap, np.nan)
        A = L.atr(H, Lo, C); D["push"] = (C - D["P"]) / A; D["wick"] = ((np.fmin(O, C) - Lo) - (H - np.fmax(O, C))) / A; v60 = back(roll(np.where(V > 0, V, np.nan), 60, "median", 30)); busy = V / v60; s = np.nancumsum(np.where(np.isfinite(x), x, 0), 0); f10 = ahead(s, 10) - s; f5 = ahead(s, 5) - s
        D["keep"] = np.where((x >= .05) & (busy >= 2), np.clip(1 + f10 / x, -2, 4), np.nan); D["snap"] = np.where(x <= -.03, np.clip(-f5 / x, -3, 3), np.nan); x1 = np.clip(x, -.06, .06); D["turn"] = x1; D["limit"] = np.where(g, (np.abs(np.exp(r) - 1) >= up[:, None] * .97).astype(float), np.nan)
        b = np.log(H / Lo) ** 2 + np.log(ahead(H) / ahead(Lo)) ** 2; gm = np.log(np.fmax(H, ahead(H)) / np.fmin(Lo, ahead(Lo))) ** 2; k = 3 - 2 * np.sqrt(2); a = (np.sqrt(2 * b) - np.sqrt(b)) / k - np.sqrt(gm / k); D["spread"] = np.where(g, np.maximum(2 * (np.exp(a) - 1) / (1 + np.exp(a)), 0), np.nan)
        D["ill"] = np.where(V > 0, np.abs(r) / V * 1e6, np.nan); D["V"] = np.where(g, np.nan_to_num(V), np.nan); D["x"] = x; D["ticket"] = np.where(trades > 0, V / np.where(trades > 0, trades, 1), np.nan) if trades is not None else np.full(C.shape, np.nan); D["el"], D["g"] = el, g
    return D


def year(D, w, least=(150, 100)):
    """the habits of every share over the sessions w (a mask of days)"""
    N = D["r"].shape[1]; S = {k: np.full(N, np.nan) for k in NAME}; g, el = D["g"][w], D["el"][w]; ok = (g.sum(0) >= least[0]) & (el.sum(0) >= least[1]); m = D["m"][w]; J = np.flatnonzero(ok); q = lambda k: D[k][w]
    r, n, d, V, x, tu = q("r"), q("n"), q("d"), q("V"), q("x"), q("turn")
    for j in J:
        a = np.isfinite(r[:, j]) & np.isfinite(m); rj, mj = r[a, j], m[a]; vm = mj.var()
        if a.sum() < 100 or vm <= 0: continue
        be = ((rj - rj.mean()) * (mj - mj.mean())).mean() / vm; e = rj - rj.mean() - be * (mj - mj.mean()); S["beta"][j] = be; S["alone"][j] = e.var() / rj.var(); S["calm"][j] = np.median(np.abs(rj)); z = np.sort(np.abs(rj))[::-1]; S["jumps"][j] = z[:5].sum() / z.sum(); v = np.sort(V[g[:, j], j])[::-1]; S["lumps"][j] = v[:10].sum() / v.sum()
        S["night"][j] = np.nansum(np.abs(n[:, j])) / (np.nansum(np.abs(n[:, j])) + np.nansum(np.abs(d[:, j]))); u1, u0 = tu[1:, j], tu[:-1, j]; b = np.isfinite(u1) & np.isfinite(u0); S["turn1"][j] = np.corrcoef(u0[b], u1[b])[0, 1]; hi, lo = mj > .003, mj < -.003; S["defend"][j] = (rj[hi].mean() / mj[hi].mean() - rj[lo].mean() / mj[lo].mean()) if hi.sum() > 10 and lo.sum() > 10 else np.nan
    with np.errstate(all="ignore"):
        import warnings; warnings.filterwarnings("ignore")
        for k, src, least_ in (("shake", "shake", 4), ("trap", "trap", 4), ("fill", "fill", 8), ("keep", "keep", 3), ("snap", "snap", 6)): z = q(src); c = np.isfinite(z).sum(0); S[k] = np.where(ok & (c >= least_), np.nanmean(z, 0), np.nan)
        for k, src in (("push", "push"), ("wick", "wick"), ("spread", "spread"), ("illiq", "ill")): S[k] = np.where(ok, np.nanmean(q(src), 0), np.nan)
        S["limit"] = np.where(ok, np.nansum(q("limit"), 0), np.nan); S["ticket"] = np.where(ok, np.nanmedian(q("ticket"), 0), np.nan)
    return pd.DataFrame(S)


def last(H1, H2, tries=400, seed=1):
    """rank correlation of a habit between two periods (same shares), against shuffled names"""
    o = {}; rng = np.random.default_rng(seed)
    for k in NAME:
        a, b = H1[k].values, H2[k].values; g = np.isfinite(a) & np.isfinite(b)
        if g.sum() < 25: o[k] = (np.nan, np.nan, int(g.sum())); continue
        u, v = pd.Series(a[g]).rank().values, pd.Series(b[g]).rank().values; c = np.corrcoef(u, v)[0, 1]; s = np.array([np.corrcoef(rng.permutation(u), v)[0, 1] for _ in range(tries)]); o[k] = (c, c / s.std(), int(g.sum()))
    return o
