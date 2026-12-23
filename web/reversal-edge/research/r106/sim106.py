"""Round 106: one fast day-by-day account (numba) for every calm-weather book of this round. Same accounting as r104/trendsim.py, which it
must reproduce trade by trade (check106.py): signals at the close, trades at the next open, `side` cost per side, idle money earns nothing
(unless `rate` is given), a position is size x the account at the previous close, at most `slots` positions and `per_day` new buys a day.
Exits are decided at a close and sold at the next open:
  exit_mask[t, j]   any rule that does not depend on the buy (below an average, rank dropped, storm);
  k_atr             close below the highest close since the buy minus k_atr x ATR(at the signal);
  cap               sold after `cap` sessions;
  fail_n            a failed start: at the close of session fail_n the stock is below its buy price."""
import numpy as np, pandas as pd
from numba import njit


@njit(cache=True)
def _put(tr, n, i, j, d1, px, xo, p, side, w):
    if n < len(tr):
        tr[n, 0] = i; tr[n, 1] = j; tr[n, 2] = d1; tr[n, 3] = px; tr[n, 4] = xo; tr[n, 5] = p; tr[n, 6] = p * (1 - side) / (px * (1 + side)) - 1; tr[n, 7] = w
        return n + 1
    return n


@njit(cache=True)
def _run(Of, Cl, Cf, cand, rank, exit_mask, size, atr, slots, per_day, side, late, k_atr, cap, fail_n, s, e, rate, reg):
    T, N = Cl.shape; cash = 1.0; eq = np.full(T, np.nan); inv = np.full(T, np.nan); eq_prev = 1.0
    sh = np.zeros(N); px = np.zeros(N); d1 = np.full(N, -1); si = np.full(N, -1); pk = np.zeros(N); ww = np.zeros(N)
    bd = np.full(N, -1); bi = np.full(N, -1); sd = np.full(N, -1); npos = 0
    mt = 400000; tr = np.empty((mt, 8)); n = 0
    for t in range(s, e):
        for j in range(N):                                                     # sales at the open
            if d1[j] >= 0 and sd[j] == t:
                p = Of[t, j]; cash += sh[j] * p * (1 - side)
                n = _put(tr, n, si[j], j, d1[j], px[j], t, p, side, ww[j])
                d1[j] = -1; sd[j] = -1; npos -= 1
        while True:                                                            # buys at the open, best rank (at the signal) first
            b = -1; br = -np.inf
            for j in range(N):
                if bd[j] == t:
                    r = rank[bi[j], j]
                    if b < 0 or r > br: b = j; br = r
            if b < 0: break
            j = b; i = bi[j]; bd[j] = -1
            if d1[j] >= 0 or npos >= slots or not (np.isfinite(Cl[t, j]) and Of[t, j] > 0): continue
            amt = size[i, j] * eq_prev
            if cash < amt * 0.999: continue
            cash -= amt; sh[j] = amt / (Of[t, j] * (1 + side)); px[j] = Of[t, j]; d1[j] = t; si[j] = i; pk[j] = Of[t, j]; ww[j] = size[i, j]; sd[j] = -1; npos += 1
        cash *= 1 + rate[t]; h = 0.0
        for j in range(N):
            if d1[j] >= 0: h += sh[j] * Cf[t, j]
        eq[t] = cash + h; inv[t] = h / eq[t]; eq_prev = eq[t]; nsell = 0; nbuy = 0
        for j in range(N):                                                     # exits at the close
            if d1[j] >= 0:
                c = Cl[t, j]
                if np.isfinite(c) and c > pk[j]: pk[j] = c
                if sd[j] < 0:
                    x = exit_mask[t, j]
                    if not x and k_atr > 0 and np.isfinite(c) and c < pk[j] - k_atr * atr[si[j], j]: x = True
                    if not x and cap > 0 and t - d1[j] + 1 >= cap: x = True
                    if not x and fail_n > 0 and t - d1[j] + 1 == fail_n and np.isfinite(c) and c < px[j]: x = True
                    if x: sd[j] = t + 1 + late
                if sd[j] >= 0 and sd[j] <= t + 1 + late: nsell += 1
            if bd[j] >= 0: nbuy += 1
        if not reg[t]: continue
        k = min(per_day, slots - (npos - nsell) - nbuy)
        for _ in range(max(k, 0)):
            b = -1; br = -np.inf
            for j in range(N):
                if cand[t, j] and d1[j] < 0 and bd[j] < 0 and np.isfinite(size[t, j]):
                    r = rank[t, j]
                    if b < 0 or r > br: b = j; br = r
            if b < 0: break
            bd[b] = t + 1 + late; bi[b] = t
    for j in range(N):
        if d1[j] >= 0: n = _put(tr, n, si[j], j, d1[j], px[j], -1, Cf[e - 1, j], side, ww[j])        # still held: marked at the last close
    return eq, inv, tr[:n].copy()


def simulate(P, cand, rank, exit_mask=None, w=.05, slots=20, per_day=3, side=.002, late=0, k_atr=0., cap=0, fail_n=0, start=None, end=None, rate=None, regime=None, size=None):
    """P: dict with dates, Of, Cl, Cf, atr (dates x stocks arrays). -> (account Series, invested share Series, trades DataFrame)."""
    T, N = P["Cl"].shape; dv = P["dates"].values
    s = 0 if start is None else int(np.searchsorted(dv, np.datetime64(start))); e = T if end is None else int(np.searchsorted(dv, np.datetime64(end), side="right"))
    rk = np.where(np.isfinite(rank), rank, -1e18).astype(float); sz = np.full((T, N), float(w)) if size is None else np.asarray(size, float)
    sz = np.where(np.isfinite(P["atr"]), sz, np.nan); ex = np.zeros((T, N), bool) if exit_mask is None else np.asarray(exit_mask, bool)
    eq, inv, tr = _run(P["Of"], P["Cl"], P["Cf"], np.asarray(cand, bool), rk, ex, sz, P["atr"], int(slots), int(per_day), float(side), int(late), float(k_atr), int(cap), int(fail_n), s, e,
                       np.zeros(T) if rate is None else np.asarray(rate, float), np.ones(T, bool) if regime is None else np.asarray(regime, bool))
    d = pd.DataFrame(tr, columns=["i", "j", "d1", "entry", "xo", "exit", "net", "w"]).astype({"i": int, "j": int, "d1": int, "xo": int})
    return pd.Series(eq, index=P["dates"]), pd.Series(inv, index=P["dates"]), d


def perf(x, a, b):
    x = x.loc[a:b].dropna()
    if len(x) < 20: return dict(g=np.nan, dd=np.nan, ratio=np.nan, sh=np.nan, w12=np.nan)
    y = (x.index[-1] - x.index[0]).days / 365.25; g = (x.iloc[-1] / x.iloc[0]) ** (1 / y) - 1; dd = float(-(x / x.cummax() - 1).min())
    r = x.pct_change().dropna(); q = x.pct_change(250)
    return dict(g=g, dd=dd, ratio=g / dd if dd > 0 else np.nan, sh=r.mean() / r.std() * np.sqrt(250) if r.std() > 0 else np.nan, w12=float(q.min()) if q.notna().any() else np.nan)


def line(name, eq, inv, tr, dates, eras, extra=""):
    o = f"{name:46s}"
    for lab, a, b in eras:
        p = perf(eq, a, b); o += f" | {lab} {p['g']*100:+5.1f}% /{p['dd']*100:4.1f}% r{p['ratio']:4.2f}"
    if tr is not None and len(tr):
        a, b = eras[0][1], eras[-1][2]; m = (dates[tr.d1.values] >= pd.Timestamp(a)) & (dates[tr.d1.values] <= pd.Timestamp(b)); x = tr[m]; y = (pd.Timestamp(b) - pd.Timestamp(a)).days / 365.25
        o += f" | {len(x)/y:5.1f}/yr win {(x.net > 0).mean()*100:3.0f}% avg {x.net.mean()*100:+4.1f}% inv {inv.loc[a:b].mean()*100:3.0f}%"
    return o + extra
