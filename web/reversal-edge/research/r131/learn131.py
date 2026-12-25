"""Round 131, step 1: the learners. Every January they are taught anew on all earlier years (from 1975), then they give a mark to every share on every fifth evening of the new year.
python3 learn131.py [first year] [last year]      -> <root>/<design|open>/marks.npz: one column a version, rows as in facts.npz"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
import panel131 as P, facts131 as F
from concurrent.futures import ProcessPoolExecutor
NAMES = list(F.FACTS); SIGN = np.array([F.FACTS[k][1] for k in NAMES]); FAM = [F.FACTS[k][0] for k in NAMES]; FIRST = 1975; GAP = 122
SETS = [(1000, "s"), (1000, "l"), (9999, "s"), (9999, "l")]; TREE = dict(n_estimators=300, learning_rate=.03, num_leaves=16, colsample_bytree=.4, subsample=.5, subsample_freq=1, max_bin=63, force_col_wise=True, verbose=-1, n_jobs=1)
D = {}


def rows():
    """facts as places, evenings, years, and the two aims (the place of the result inside the list it is taught on)."""
    if D: return D
    dates, cols, _ = P.load("c"); f = f"{P.DIR}/facts.npz"; z = np.load(f); ti = z["ti"]; Y = z["Y"]; rk = z["rk"]; D.update(X=z["P"], ti=ti, si=z["si"], rk=rk, Y=Y, wk=z["wk"], mk=z["mk"], dates=dates, cols=cols); D["yr"] = dates.year.values[ti]; D["ev"] = np.searchsorted(z["wk"], ti); D["aim"] = {}
    for lst in (1000, 9999):
        g = rk <= lst; q = pd.DataFrame(np.where(g[:, None], Y[:, 1:], np.nan)).groupby(ti); pl = (q.rank(pct=True) - .5 - .5 / q.transform("count")).values.astype("float32")           # places over 20, 40, 60, 120 sessions
        D["aim"][lst, "s"] = pl[:, 1]; D["aim"][lst, "l"] = np.where(np.isfinite(pl).all(1), pl.mean(1), np.nan).astype("float32")
    g = rk <= 1000; k = np.zeros_like(D["X"]); k[g] = F.places(z["F"][g], ti[g]); D["X1000"] = k                     # taught on the 1,000 most traded: the places are places among those 1,000, and only they get a mark
    return D


def lesson(y, lst, aim):
    d = rows(); t0 = d["ti"][np.searchsorted(d["yr"], y)]; a = d["aim"][lst, aim]; g = (d["yr"] >= FIRST) & (d["ti"] + GAP <= t0) & (d["rk"] <= lst) & (d["ev"] % 2 == 0) & np.isfinite(a); w = np.bincount(d["ev"][g], minlength=len(d["wk"])); return np.flatnonzero(g), a, w


def fit(job):
    kind, y, lst, aim, seed = job; d = rows(); i, a, n = lesson(y, lst, aim); w = 1. / n[d["ev"][i]]; w = w / w.mean(); XX = d["X1000"] if lst == 1000 else d["X"]; X, t = XX[i], a[i].copy(); te = np.flatnonzero((d["yr"] == y) & (d["rk"] <= lst)); rng = np.random.default_rng(seed)
    if os.environ.get("R131_SHUFFLE"):                                         # the nonsense lesson: results dealt out again among the shares of the same evening
        o = np.lexsort((rng.random(len(i)), d["ti"][i])); b = np.lexsort((np.arange(len(i)), d["ti"][i])); t[b] = t[o]
    if kind == "L":
        from scipy.optimize import lsq_linear
        W = w[:, None]; A = (X * W).T.astype("float64") @ X / w.sum(); b = (X * W).T.astype("float64") @ t / w.sum(); A += .1 * np.trace(A) / len(A) * np.eye(len(A)); R = np.linalg.cholesky(A).T; lo = np.where(SIGN > 0, 0, -np.inf); hi = np.where(SIGN < 0, 0, np.inf); q = lsq_linear(R, np.linalg.solve(R.T, b), (lo, hi)).x; return job, te, (XX[te] @ q).astype("float32"), q
    if kind in "MT":
        import lightgbm as lgb
        m = lgb.LGBMRegressor(**TREE, min_child_samples=max(50, len(i) // 100), random_state=seed, **(dict(monotone_constraints=SIGN.tolist(), monotone_constraints_method="intermediate") if kind == "M" else {})).fit(X, t, sample_weight=w); return job, te, m.predict(XX[te]).astype("float32"), m.booster_.feature_importance("gain")
    from sklearn.neural_network import MLPRegressor
    k = rng.choice(len(i), min(len(i), 200000), replace=False, p=w / w.sum()); m = MLPRegressor(hidden_layer_sizes=(32, 16), alpha=1e-2, batch_size=2048, learning_rate_init=2e-3, max_iter=10, random_state=seed).fit(X[k] * 3.46, t[k] * 3.46); return job, te, m.predict(XX[te] * 3.46).astype("float32"), None


def equal():
    """E: every fact with a fixed direction votes, equal votes inside a family, equal votes for the families."""
    d = rows(); o = np.zeros(len(d["ti"]), "float32"); fam = sorted({f for f, s in zip(FAM, SIGN) if s})
    for f in fam: j = [i for i in range(len(FAM)) if FAM[i] == f and SIGN[i]]; o += (d["X"][:, j] * SIGN[j]).mean(1) / len(fam)
    return o


def place(x, ti): g = pd.Series(x).groupby(ti); return (g.rank(pct=True) - .5 - .5 / g.transform("count")).values.astype("float32")


def walk(jobs, out, workers=4):
    d = rows(); t0 = time.time(); S = {}; n = {}; W = {}
    with ProcessPoolExecutor(workers) as ex:
        for c, (job, te, p, q) in enumerate(ex.map(fit, jobs)):
            k, y, lst, aim, seed = job; v = f"{k}{'k' if lst == 1000 else 'a'}{aim}"; S.setdefault(v, np.full(len(d["ti"]), np.nan, "float32")); x = np.where(np.isfinite(S[v][te]), S[v][te], 0) + p; S[v][te] = x; W.setdefault(v, {}).setdefault(y, []).append(q)
            if c % 60 == 0: print(f"{c+1} of {len(jobs)} fits, {time.time()-t0:.0f} s", flush=True)
    for v in list(S): S[v] = place(S[v], d["ti"]); S[v][~np.isfinite(S[v])] = np.nan
    for v in [v for v in S if v[0] == "M" and "L" + v[1:] in S]: S["ML" + v[1:]] = place(S[v] + S["L" + v[1:]], d["ti"])
    S["E"] = place(equal(), d["ti"]); np.savez(f"{P.DIR}/{out}.npz", **S); import pickle; pickle.dump(W, open(f"{P.DIR}/{out}_inside.pkl", "wb")); print(out, len(jobs), "fits,", f"{time.time()-t0:.0f} s, versions:", " ".join(sorted(S)))


if __name__ == "__main__":
    a, b = (int(x) for x in (sys.argv[1:3] if len(sys.argv) > 2 else (1994, 2019))); assert b <= 2019 or P.OPEN; Yr = range(a, b + 1)[::-1]; what = os.environ.get("R131_KINDS", "LMTN"); J = []
    for y in Yr:
        for lst, aim in SETS:
            if "L" in what: J.append(("L", y, lst, aim, 0))
            if "M" in what: J += [("M", y, lst, aim, s) for s in range(3)]
        if "T" in what: J += [("T", y, 1000, "l", s) for s in range(3)]
        if "N" in what: J += [("N", y, 1000, "l", s) for s in range(5)]
    walk(J, os.environ.get("R131_OUT", "marks"))
