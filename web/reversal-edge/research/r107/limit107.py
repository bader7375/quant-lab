"""Round 107, step 20 (design years only): a patient buy. Instead of buying at the next open, an order waits all day at a price below the last close and is dropped at the close if not reached.
Fill rule on the safe side: the day's low must go 0.1% BELOW the order price; opened below it = bought at the open. Orders never exceed the free places."""
import pool107 as P, brake107 as B, saudi107 as SD, final107 as F7, resid107 as R7, lib107 as M, numpy as np, pandas as pd, sys, os, glob, pickle, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
from numba import njit
import wpanel, sim106 as S


def lows(mk):
    f = os.path.join(P.KEEP, mk + "_low.pkl")
    if os.path.exists(f): return pickle.load(open(f, "rb"))
    d = [d for d in glob.glob(f"{R7.W}/*/{mk}") + glob.glob(f"{R7.W}/{mk}") if os.path.isdir(d)][0]; X = wpanel.panel(d); L = X["L"].loc[:M.CUT].astype("float32"); pickle.dump(L, open(f, "wb")); return L


def low_array(W): return np.concatenate([lows(m).reindex(W.dates).values for m in W.mks], axis=1)


@njit(cache=True)
def _run(Of, Cl, Cf, Lo, cand, rank, exit_mask, size, lim, slots, per_day, cap, side, s, e):
    """multi106's account with orders at a price: lim[k, t, j] = order price set at close t (inf = at the open)."""
    K, T, N = cand.shape; cash = 1.0; eq = np.full(T, np.nan); inv = np.zeros(T); eq_prev = 1.0; npos = np.zeros(K, np.int64); sh = np.zeros((K, N)); px = np.zeros((K, N)); d1 = np.full((K, N), -1); si = np.full((K, N), -1); sd = np.full((K, N), -1); bd = np.full((K, N), -1); bi = np.full((K, N), -1); mt = 400000; tr = np.empty((mt, 7)); n = 0; asked = 0
    for t in range(s, e):
        for k in range(K):
            for j in range(N):
                if d1[k, j] >= 0 and sd[k, j] == t:
                    p = Of[t, j]; cash += sh[k, j] * p * (1 - side)
                    if n < mt: tr[n, 0] = si[k, j]; tr[n, 1] = j; tr[n, 2] = d1[k, j]; tr[n, 3] = px[k, j]; tr[n, 4] = t; tr[n, 5] = p; tr[n, 6] = p * (1 - side) / (px[k, j] * (1 + side)) - 1; n += 1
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
                asked += 1; q = lim[k, i, j]
                if Of[t, j] <= q: p = Of[t, j]
                elif np.isfinite(Lo[t, j]) and Lo[t, j] <= q * .999: p = q
                else: continue
                amt = size[k, i, j] * eq_prev
                if cash < amt * 0.999: continue
                cash -= amt; sh[k, j] = amt / (p * (1 + side)); px[k, j] = p; d1[k, j] = t; si[k, j] = i; sd[k, j] = -1; npos[k] += 1
        h = 0.0
        for k in range(K):
            for j in range(N):
                if d1[k, j] >= 0: h += sh[k, j] * Cf[t, j]
        eq[t] = cash + h; inv[t] = h / eq[t]; eq_prev = eq[t]
        for k in range(K):
            nsell = 0
            for j in range(N):
                if d1[k, j] >= 0:
                    if sd[k, j] < 0 and (exit_mask[k, t, j] or (cap[k] > 0 and t - d1[k, j] + 1 >= cap[k])): sd[k, j] = t + 1
                    if sd[k, j] >= 0: nsell += 1
            m = min(per_day[k], slots[k] - (npos[k] - nsell))
            for _ in range(max(m, 0)):
                b = -1; br = -np.inf
                for j in range(N):
                    if cand[k, t, j] and d1[k, j] < 0 and bd[k, j] < 0 and np.isfinite(size[k, t, j]):
                        r = rank[k, t, j]
                        if b < 0 or r > br: b = j; br = r
                if b < 0: break
                bd[k, b] = t + 1; bi[k, b] = t
    return eq, inv, tr[:n].copy(), asked


def go(W, engs, k, Lo, side=.002, per_day=None, start="2004-01-01"):
    """k: how far below the close the order waits, in units of the stock's normal day (None = buy at the open)."""
    T, N = W["C"].shape; z = lambda v, ty: np.stack([np.asarray(x, ty) for x in v]); lim = np.full((T, N), np.inf) if k is None else W["C"] * np.exp(-k * W["vol"].astype(float)); lim = np.where(np.isfinite(lim) | (k is None), lim, -1.); v = lambda q, d: np.array([int(g.get(q, d)) for g in engs]); s = int(np.searchsorted(W.dates.values, np.datetime64(start)))
    sz = z([g["size"] if g.get("size") is not None else np.full((T, N), float(g["w"])) for g in engs], float); pdv = v("per_day", 3) if per_day is None else np.array([per_day] * len(engs)); ex = z([g["exit"] if g.get("exit") is not None else np.zeros((T, N), bool) for g in engs], bool)
    eq, inv, tr, asked = _run(W.pan["Of"], W.pan["Cl"], W.pan["Cf"], Lo.astype(float), z([g["cand"] for g in engs], bool), z([g["rank"] for g in engs], float), ex, sz, z([lim] * len(engs), float), v("slots", 10), pdv, v("cap", 0), side, s, T)
    d = pd.DataFrame(tr, columns=["i", "j", "d1", "entry", "xo", "exit", "net"]).astype({"i": int, "j": int, "d1": int, "xo": int}); return (pd.Series(eq, W.dates), pd.Series(inv, W.dates), d), asked


KS = {"at the next open (base)": (None, None), "order 0.25 normal days below": (.25, None), "order 0.5 below": (.5, None), "order 0.5 below, up to 10 orders a day": (.5, 10), "order 0.75 below, 10 orders": (.75, 10), "order 1.0 below, 10 orders": (1., 10), "order 1.0 below, 20 orders": (1., 20), "order 1.5 below, 20 orders": (1.5, 20)}
VAR = {"rule": {}, "dip -1": dict(entry=-1.), "leaders .6, dip -1": dict(entry=-1., line=.6)}
def job(a):
    s, vn, kn, side = a; W, g, Lo = G[s]; k, pdv = KS[kn]; r, asked = go(W, F7.book(W, g, **VAR[vn]), k, Lo, side, pdv); return s, vn, kn, side, P.row(kn, r, wide=42) + f" | filled {100*len(r[2])/max(asked,1):.0f}%"
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: list(ex.map(lows, P.OLD))
    ms, _ = SD.fundworld(); G = {}
    for s, mk in (("ALL 21", P.OLD), ("8 DEVELOPED", B.DEV)): W = P.World(mk); G[s] = (W, F7.gate(W, ms), low_array(W))
    go(*(G["8 DEVELOPED"][0], F7.book(G["8 DEVELOPED"][0], G["8 DEVELOPED"][1]), None, G["8 DEVELOPED"][2]))
    J = [(s, v, k, c) for s in G for v in VAR for k in KS for c in (.002, .004)]
    with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex: R = {(s, v, k, c): x for s, v, k, c, x in ex.map(job, J)}
    for s in G:
        for v in VAR: print(f"== {s}, {v}\n" + " " * 42 + " ".join(f"{e[0]:>10s}" for e in P.ER)); print("\n".join(R[(s, v, k, .002)] + "  || 0.8%:" + R[(s, v, k, .004)][42 + 44:42 + 55] for k in KS))
