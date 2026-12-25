"""Round 134: the fact maker checked on made-up prices: every fact worked out again by hand (plain loops), the results too, and nothing changes when the data are cut.   python3 test134.py"""
import numpy as np, pandas as pd, facts134 as F, math
rng = np.random.default_rng(7); T, N = 420, 12; dates = pd.bdate_range("2015-01-01", periods=T); mk = rng.normal(0, .01, T)
r = mk[:, None] * rng.uniform(.5, 1.5, N) + rng.normal(0, .02, (T, N)); c = 50 * np.exp(np.cumsum(r, 0)); o = c * np.exp(rng.normal(0, .006, (T, N))); h = np.maximum(o, c) * np.exp(np.abs(rng.normal(0, .004, (T, N)))); l = np.minimum(o, c) * np.exp(-np.abs(rng.normal(0, .004, (T, N))))
for a in (o, h, l, c): a[200, 3] = np.nan                                                                     # one share does not trade on one day
g = np.ones((T, N), bool); g[:, 10:] = False; M = dict(o=o, h=h, l=l, c=c); O, z3 = F.matrices(o, h, l, c, g); R = F.rows(dates, M, O, z3, np.ones((T, N), bool), 300); K = F.NAMES.index; bad = 0


def near(a, b, tol=1e-4): return (a != a and b != b) or abs(a - b) <= tol * max(1, abs(b))


cc = pd.DataFrame(c).ffill().values; lc = np.log(cc); d = np.vstack([np.full((1, N), np.nan), np.clip(lc[1:] - lc[:-1], -.25, .25)]); m = np.array([np.nan] + [d[t, :10].mean() for t in range(1, T)]); m[0] = 0
sd = lambda t, j: np.std(d[t - 59:t + 1, j], ddof=1); zz = lambda t, j, k: d[t - k + 1:t + 1, j].sum() / (sd(t - k, j) * math.sqrt(k)); sm = lambda t: np.std(m[t - 59:t + 1], ddof=1)
for t in (305, 350, 400):
    q = {k: [] for k in F.NAMES}
    for j in range(N):
        b = np.cov(d[t - 249:t + 1, j], m[t - 249:t + 1], ddof=0); b = b[0, 1] / b[1, 1]; s = sd(t - 3, j) * math.sqrt(3); lo = np.nanmin(l[t - 2:t + 1, j]); hi = np.nanmax(h[t - 2:t + 1, j]); G = sum(math.log(o[i, j]) - lc[i - 1, j] for i in range(t - 2, t + 1))
        v = dict(up120=lc[t, j] - lc[t - 120, j], up250=lc[t - 21, j] - lc[t - 250, j], high=lc[t, j] - lc[t - 249:t + 1, j].max(), z3=zz(t, j, 3), own3=(d[t - 2:t + 1, j].sum() - b * m[t - 2:t + 1].sum()) / s, S=(zz(t, j, 10) + zz(t, j, 20) + zz(t, j, 60)) / 3, jump=d[t - 2:t + 1, j].min() / sd(t - 3, j), gap3=G / s,
                 low=(cc[t, j] - lo) / (hi - lo), wild=sd(t, j), weather=m[t - 59:t + 1].sum() / (sm(t - 60) * math.sqrt(60)), mdip=m[t - 2:t + 1].sum() / (sm(t - 3) * math.sqrt(3)), crowd=np.mean([zz(t, x, 3) <= -1.5 for x in range(10)])); [q[k].append(v[k]) for k in q]
    for k in F.PLACES: x = np.array(q[k]); q[k] = [((x < y).sum() + .5) / N for y in x]
    for j in range(N):
        i = np.flatnonzero((R["ti"] == t) & (R["si"] == j))[0]
        for k in F.NAMES:
            if not near(R["X"][i, K(k)], q[k][j]): bad += 1; print("different", t, j, k, R["X"][i, K(k)], q[k][j])
        oo = np.where(np.isfinite(o), o, cc)
        for n, x in enumerate(F.HZ):
            y = oo[t + 1 + x, j] / oo[t + 1, j] - 1 if t + 1 + x < T else np.nan
            if not near(R["Y"][i, n], y): bad += 1; print("result", t, j, x)
        e = t + 1; s = e
        while s < T and not (zz(s, j, 3) > 1 or s - e + 1 >= 20): s += 1
        y = oo[s + 1, j] / oo[e, j] - 1 if s + 1 < T else np.nan
        if not near(R["Y"][i, 3], y): bad += 1; print("bounce", t, j, R["Y"][i, 3], y)
print("made-up prices: every fact and result by hand,", "all equal" if not bad else f"{bad} different")
cut = 360; O2, z2 = F.matrices(o[:cut], h[:cut], l[:cut], c[:cut], g[:cut]); R2 = F.rows(dates[:cut], {k: v[:cut] for k, v in M.items()}, O2, z2, np.ones((cut, N), bool), 300); n = (R["ti"] < cut).sum(); print("cut after 360 sessions: facts the same:", bool(np.allclose(R["X"][:n], R2["X"], equal_nan=True, atol=1e-6)), n, "rows")
assert not bad
