"""Round 132, information only (registered as CL): a straight line that must respect the directions, taught every January on 2011 to that day, judged from 2014 on.   python3 line132.py"""
import numpy as np, pandas as pd, score132 as S, facts132 as C, learn131 as LN, judge131 as J, panel131 as P, warnings; warnings.filterwarnings("ignore")
from scipy.optimize import lsq_linear
d = LN.rows(); T = np.load(f"{C.ROOT}/company.npz")["F"]; dt = d["dates"].values[d["ti"]]; g = np.flatnonzero((d["rk"] <= 1000) & (dt >= np.datetime64("2011-01-01"))); ti, yr = d["ti"][g], d["yr"][g]; X = np.column_stack([np.nan_to_num(S.pl(T[g][:, k], ti)) for k in range(len(S.NAMES))]).astype("float64"); a = d["aim"][1000, "s"][g]; sg = np.array([C.FACTS[k][1] for k in S.NAMES]); z = np.full(len(dt), np.nan, "float32"); W = {}
for y in range(2014, 2020):
    t0 = ti[np.searchsorted(yr, y)]; i = np.flatnonzero((ti + 41 < t0) & np.isfinite(a)); A = X[i].T @ X[i] / len(i); b = X[i].T @ a[i] / len(i); A += .1 * np.trace(A) / len(A) * np.eye(len(A)); R = np.linalg.cholesky(A).T; q = lsq_linear(R, np.linalg.solve(R.T, b), (np.where(sg > 0, 0, -np.inf), np.where(sg < 0, 0, np.inf))).x; te = np.flatnonzero(yr == y); z[g[te]] = X[te] @ q; W[y] = dict(zip(S.NAMES, q.round(3)))
y40 = J.simple(d["Y"])
for ln, lo, hi in J.LISTS:
    i = np.flatnonzero((d["rk"] > lo) & (d["rk"] <= hi) & (d["yr"] >= 2014)); c = J.cells(d, z, i, y40); t = d["dates"][c.index.values]; print(f"{ln:9s}" + "   ".join(f"{n}: {x.fav.mean():+.2f} (t {J.nw(x.fav.values):+.1f}), link {x.link.mean():+.1f} ({J.nw(x.link.values):+.1f})" for n, x in (("2014-15", c[t < "2016"]), ("2016-19", c[t >= "2016"]), ("2014-19", c))))
print("weights, first and last lesson:", {k: (float(W[2014][k]), float(W[2019][k])) for k in S.NAMES if abs(W[2014][k]) + abs(W[2019][k]) > .01})
