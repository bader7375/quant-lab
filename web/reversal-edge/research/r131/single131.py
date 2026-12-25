"""Round 131: how each of the 48 facts did on its own, evening by evening (rank link with the next 40 sessions, and highest fifth minus average), 1,000 most traded US shares, up to 2019. Saves the evening table for the versions that adapt.
python3 single131.py"""
import os, json, numpy as np, pandas as pd, panel131 as P, facts131 as F, learn131 as LN, judge131 as J


def table(d, X, ti, y, names):
    """evenings x facts: rank link of the places X with the result y; and the mean result of the highest fifth minus the evening's mean."""
    g = np.isfinite(y); X, ti, y = X[g], ti[g], y[g]; r = pd.Series(y).groupby(ti).rank(pct=True).values - .5; u, k = np.unique(ti, return_inverse=True); n = np.bincount(k); m = np.bincount(k, y) / n; L = np.zeros((len(u), X.shape[1])); H = np.zeros_like(L); r = r - (np.bincount(k, r) / n)[k]; vr = np.bincount(k, r * r)
    for i in range(X.shape[1]):
        x = X[:, i].astype("float64"); x = x - (np.bincount(k, x) / n)[k]; L[:, i] = np.bincount(k, x * r) / np.sqrt(np.maximum(np.bincount(k, x * x) * vr, 1e-18)); t = X[:, i] > .3; c = np.bincount(k, t, len(u)); H[:, i] = np.where(c >= 5, np.bincount(k, y * t, len(u)) / np.maximum(c, 1) - m, np.nan)
    return u, 100 * L, 100 * H


if __name__ == "__main__":
    d = LN.rows(); names = list(F.FACTS); i = np.flatnonzero((d["rk"] <= 1000) & (d["yr"] >= 1975)); y = J.simple(d["Y"][i]); u, L, H = table(d, d["X1000"][i], d["ti"][i], y, names); np.savez(f"{P.DIR}/single.npz", ti=u, L=L, H=H); t = d["dates"][u]; O = {}
    E = [("1975-93", "1975-01-01", "1993-12-31")] + J.ERAS; print(f"{'fact':10s}{'research':>9s}" + "".join(f"{e[0]:>24s}" for e in E) + "      1994-2019 | link x 100, and highest fifth minus average in points over 40 sessions (t)")
    for k, nm in enumerate(names):
        s = f"{nm:10s}{ {1: 'more', -1: 'less', 0: '-'}[F.FACTS[nm][1]]:>9s}"
        for n, a, b in E + [("all", "1994-01-01", "2019-12-31")]: g = (t >= a) & (t <= b); O[f"{nm}|{n}"] = [round(float(v), 3) for v in (L[g, k].mean(), J.nw(L[g, k]), np.nanmean(H[g, k]), J.nw(H[g, k]))]; s += f"   {O[f'{nm}|{n}'][0]:+5.1f}  {O[f'{nm}|{n}'][2]:+5.2f} ({O[f'{nm}|{n}'][3]:+4.1f})"
        print(s)
    json.dump(O, open(f"{P.HERE}/single131.json", "w"), indent=0)
