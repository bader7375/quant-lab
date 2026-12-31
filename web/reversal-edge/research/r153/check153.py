"""Round 153, checks: (1) no rule sees the future: the signals of an evening are the same when everything after it is cut away; (2) each rule by hand, with plain loops, on made-up prices.   python3 check153.py"""
import os, sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("", "../r151", "../r152", "../r147", "../tadawul", "../../fable")]
import books153 as B, family151 as F
bad = 0
def ok(x, what):
    global bad; bad += not x; print("ok  " if x else "BAD ", what)
rng = np.random.default_rng(3); T, N = 1100, 40; drift = np.where(np.arange(T)[:, None] % 260 < 130, .003, -.002); r = rng.normal(0, .018, (T, N)) + drift * rng.random(N); C = 50 * np.exp(np.cumsum(r, 0)); O = np.vstack([C[:1], C[:-1]]) * np.exp(rng.normal(0, .008, (T, N))); w = np.abs(rng.normal(0, .009, (T, N))) * (.3 + 1.2 * rng.random((T, N))); H = np.fmax(O, C) * (1 + w); L = np.fmin(O, C) * (1 - np.abs(rng.normal(0, .009, (T, N)))); V = 1e7 * np.exp(rng.normal(0, .8, (T, N))); gone = rng.random((T, N)) < .01; C = np.where(gone, np.nan, C); O, H, L = (np.where(gone, np.nan, x) for x in (O, H, L)); V = np.where(gone, 0, V); D = pd.bdate_range("2004-01-01", periods=T); el = np.ones((T, N), bool); el[:60] = False
mk = lambda t: F.World(O[:t], H[:t], L[:t], C[:t], V[:t], el[:t], D[:t], which=["m"])
S = B.signals(mk(T)); print({k: int(v[0].sum()) for k, v in S.items()})
for t in (400, 640, 901): s = B.signals(mk(t)); ok(all((s[k][0][-1] == S[k][0][t - 1]).all() and (s[k][0] == S[k][0][:t]).all() for k in S), f"cut after session {t}: same signals")
F_ = pd.DataFrame(C).ffill().values; o, h, l = np.where(np.isfinite(O), O, C), H, L
def seen(k, t, j):
    g = np.isfinite(C[:, j]); f = lambda a, b, x, how: getattr(np, how)(x[a:b, j]) if (np.isfinite(x[a:b, j])).any() else np.nan
    if not g[t] or not el[t, j]: return False
    v = np.where(V[:, j] > 0, V[:, j], np.nan); us = lambda t: np.nanmedian(v[max(0, t - 60):t]) if np.isfinite(v[max(0, t - 60):t]).sum() >= 30 else np.nan; ma = lambda t, n: np.nanmean(C[max(0, t - n + 1):t + 1, j]) if np.isfinite(C[max(0, t - n + 1):t + 1, j]).sum() >= int(.8 * n) else np.nan
    if k == "oops": return g[t - 1] and o[t, j] < l[t - 1, j] and C[t, j] > l[t - 1, j]
    if k == "stopvol": q = l[t - 20:t, j]; return np.isfinite(q).sum() >= 15 and l[t, j] < np.nanmin(q) and v[t] / us(t) >= 2.5 and C[t, j] - l[t, j] >= .5 * (h[t, j] - l[t, j]) and h[t, j] > l[t, j]
    if k == "nr7":
        for a in (1, 2, 3):
            q = h[t - a - 6:t - a + 1, j] - l[t - a - 6:t - a + 1, j]
            if np.isfinite(q).all() and q[-1] <= q.min() and q[-1] > 0:                                  # the newest narrow day counts, and only the first close above it
                hi = h[t - a, j]; return bool(C[t, j] > hi and not any(g[u] and C[u, j] > hi for u in range(t - a + 1, t)))
        return False
    if k == "nosupply": return all(g[u] and C[u, j] < F_[u - 1, j] and v[u] / us(u) < 1 and v[u] < (v[u - 1] if np.isfinite(v[u - 1]) else -1) for u in (t, t - 1, t - 2)) and C[t, j] > ma(t, 60) and ma(t, 60) > ma(t - 10, 60)
    if k == "stage2": un = sum(1 for u in range(t - 60, t) if np.isfinite(ma(u, 150)) and g[u] and C[u, j] <= ma(u, 150)); return C[t, j] > ma(t, 150) and un >= 50 and ma(t, 150) >= .995 * ma(t - 20, 150) and v[t] / us(t) >= 2 and not (g[t - 1] and C[t - 1, j] > ma(t - 1, 150))
for k in ("oops", "stopvol", "nr7", "nosupply", "stage2"):
    A = S[k][0]; hit = np.argwhere(A[300:]) + [300, 0]; hit = hit[rng.permutation(len(hit))[:60]]; rest = np.c_[rng.integers(300, T, 400), rng.integers(0, N, 400)]; e = [(t, j) for t, j in np.vstack([hit, rest]) if bool(seen(k, t, j)) != bool(A[t, j])]; ok(len(e) == 0, f"{k}: {len(hit)} signals and 400 other evenings agree with the plain loop" + (f"  {e[:4]}" if e else ""))
print("ALL GOOD" if not bad else f"{bad} BAD")
