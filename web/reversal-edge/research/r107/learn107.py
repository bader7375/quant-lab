"""Round 107, step 21 (design years only): can a learner pick the better dips? Trained every January on all earlier years of the 21 markets, asked for the year ahead (2008-2019).
Target: what the rule's own trade earned (bought next open, sold at the rebound or after 20 sessions, 0.4% costs). Compared with the plain order (best momentum first)."""
import pool107 as P, brake107 as B, saudi107 as SD, final107 as F7, lib107 as M, numpy as np, pandas as pd, sys, os, pickle, time
from numba import njit
import lightgbm as lgb, multi106 as MU
FE = ["z3", "z5", "z10", "S", "own5", "own60", "mom6", "mom12", "vol", "volp", "ibs", "hi", "r3", "up", "MS", "m20", "m5", "wm", "wf", "cnt", "mz3"]


@njit(cache=True)
def outcome(ii, jj, Of, Cl, ex, cap, cost):
    n = len(ii); out = np.full(n, np.nan); held = np.zeros(n); T = Of.shape[0]
    for q in range(n):
        i = ii[q]; j = jj[q]; d = i + 1
        if d >= T - 1 or not np.isfinite(Cl[d, j]) or not (Of[d, j] > 0): continue
        t = d
        while t < T - 1 and not (ex[t, j] or t - d + 1 >= cap): t += 1
        x = min(t + 1, T - 1); out[q] = Of[x, j] / Of[d, j] - 1 - cost; held[q] = x - d
    return out, held


def table(W, g, zmax=-1.):
    z3 = W["z3"]; c = W["el"] & (z3 <= zmax) & np.isfinite(W["MS"]) & np.isfinite(W["mom6"]); c[:int(np.searchsorted(W.dates.values, np.datetime64("2004-01-01")))] = False; ii, jj = np.nonzero(c); y, held = outcome(ii, jj, W.pan["Of"], W.pan["Cl"], z3 > 1, 20, .004)
    wm, wf = B.world(W); dip = np.zeros(z3.shape, "float32"); mz = np.zeros(z3.shape, "float32")
    for k in range(len(W.mks)):
        q = W.mk == k; e = W["el"][:, q]; n = np.maximum(e.sum(1), 1); dip[:, q] = ((e & (z3[:, q] <= -1.5)).sum(1) / n)[:, None]; mm = W.m[W.mks[k]]; sd = mm.rolling(60, min_periods=40).std(); mz[:, q] = (mm.rolling(3).sum() / (sd.shift(3) * np.sqrt(3))).reindex(W.dates).values[:, None]
    get = lambda n: {"wm": np.nan_to_num(g[ii, 0], nan=0.), "wf": wf[ii, 0], "cnt": dip[ii, jj], "mz3": mz[ii, jj]}[n] if n in ("wm", "wf", "cnt", "mz3") else W[n][ii, jj].astype("float32")
    X = pd.DataFrame({n: get(n) for n in FE}); return ii, jj, X, y, held


def walk(W, tab, years=range(2008, 2020), fe=FE, target="net", seed=1):
    ii, jj, X, y, held = tab; yr = W.dates.year.values[ii]; ds = W.dates.values[ii]; t = np.clip(y, -.2, .2) if target == "net" else np.clip(y, -.2, .2) / np.sqrt(np.maximum(held, 1)); pred = np.full(len(ii), np.nan); qs = {}
    for Y in years:
        tr = (ds < np.datetime64(f"{Y}-01-01") - np.timedelta64(45, "D")) & np.isfinite(t); te = yr == Y; m = lgb.train(dict(objective="regression", learning_rate=.05, num_leaves=31, min_data_in_leaf=2000, feature_fraction=.6, bagging_fraction=.5, bagging_freq=1, verbose=-1, seed=seed, num_threads=4), lgb.Dataset(X.loc[tr, fe], t[tr]), 150)
        pred[te] = m.predict(X.loc[te, fe]); p = m.predict(X.loc[tr, fe]); qs[Y] = np.quantile(p, [.5, .8, .9, .95])
    return pred, qs, m


if __name__ == "__main__":
    t0 = time.time(); ms, _ = SD.fundworld(); W = P.World(P.OLD); g = F7.gate(W, ms); tab = table(W, g); ii, jj, X, y, held = tab; pred, qs, m = walk(W, tab); print("events", len(ii), "seconds", round(time.time() - t0)); yr = W.dates.year.values[ii]; ok = np.isfinite(pred) & np.isfinite(y)
    calm = X.MS.values > -.59; rule = calm & (X.wm.values > -.59) & (X.mom6.values >= .8) & (X.z3.values <= -1.5)
    day = lambda q: pd.Series(y[q]).groupby(ii[q]).mean()
    for lab, sel in (("all dips z3<-1", ok), ("calm weather", ok & calm), ("bad weather", ok & ~calm), ("the rule's own dips", ok & rule)):
        r = pd.Series(pred[sel]).groupby(yr[sel]).rank(pct=True).values; o = [y[sel][(r > a) & (r <= a + .2)] for a in (0, .2, .4, .6, .8)]; top = y[sel][r > .95]; print(f"{lab:22s} by fifth of the learner's mark, mean trade: " + " ".join(f"{100*x.mean():+5.2f}" for x in o) + f" | top 5%: {100*top.mean():+5.2f} | won in top fifth {100*(o[-1]>0).mean():.0f}% | n {len(r)}")
    for lab, sel in (("the rule's own dips", ok & rule), ("all dips z3<-1", ok)):
        r = pd.Series(pred[sel]).groupby(yr[sel]).rank(pct=True).values; q = pd.Series(X.mom6.values[sel]).groupby(yr[sel]).rank(pct=True).values; print(f"  {lab}: top fifth by year, learner/momentum: " + " ".join(f"{Y}:{100*y[sel][(yr[sel]==Y)&(r>.8)].mean():+.1f}/{100*y[sel][(yr[sel]==Y)&(q>.8)].mean():+.1f}" for Y in range(2008, 2020)))
    imp = pd.Series(m.feature_importance("gain"), FE); print("what the learner uses most (2019 model):", " ".join(f"{k} {100*v/imp.sum():.0f}%" for k, v in imp.sort_values(ascending=False).items()))
    T, N = W["z3"].shape; PR = np.full((T, N), np.nan); PR[ii, jj] = pred; TH = {q: np.full((T, 1), np.inf) for q in range(4)}
    for Y in qs:
        for q in range(4): TH[q][W.dates.year == Y] = qs[Y][q]
    pickle.dump(dict(pred=PR, th=TH), open(os.path.join(os.path.dirname(M.DATA), "learn_old.pkl"), "wb"))
    ER = [("08-10", "2008-01-01", "2010-12-31"), ("11-13", "2011-01-01", "2013-12-31"), ("14-16", "2014-01-01", "2016-12-31"), ("17-19", "2017-01-01", "2019-12-31"), ("08-19", "2008-01-01", "2019-12-31")]; dev = np.isin(W.mk, [W.mks.index(x) for x in B.DEV])[None, :]; x = W["z3"] > 1; A = dict(slots=20, w=.05, per_day=5, exit=x)
    for s, U in (("ALL 21", np.ones((1, N), bool)), ("8 DEVELOPED", dev)):
        base = F7.book(W, g); c0 = base[0]["cand"] & U; b0 = base[1]["cand"] & U; c1 = (W["MS"] > -.59) & (g > -.59) & U; bad = np.isfinite(W["MS"]) & (W["MS"] <= -.59) & U; V = {}
        V["the simple rule (both halves)"] = [{**base[0], "cand": c0}, {**base[1], "cand": b0}]; V["calm half: momentum order"] = [W.eng(c0, W["mom6"], 20, **A)]; V["calm half: learner's order"] = [W.eng(c0, PR, 20, **A)]
        for q, n in ((1, "top 20%"), (2, "top 10%"), (3, "top 5%")): V[f"calm: any dip marked {n}"] = [W.eng(c1 & (PR >= TH[q]), PR, 20, **A)]; V[f"any weather: any dip marked {n}"] = [W.eng(U & (PR >= TH[q]), PR, 20, **A)]; V[f"bad weather: any dip marked {n}, 2.5%"] = [W.eng(bad & (PR >= TH[q]), PR, 20, slots=20, w=.025, per_day=5, exit=x)]
        V["learner both halves: top 10% calm 5%, top 5% bad 2.5%"] = [W.eng(c1 & (PR >= TH[2]), PR, 20, **A), W.eng(bad & (PR >= TH[3]), PR, 20, slots=20, w=.025, per_day=5, exit=x)]
        print(f"== {s}\n" + " " * 56 + " ".join(f"{e[0]:>10s}" for e in ER))
        for n, e in V.items(): print(P.row(n, W.go(e, start="2008-01-01"), ER=ER) + "  || 0.8%:" + P.row(n, W.go(e, start="2008-01-01", side=.004), ER=ER)[56 + 44:56 + 55])
    print("seconds", round(time.time() - t0))
