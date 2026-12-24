"""Round 116 C: after a sudden big move on heavy trading, does a US share go on or fade? The 200 most traded shares of each evening; design years only (to 2019) unless the word open is given.
python3 events116.py [open]"""
import os, sys, pickle, numpy as np, pandas as pd, lightgbm as lgb, json, time
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r111"))
import world111 as W1
OPEN = "open" in sys.argv; END = "2026-12-23" if OPEN else "2019-12-31"; BASE = os.path.join(os.path.dirname(os.environ["RE_WORK"].rstrip("/")), "r116"); HS = (10, 20, 40)
FACTS = ["size", "up", "z", "volm", "gap", "ibs", "m5", "m20", "m60", "m120", "m250", "hi", "mk", "nev", "volp", "since", "rhythm", "MS", "money"]


def one(a):
    s, f = a; d = W1.read((s, f))[1].loc["1988-01-01":]
    if len(d) < 300: return s, None
    k, _ = W1.CL.fix(d); bad = W1.ST2.jumps(d.close * k, clean=True)[1]; return s, pd.DataFrame(dict(o=d.open * k, h=d.high * k, l=d.low * k, c=d.close * k, v=d.volume / k, val=d.volume * d.close, bad=bad)).astype("float32")


def panel():
    p = os.path.join(BASE, "us200.pkl")
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    k0 = set(json.load(open(W1.KEEP))); a, b = W1.files(); F = [(s, f) for s, f in sorted({**a, **b}.items()) if s in k0 or s == "IBM"]
    with ProcessPoolExecutor(4) as ex: E = {s: d for s, d in ex.map(one, F, chunksize=20) if d is not None}
    idx = E["IBM"].index; al = lambda q: pd.DataFrame({s: E[s][q] for s in E}).reindex(idx).astype("float32"); P = {q: al(q) for q in ("o", "h", "l", "c", "v", "val", "bad")}; pickle.dump(P, open(p, "wb"), protocol=4); return P


def events():
    P = panel(); C, O, H_, L_, V, X = (P[k] for k in ("c", "o", "h", "l", "v", "val")); C = C.astype(float); O = O.where((O > 0) & ((O / C - 1).abs() < .6), C).astype(float); med = X.fillna(0).rolling(60, min_periods=40).median(); line = np.where(C.index < pd.Timestamp("2003-06-01"), 1e6, 20e6); el = C.notna() & (C.notna().cumsum() >= 250) & med.ge(pd.Series(line, C.index), axis=0) & (V > 0) & ~(P["bad"].fillna(0).rolling(250, min_periods=1).max() > 0); money = med.where(el).rank(axis=1, ascending=False); el = el & (money <= 200)
    r = np.log(C).diff(); m = r.where(el.shift(1).fillna(False).astype(bool)).mean(axis=1); res = r.sub(m, axis=0); sw = res.rolling(60, min_periods=40).std().shift(1); z = res / sw; vm = V / V.rolling(60, min_periods=40).median().shift(1); ev = (z.abs() >= 4) & (vm >= 2) & el; sm = m.rolling(60, min_periods=40).std(); MS = m.rolling(60, min_periods=48).sum() / (sm.shift(60) * np.sqrt(60)); mz = m / sm.shift(1); lc = np.log(C); px = O.where(pd.Series(C.index >= pd.Timestamp("2003-06-01"), C.index), C, axis=0) if False else pd.DataFrame(np.where((C.index >= pd.Timestamp("2003-06-01"))[:, None], O.values, C.values), C.index, C.columns); px = px.where(C.notna()).ffill(limit=5)
    vol = sw.where(el).rank(axis=1, pct=True); hi = (C / C.rolling(250, min_periods=200).max()).shift(1) - 1; mv = {k: (lc - lc.shift(k)).shift(1).sub(m.rolling(k).sum().shift(1), axis=0) / (sw * np.sqrt(k)) for k in (5, 20, 60, 120, 250)}; gap = (O / C.shift(1) - 1) / (C / C.shift(1) - 1); ibs = (C - L_) / (H_ - L_).where(H_ > L_); fw = {h: px.shift(-1 - h) / px.shift(-1) - 1 for h in HS}; av = {h: fw[h].where(el).mean(axis=1) for h in HS}
    I, J = np.nonzero(ev.values); at = lambda q: q.values[I, J]; D = pd.DataFrame(dict(t=I, date=C.index[I], sym=C.columns[J], size=np.abs(at(z)), up=(at(z) > 0).astype(float), z=at(z), volm=np.log(at(vm)), gap=np.clip(at(gap), -1, 2), ibs=at(ibs), hi=at(hi), mk=mz.values[I], nev=ev.sum(axis=1).values[I], volp=at(vol), MS=MS.values[I], money=at(money), **{f"m{k}": at(v) for k, v in mv.items()})); D.loc[D.date < "2003-06-01", "gap"] = np.nan
    D = D.sort_values(["sym", "t"]); s = D.groupby("sym").t.diff(); D["since"] = s.clip(upper=250).fillna(250); D["rhythm"] = np.where(s.notna(), np.min([np.abs(s - 63 * k) for k in (1, 2, 3, 4)], axis=0), 40); D = D.sort_values(["t", "sym"]).reset_index(drop=True)
    for h in HS: D[f"x{h}"] = fw[h].values[D.t, C.columns.get_indexer(D.sym)] - av[h].values[D.t]; D[f"end{h}"] = [C.index[t + 1 + h] if t + 1 + h < len(C) else pd.NaT for t in D.t]
    return D[(D.date >= "1990-01-01") & (D.date <= END)].reset_index(drop=True)


def learn(D, years):
    D = D.copy(); D["score"] = np.nan; imp = pd.Series(0., FACTS)
    for y in years:
        cut = pd.Timestamp(f"{y}-01-01"); tr = D[(D.end20 < cut) & D.x20.notna()]; te = D[D.date.dt.year == y]
        if not len(te): continue
        X = tr[FACTS].values.astype(float); E = te[FACTS].values.astype(float); n = len(tr); A = [np.sort(c[np.isfinite(c)]) for c in X.T]; pl = lambda Z: np.nan_to_num(np.column_stack([np.where(np.isfinite(Z[:, j]), np.searchsorted(A[j], Z[:, j]) / max(1, len(A[j])) - .5, 0.) for j in range(Z.shape[1])])); T = pl(X); t = tr.x20.clip(-.3, .3).values; b = np.linalg.solve(T.T @ T + 50 * np.eye(T.shape[1]), T.T @ (t - t.mean()))
        m = lgb.train(dict(objective="regression", learning_rate=.03, num_leaves=15, min_data_in_leaf=max(50, n // 50), feature_fraction=.5, bagging_fraction=.6, bagging_freq=1, lambda_l2=5, verbose=-1, num_threads=4, seed=116, deterministic=True), lgb.Dataset(X, t), 250); imp += pd.Series(m.feature_importance("gain") / m.feature_importance("gain").sum(), FACTS) / len(years); D.loc[te.index, "score"] = (np.searchsorted(np.sort(T @ b), pl(E) @ b) / n + np.searchsorted(np.sort(m.predict(X)), m.predict(E)) / n) / 2
    return D, imp


WIN = [("2000-07", "2000-01-01", "2007-12-31"), ("2008-13", "2008-01-01", "2013-12-31"), ("2014-19", "2014-01-01", "2019-12-31")]; NEW = [("2020-26", "2020-01-01", "2026-12-23"), ("2023-26", "2023-01-01", "2026-12-23")]
def show(nm, g, wins, h=20):
    q = g[g[f"x{h}"].notna()]; mo = q.groupby(q.date.dt.to_period("M"))[f"x{h}"].mean(); print(f"{nm:46s}" + "  ".join(f"{n} {100*k[f'x{h}'].mean():+5.2f} ({len(k)})" for n, k in ((n, q[(q.date >= a) & (q.date <= b)]) for n, a, b in wins)) + f"  | all {100*q[f'x{h}'].mean():+.2f}, t by month {mo.mean()/mo.std()*np.sqrt(len(mo)):.1f}, better than the list {100*(q[f'x{h}'] > 0).mean():.0f}%")


if __name__ == "__main__":
    t0 = time.time(); D = events(); D.to_pickle(os.path.join(BASE, "events_open.pkl" if OPEN else "events_design.pkl")); wins = [("1990-99", "1990-01-01", "1999-12-31")] + WIN + (NEW if OPEN else []); print(f"{len(D)} events of {D.sym.nunique()} shares, {len(D)/((D.date.iloc[-1]-D.date.iloc[0]).days/365.25):.0f} a year, {100*D.up.mean():.0f}% jumps up; {time.time()-t0:.0f}s\npoints above the average of the list, number of events in brackets")
    for h in HS:
        for nm, g in ((f"jumps up, next {h} sessions", D[D.up == 1]), (f"drops, next {h} sessions", D[D.up == 0])): show(nm, g, wins, h)
    U, N = D[D.up == 1], D[D.up == 0]
    for nm, g in (("jumps up of 6 swings or more", U[U["size"] >= 6]), ("jumps up, half or more of it a gap", U[U.gap >= .5]), ("jumps up, closed in the top fifth of the day", U[U.ibs >= .8]), ("jumps up, results rhythm (63 sessions +-7)", U[U.rhythm <= 7]), ("jumps up after a weak half-year", U[U.m120 < -1]), ("jumps up after a strong half-year", U[U.m120 > 1]), ("drops of 6 swings or more", N[N["size"] >= 6]), ("drops, half or more of it a gap", N[N.gap >= .5]), ("drops, closed in the lowest fifth", N[N.ibs <= .2]), ("drops, results rhythm", N[N.rhythm <= 7]), ("drops after a strong half-year", N[N.m120 > 1]), ("drops after a weak half-year", N[N.m120 < -1])): show(nm, g, wins)
    D, imp = learn(D, range(2000, int(END[:4]) + 1)); D.to_pickle(os.path.join(BASE, "events_scored_open.pkl" if OPEN else "events_scored.pkl")); S = D[D.score.notna()]; wins = WIN + (NEW if OPEN else []); print("what the trees read: " + ", ".join(f"{k} {100*v:.0f}%" for k, v in imp.sort_values(ascending=False).items()))
    for i in range(5): show(f"learned score, fifth {i+1}{' (best)' if i == 4 else ' (worst)' if i == 0 else ''}", S[(S.score > i / 5) & (S.score <= (i + 1) / 5)], wins)
    show("best fifth, 40 sessions", S[S.score > .8], wins, 40); show("best fifth, 10 sessions", S[S.score > .8], wins, 10); show("best tenth", S[S.score > .9], wins)
    q = S[S.x20.notna()]; k = pd.Series({p: g.score.corr(g.x20, method="spearman") for p, g in q.groupby(q.date.dt.to_period("Q")) if len(g) >= 20}); print(f"rank link by quarter {k.mean():+.3f}, t {k.mean()/k.std()*np.sqrt(len(k)):.1f}; {time.time()-t0:.0f}s")
