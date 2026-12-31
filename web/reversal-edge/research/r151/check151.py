"""Round 151 checks. 1. cutting the data at six dates changes no line, no signal and no mark before the cut. 2. a second, slow calculation (plain loops) of the lines, the mark and one rule's trades.
Usage: RE_WORK=... python3 check151.py     (practice years only: the library panel to 2019-12-31)"""
import os, sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("", "../r147", "../tadawul")]
import library as LB, family151 as F, feet151 as FT, lines151 as L; from back147 import lim


def world(D, n=None, cols=None):
    q = [D[k].values[:n].astype(float) for k in ("O", "H", "L", "C", "VAL")]; ix = D["C"].index[:n]; el = D["elig"].values[:n].astype(bool)
    if cols is not None: q = [x[:, cols] for x in q]; el = el[:, cols]
    return F.World(*q, el, ix, np.array([lim(d) for d in ix]))


def same(a, b): return bool(np.allclose(np.nan_to_num(a, nan=-9e9), np.nan_to_num(b, nan=-9e9), rtol=1e-6, atol=1e-6))


if __name__ == "__main__":
    D = LB.panel(start="2001-01-01", end="2019-12-31"); cols = np.flatnonzero(D["elig"].values.sum(0) > 800)[::3]; W = world(D, cols=cols); X = FT.feet(W); ix = W.dates; bad = 0; lev = W.levels("2009-01-01", "2013-12-31"); V = F.names()[::37]
    for day in ("2007-03-14", "2009-06-30", "2012-01-04", "2014-10-15", "2016-08-31", "2018-12-27"):
        n = int(np.searchsorted(ix, pd.Timestamp(day), side="right")); Z = world(D, n, cols); Y = FT.feet(Z)
        for k in L.LINES: bad += (not same(W.R[k][0][:n], Z.R[k][0])) + (not same(W.R[k][1][:n], Z.R[k][1]))
        bad += (not same(W.A[:n], Z.A)) + (not same(W.mup[:n], Z.mup)) + (not same(W.idx[:n], Z.idx)); bad += sum(not same(X[k][:n], Y[k]) for k in X)
        for t in (n - 1, n - 40): bad += not same(FT.evening(X, FT.usual(W), W.el, t)[2], FT.evening(Y, FT.usual(Z), Z.el, t)[2])
        for v in V:                                                                # trades that were already sold before the cut must be the same trades
            a = W.rule(v, lev, "2005-01-01", "2018-12-31", tail=80); b = Z.rule(v, lev, "2005-01-01", str(ix[n - 1].date()), tail=0); a, b = a[a.k < n - 1], b[b.k < n - 1]; bad += not (len(a) == len(b) and same(a.sort_values(["j", "i"]).values.astype(float), b.sort_values(["j", "i"]).values.astype(float)))
        print(day, "differences so far:", bad, flush=True)
    # slow second calculation
    P = L.price(W.H, W.L, W.C); q = np.where((W.V > 0) & np.isfinite(P), W.V / np.where(np.isfinite(P), P, 1), 0.); worst = 0.
    for j in range(0, W.C.shape[1], 9):
        for t in range(700, len(ix), 431):
            if not np.isfinite(W.C[t, j]): continue
            def vw(a): p, w = P[a:t + 1, j], q[a:t + 1, j]; g = w > 0; return (p[g] * w[g]).sum() / w[g].sum() if g.any() else np.nan
            w = slice(t - 249, t + 1); lo = W.L[w, j]; hi = W.H[w, j]; mo = np.where(q[w, j] > 0, W.V[w, j], np.nan); last = lambda x, f: t - 249 + int(np.flatnonzero(x == f(x))[-1])
            A = dict(m=t - 19, q=t - 59, y=t - 249, c=int(np.flatnonzero(ix.year == ix[t].year)[0]), l=last(lo, np.nanmin), h=last(hi, np.nanmax), b=last(mo, np.nanmax))
            for k, a in A.items():
                z = W.R[k][0][t, j]
                if np.isfinite(z): worst = max(worst, abs(vw(a) / z - 1))
            p20 = np.array([P[s, j] for s in range(t - 19, t + 1) if np.isfinite(P[s, j])])
            if np.isfinite(X["late"][t, j]): worst = max(worst, abs(vw(t - 19) / p20.mean() - 1 - X["late"][t, j]))
            br = 0.; money = [W.V[s, j] for s in range(t - 59, t + 1) if W.V[s, j] > 0]
            for s in range(t - 59, t + 1):
                l20 = [W.L[u, j] if np.isfinite(W.L[u, j]) else W.C[u, j] for u in range(s - 20, s)]; l20 = [x for x in l20 if np.isfinite(x)]; mv = [W.V[u, j] for u in range(s - 59, s + 1) if W.V[u, j] > 0]
                if len(l20) >= 12 and len(mv) >= 36 and np.isfinite(W.C[s, j]) and np.isfinite(W.L[s, j]) and min(W.L[s, j], W.C[s, j]) < min(l20) < W.C[s, j] and W.V[s, j] > 0: br += W.V[s, j] / np.mean(mv)
            if np.isfinite(X["breaks"][t, j]): worst = max(worst, abs(br - X["breaks"][t, j]))
    print("largest difference between the fast and the slow calculation:", f"{worst:.2e}"); v = ("r", "m", "s", 5, "any"); T = W.rule(v, lev, "2014-01-01", "2014-12-31", tail=80); lv = lev["m", "s"][0][1]; got = []
    for j in range(W.C.shape[1]):                                                  # one rule by hand: first close under the low level, next open, out after a close at the line or 20 sessions
        t = int(np.searchsorted(ix, pd.Timestamp("2014-01-01")))
        while t < len(ix) - 1 and ix[t] <= pd.Timestamp("2014-12-31"):
            d = W.D["m", "s"]; hit = d[t, j] <= lv and not d[t - 1, j] <= lv and W.el[t, j] and np.isfinite(W.C[t, j]) and np.isfinite(W.O[t + 1, j]) and W.V[t + 1, j] > 0 and W.O[t + 1, j] < W.F[t, j] * (1 + .94 * W.up[t + 1])
            if not hit: t += 1; continue
            k = t + 1
            while not W.C[k, j] >= W.R["m"][0][k, j] and k - t < 20: k += 1
            s = k + 1
            while not np.isfinite(W.O[s, j]) or W.O[s, j] <= W.F[s - 1, j] * (1 - .94 * W.up[s]): s += 1
            if np.nanmax(W.step[t + 1:s + 1, j]) <= .25: got.append((t + 1, j, s, W.O[s, j] / W.O[t + 1, j] - 1))
            t = k + 1
    a = T.sort_values(["j", "i"])[["i", "j", "k", "raw"]].values.astype(float); b = np.array(sorted(got, key=lambda x: (x[1], x[0]))); ok = a.shape == b.shape and np.allclose(a, b); print("one rule by hand:", len(b), "trades,", "the same" if ok else "NOT the same"); print("ALL GOOD" if bad == 0 and worst < 1e-6 and ok else "PROBLEM")
