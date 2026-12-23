"""Round 106: ONE account, several engines sharing its cash (numba). Each engine k has its own signals, order, exits, sizes, slots, buys a day,
fixed holding time and days on which it may buy. Engines are served in order (engine 0 first). Same accounting as sim106.py, which it must
reproduce when there is one engine (check: python multi106.py). A stock may be held by two engines at once: they are separate positions."""
import numpy as np, pandas as pd
from numba import njit


@njit(cache=True)
def _run(Of, Cl, Cf, cand, rank, exit_mask, size, slots, per_day, cap, reg, side, late, s, e, rate):
    K, T, N = cand.shape; cash = 1.0; eq = np.full(T, np.nan); inv = np.zeros((K, T)); eq_prev = 1.0; npos = np.zeros(K, np.int64)
    sh = np.zeros((K, N)); px = np.zeros((K, N)); d1 = np.full((K, N), -1); si = np.full((K, N), -1); ww = np.zeros((K, N)); sd = np.full((K, N), -1); bd = np.full((K, N), -1); bi = np.full((K, N), -1)
    mt = 600000; tr = np.empty((mt, 9)); n = 0; miss = 0
    for t in range(s, e):
        for k in range(K):
            for j in range(N):
                if d1[k, j] >= 0 and sd[k, j] == t:
                    p = Of[t, j]; cash += sh[k, j] * p * (1 - side)
                    if n < mt:
                        tr[n, 0] = si[k, j]; tr[n, 1] = j; tr[n, 2] = d1[k, j]; tr[n, 3] = px[k, j]; tr[n, 4] = t; tr[n, 5] = p; tr[n, 6] = p * (1 - side) / (px[k, j] * (1 + side)) - 1; tr[n, 7] = ww[k, j]; tr[n, 8] = k; n += 1
                    d1[k, j] = -1; sd[k, j] = -1; npos[k] -= 1
        for k in range(K):
            while True:
                b = -1; br = -np.inf
                for j in range(N):
                    if bd[k, j] == t:
                        r = rank[k, bi[k, j], j]
                        if b < 0 or r > br: b = j; br = r
                if b < 0: break
                j = b; i = bi[k, j]; bd[k, j] = -1
                if d1[k, j] >= 0 or npos[k] >= slots[k] or not (np.isfinite(Cl[t, j]) and Of[t, j] > 0): continue
                amt = size[k, i, j] * eq_prev
                if cash < amt * 0.999: miss += 1; continue
                cash -= amt; sh[k, j] = amt / (Of[t, j] * (1 + side)); px[k, j] = Of[t, j]; d1[k, j] = t; si[k, j] = i; ww[k, j] = size[k, i, j]; sd[k, j] = -1; npos[k] += 1
        cash *= 1 + rate[t]; h = 0.0
        for k in range(K):
            hk = 0.0
            for j in range(N):
                if d1[k, j] >= 0: hk += sh[k, j] * Cf[t, j]
            inv[k, t] = hk; h += hk
        eq[t] = cash + h
        for k in range(K): inv[k, t] /= eq[t]
        eq_prev = eq[t]
        for k in range(K):
            nsell = 0; nbuy = 0
            for j in range(N):
                if d1[k, j] >= 0:
                    if sd[k, j] < 0 and (exit_mask[k, t, j] or (cap[k] > 0 and t - d1[k, j] + 1 >= cap[k])): sd[k, j] = t + 1 + late
                    if sd[k, j] >= 0 and sd[k, j] <= t + 1 + late: nsell += 1
                if bd[k, j] >= 0: nbuy += 1
            if not reg[k, t]: continue
            m = min(per_day[k], slots[k] - (npos[k] - nsell) - nbuy)
            for _ in range(max(m, 0)):
                b = -1; br = -np.inf
                for j in range(N):
                    if cand[k, t, j] and d1[k, j] < 0 and bd[k, j] < 0 and np.isfinite(size[k, t, j]):
                        r = rank[k, t, j]
                        if b < 0 or r > br: b = j; br = r
                if b < 0: break
                bd[k, b] = t + 1 + late; bi[k, b] = t
    for k in range(K):
        for j in range(N):
            if d1[k, j] >= 0 and n < mt:
                p = Cf[e - 1, j]; tr[n, 0] = si[k, j]; tr[n, 1] = j; tr[n, 2] = d1[k, j]; tr[n, 3] = px[k, j]; tr[n, 4] = -1; tr[n, 5] = p; tr[n, 6] = p * (1 - side) / (px[k, j] * (1 + side)) - 1; tr[n, 7] = ww[k, j]; tr[n, 8] = k; n += 1
    return eq, inv, tr[:n].copy(), miss


def account(P, engines, side=.002, late=0, start=None, end=None, rate=None):
    """engines: list of dicts(cand, rank, exit, w or size, slots, per_day, cap, regime). -> (account, invested share by engine, trades, buys missed for lack of cash)."""
    T, N = P["Cl"].shape; K = len(engines); dv = P["dates"].values
    s = 0 if start is None else int(np.searchsorted(dv, np.datetime64(start))); e = T if end is None else int(np.searchsorted(dv, np.datetime64(end), side="right"))
    z = lambda v, ty: np.stack([np.asarray(x, ty) for x in v]); atrok = np.isfinite(P["atr"]) if "atr" in P else np.ones((T, N), bool)
    cand = z([g["cand"] for g in engines], bool); rank = z([np.where(np.isfinite(g["rank"]), g["rank"], -1e18) for g in engines], float)
    ex = z([g["exit"] if g.get("exit") is not None else np.zeros((T, N), bool) for g in engines], bool)
    size = z([np.where(atrok, g["size"] if g.get("size") is not None else np.full((T, N), float(g["w"])), np.nan) for g in engines], float)
    reg = z([g["regime"] if g.get("regime") is not None else np.ones(T, bool) for g in engines], bool); v = lambda k, d: np.array([int(g.get(k, d)) for g in engines])
    eq, inv, tr, miss = _run(P["Of"], P["Cl"], P["Cf"], cand, rank, ex, size, v("slots", 10), v("per_day", 3), v("cap", 0), reg, float(side), int(late), s, e, np.zeros(T) if rate is None else np.asarray(rate, float))
    d = pd.DataFrame(tr, columns=["i", "j", "d1", "entry", "xo", "exit", "net", "w", "k"]).astype({"i": int, "j": int, "d1": int, "xo": int, "k": int})
    return pd.Series(eq, index=P["dates"]), pd.DataFrame(inv.T, index=P["dates"]), d, miss


if __name__ == "__main__":
    import explore106c as C, sim106 as S
    P = C.P; q = C.Q["pred"]; storm = C.storm; c = C.el & (q >= .9) & C.last[:, None]; x = ((q < .5) & C.fin & C.last[:, None]) | storm[:, None]
    a, ia, ta = S.simulate(P, start="2004-01-01", cand=c, rank=q, exit_mask=x, regime=~storm, slots=15, w=1 / 15, per_day=15)
    b, ib, tb, m = account(P, [dict(cand=c, rank=q, exit=x, regime=~storm, slots=15, w=1 / 15, per_day=15)], start="2004-01-01")
    print("one engine, leaders weekly:", len(ta), len(tb), "trades; largest account difference", float((a - b).abs().max()))
    z = P["z"]; f = (z <= -2.22); f = f & ~np.vstack([np.zeros((1, f.shape[1]), bool), f[:-1]]); c = C.el & f & storm[:, None] & (q >= .5); v = np.where(np.isfinite(P["vol"]), P["vol"], -1)
    a, ia, ta = S.simulate(P, start="2004-01-01", cand=c, rank=v, cap=40, slots=10, w=.025, per_day=2); b, ib, tb, m = account(P, [dict(cand=c, rank=v, cap=40, slots=10, w=.025, per_day=2)], start="2004-01-01")
    print("one engine, storm swing (A's shape):", len(ta), len(tb), "trades; largest account difference", float((a - b).abs().max()))
