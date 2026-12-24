"""Round 116 B: is the storm over? Storm days of 34 share indexes, a description and a learned score. Design years only (to 2019) unless the word open is given.
python3 storm116.py [open]"""
import os, sys, pickle, numpy as np, pandas as pd, lightgbm as lgb
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "../../fable")]
import data116 as D
OPEN = "open" in sys.argv; END = "2026-12-23" if OPEN else "2019-12-31"; H = 40; FACTS = ["ms", "ms5", "ms10", "ms20", "depth", "age", "sincelow", "bounce", "m5", "m10", "m20", "vol10", "vol60", "worst10", "year", "year3", "world", "worldch", "share"]


def saudi():
    """the terminal's own market line: the average daily move of the liquid Saudi shares; the user's library to 2012, the live table from 2013."""
    p = os.path.join(D.BASE, "saudi.pkl")
    if not os.path.exists(p):
        P = pickle.load(open(os.path.join(os.environ["RE_WORK"], "r106", "panel.pkl"), "rb")); r = np.log(P["C"].where(P["C"] > 0)).diff().clip(-.25, .25).where(P["elig"]).mean(axis=1)
        import saudi as SA
        B, _ = SA.load(); m = pd.concat([r.loc[:"2012-12-31"], B.mret.loc["2013-01-01":]]).dropna(); np.exp(m.cumsum()).to_pickle(p)
    return pd.read_pickle(p)


def measure(q): r = np.log(q).diff(); s = r.rolling(60, min_periods=40).std(); return r.rolling(60, min_periods=48).sum() / (s.shift(60) * np.sqrt(60))
def spells(ms):
    """number of the storm on each day, 0 = none: it starts at -1.18 or lower and ends above -0.59."""
    o = np.zeros(len(ms), int); s = False; n = 0
    for i, x in enumerate(ms):
        if not s and x <= -1.18: s = True; n += 1
        elif s and x > -.59: s = False
        o[i] = n if s else 0
    return o


def table():
    Q = {k: D.load(k, END) for k in D.IX if k != "saudi" and os.path.exists(D.path(k))}; Q["saudi"] = saudi().loc[:END]; M = {k: measure(q) for k, q in Q.items()}; cal = pd.bdate_range("1970-01-01", END); G = pd.DataFrame({k: m[~m.index.duplicated()].reindex(m.index.union(cal)).ffill(limit=8).reindex(cal) for k, m in M.items()}); St = pd.DataFrame({k: pd.Series(spells(M[k].fillna(0).values) > 0, M[k].index).astype(float).reindex(M[k].index.union(cal)).ffill(limit=8).reindex(cal) for k in M}); R = []
    for k, q in Q.items():
        r = np.log(q).diff(); ms = M[k]; sp = spells(ms.fillna(0).values); s60 = r.rolling(60, min_periods=40).std(); s250 = r.rolling(250, min_periods=200).std(); l = np.log(q); oth = [c for c in G if c not in (k, "saudi")]; w = G[oth].mean(axis=1); sh = St[oth].mean(axis=1); at = lambda s: s.reindex(s.index.union(q.index)).ffill().reindex(q.index)
        f = pd.DataFrame(dict(ms=ms, ms5=ms.shift(5), ms10=ms.shift(10), ms20=ms.shift(20), depth=(l - l.rolling(250, min_periods=200).max()) / (s250 * np.sqrt(60)), m5=l.diff(5) / (s60 * np.sqrt(5)), m10=l.diff(10) / (s60 * np.sqrt(10)), m20=l.diff(20) / (s60 * np.sqrt(20)), vol10=r.rolling(10).std() / s60, vol60=s60 / s250, worst10=r.rolling(10).min() / s60, year=l.diff(250) / (s250 * np.sqrt(250)), year3=l.diff(750) / (s250 * np.sqrt(750)), world=at(w), worldch=at(w.diff(10)), share=at(sh)))
        f["y"] = (l.shift(-H - 1) - l.shift(-1)) / (s250 * np.sqrt(H)); f["raw"] = np.exp(l.shift(-H - 1) - l.shift(-1)) - 1; f["end"] = pd.Series(q.index, q.index).shift(-H - 1); f["n"] = sp; f["c"] = k; age = np.zeros(len(q), int); since = np.zeros(len(q), int); bo = np.zeros(len(q)); a = b = 0; low = np.nan; v = l.values
        for i in range(len(q)):
            if sp[i] and (i == 0 or sp[i] != sp[i - 1]): a = b = 0; low = v[i]
            if sp[i]:
                a += 1; b += 1
                if v[i] <= low: low = v[i]; b = 0
                age[i], since[i], bo[i] = a, b, v[i] - low
        f["age"], f["sincelow"], f["bounce"] = age, since, bo / (s60 * np.sqrt(10)); f["left"] = pd.Series(sp, q.index).groupby(sp).transform("size").values - age; f["over"] = [bool(s and (pd.Series(sp[i:]) != s).any()) if False else True for i, s in enumerate(sp[:1])] * len(q); R.append(f[(sp > 0) & f.year.notna()].rename_axis("date").reset_index())
    return pd.concat(R, ignore_index=True), Q, M


def learn(X, years):
    """each January from all earlier storm days of every country but Saudi Arabia (a result that ends later is left out); the round 114 recipe: a line on places plus trees, average place against the learning days."""
    X = X.copy(); X["score"] = np.nan; imp = pd.Series(0., FACTS)
    for y in years:
        cut = pd.Timestamp(f"{y}-01-01"); tr = X[(X.c != "saudi") & (X.end < cut) & X.y.notna()].iloc[::3]; te = X[X.date.dt.year == y]
        if not len(te): continue
        A = np.sort(tr[FACTS].values, axis=0); n = len(tr); pl = lambda Z: np.nan_to_num(np.column_stack([np.where(np.isfinite(Z[:, j]), np.searchsorted(A[:np.isfinite(A[:, j]).sum(), j], Z[:, j]) / max(1, np.isfinite(A[:, j]).sum()) - .5, 0.) for j in range(Z.shape[1])])); T = pl(tr[FACTS].values.astype(float)); t = tr.y.clip(-4, 4).values; b = np.linalg.solve(T.T @ T + 50 * np.eye(T.shape[1]), T.T @ (t - t.mean()))
        m = lgb.train(dict(objective="regression", learning_rate=.03, num_leaves=15, min_data_in_leaf=max(200, n // 100), feature_fraction=.5, bagging_fraction=.6, bagging_freq=1, lambda_l2=5, verbose=-1, num_threads=4, seed=116, deterministic=True), lgb.Dataset(tr[FACTS].values.astype(float), t), 250); imp += pd.Series(m.feature_importance("gain") / m.feature_importance("gain").sum(), FACTS) / len(years)
        E = te[FACTS].values.astype(float); p1 = np.searchsorted(np.sort(T @ b), pl(E) @ b) / n; p2 = np.searchsorted(np.sort(m.predict(tr[FACTS].values.astype(float))), m.predict(E)) / n; X.loc[te.index, "score"] = (p1 + p2) / 2
    return X, imp


def judge(X, a, b, blocks):
    F = X[(X.c != "saudi") & (X.date >= a) & (X.date <= b) & X.y.notna() & X.score.notna()]; o = []
    for q, g in F.groupby(F.date.dt.to_period("Q")):
        if len(g) >= 60 and g.c.nunique() >= 5: o.append((q, g.score.corr(g.y, method="spearman")))
    v = pd.Series(dict(o)); print(f"foreign storm days {len(F)}, inside a quarter: rank link {v.mean():+.3f}, t {v.mean()/v.std()*np.sqrt(len(v)):.1f}, {len(v)} quarters, above 0 in {100*(v > 0).mean():.0f}%"); w = 0; s = []
    for y0, y1 in blocks:
        g = F[(F.date.dt.year >= y0) & (F.date.dt.year <= y1)]
        if len(g) < 90: s.append(f"{y0}-{y1}: too few"); continue
        r = g.score.rank(pct=True); hi, lo = g.raw[r > 2 / 3].mean(), g.raw[r <= 1 / 3].mean(); w += hi > lo; s.append(f"{y0}-{y1}: {100*hi:+.1f}/{100*lo:+.1f}")
    print(f"best third / worst third, the next {H} sessions: " + "  ".join(s) + f"  -> better in {w} of {len(blocks)}"); g = X[(X.c == "saudi") & (X.date >= a) & (X.date <= b) & X.y.notna() & X.score.notna()]
    if len(g) > 60: r = g.score.rank(pct=True); print(f"Saudi storm days {len(g)} in {g.n.nunique()} storms: best third {100*g.raw[r > 2/3].mean():+.1f}%, middle {100*g.raw[(r > 1/3) & (r <= 2/3)].mean():+.1f}%, worst third {100*g.raw[r <= 1/3].mean():+.1f}%; rank link {g.score.corr(g.y, method='spearman'):+.2f}; by storm (start, days, average score, next {H}): " + "; ".join(f"{h.date.iloc[0].date()} {len(h)}d {h.score.mean():.2f} {100*h.raw.mean():+.0f}%" for _, h in g.groupby("n")))


if __name__ == "__main__":
    X, Q, M = table(); X.to_pickle(os.path.join(D.BASE, "storm_open.pkl" if OPEN else "storm_design.pkl")); F = X[X.c != "saudi"]; S = F.groupby(["c", "n"]).agg(a=("date", "first"), days=("age", "max"), low=("ms", "min")).reset_index(); lst = {k: M[k].index[-1] for k in M}
    print(f"{len(Q) - 1} countries, {len(S)} storms, {len(F)} storm days to {END}; a storm lasted {S.days.median():.0f} sessions in the middle, a quarter more than {S.days.quantile(.75):.0f}, one in ten more than {S.days.quantile(.9):.0f}; starts by quarter: {S.a.dt.to_period('Q').nunique()} different quarters")
    for nm, c in (("age of the storm (sessions)", pd.cut(F.age, [0, 10, 20, 40, 60, 90, 999])), ("depth (the measure)", pd.cut(F.ms, [-99, -4, -3.2, -2.53, -1.8, -1.18, 0])), ("sessions since the lowest close", pd.cut(F.sincelow, [-1, 0, 5, 10, 20, 40, 999]))):
        g = F[F.y.notna()].groupby(c, observed=True); print(nm + ": " + "  ".join(f"{str(k)} {100*h.raw.mean():+.1f}% ({100*(h.raw > 0).mean():.0f} of 100 up, {h.groupby(['c', 'n']).ngroups} storms)" for k, h in g))
    allr = pd.concat([pd.Series(np.exp(np.log(Q[k]).shift(-H - 1) - np.log(Q[k]).shift(-1)) - 1) for k in Q if k != "saudi"]).dropna(); print(f"any day: {100*allr.mean():+.1f}%, {100*(allr > 0).mean():.0f} of 100 up")
    X, imp = learn(X, range(2000, int(END[:4]) + 1)); X.to_pickle(os.path.join(D.BASE, "storm_scored_open.pkl" if OPEN else "storm_scored.pkl")); print("what the trees read: " + ", ".join(f"{k} {100*v:.0f}%" for k, v in imp.sort_values(ascending=False).items())); judge(X, "2000-01-01", "2019-12-31", [(y, y + 1) for y in range(2000, 2020, 2)])
    if OPEN: print("--- 2020-26"); judge(X, "2020-01-01", END, [(2020, 2021), (2022, 2023), (2024, 2026)])
