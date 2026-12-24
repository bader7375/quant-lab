"""Round 114: the learned gap score. New indicators for every fund and day, two models (trees, straight line), retrained each January on the past only.
python3 learn114.py  -> <work>/../r114/score_<design|open>.pkl and the rank links by period"""
import lib114 as L, numpy as np, pandas as pd, pickle, os, sys, time, lightgbm as lgb
from concurrent.futures import ProcessPoolExecutor
HZ = (5, 10, 20, 40); TAG = "open" if L.OPEN else "design"
E = [("05-07", "2005-01-01", "2007-12-31"), ("08-12", "2008-01-01", "2012-12-31"), ("13-19", "2013-01-01", "2019-12-31")] + ([("20-26", "2020-01-01", "2026-12-23"), ("23-26", "2023-01-01", "2026-12-23")] if L.OPEN else [])


def facts(Z, el):
    """indicator tables, all known in the evening of the day (the worth of day t is published that evening)."""
    P, N, G, A, V, H, Lo = (Z[k] for k in ("P", "N", "G", "A", "V", "H", "L")); lp = np.log(A.ffill(limit=5)); ln = np.log(N.ffill(limit=5)); rp = lp.diff().clip(-.3, .3); rn = ln.diff().clip(-.3, .3); vp = rp.rolling(60, min_periods=40).std().clip(lower=.001); vn = rn.rolling(60, min_periods=40).std().clip(lower=.0005); g = G.ffill(limit=5); grp = pd.Series({s: L.GROUP.get(s) for s in G.columns}); F = {}
    for n in (20, 60, 120, 250, 500): F[f"gapz{n}"] = L.gapz(g, n)
    F["gap"] = g; F["gaplow"] = g - g.rolling(500, min_periods=250).min(); F["gaprank3y"] = (g - g.rolling(750, min_periods=250).mean())
    for n in (1, 3, 5, 10, 20, 60): F[f"gapch{n}"] = g - g.shift(n)
    eg = g.where(el)
    for nm, q in (("ch5", F["gapch5"]), ("ch20", F["gapch20"]), ("z", F["gapz250"]), ("lev", eg)):          # against the funds of the same kind, and the kind itself
        k = pd.DataFrame({s: q.where(el).loc[:, grp[grp == x].index].median(axis=1) for x in grp.unique() for s in grp[grp == x].index})[G.columns]; F["kind_" + nm] = k; F["own_" + nm] = q - k
    for n in (5, 20, 60, 250): F[f"worth{n}"] = (ln - ln.shift(n)) / (vn * np.sqrt(n)); F[f"price{n}"] = (lp - lp.shift(n)) / (vp * np.sqrt(n))
    F["price1"] = rp / vp; F["volp"] = np.log(vp); F["volratio"] = np.log(vp / vn); F["volch"] = np.log(rp.rolling(10, min_periods=8).std().clip(lower=.0005) / vp); F["shock"] = np.log(V.rolling(5, min_periods=3).mean() / V.rolling(60, min_periods=40).mean()); F["shock1"] = np.log(V / V.rolling(60, min_periods=40).mean()).clip(-4, 4); F["dollars"] = np.log(V.rolling(60, min_periods=40).median())
    F["range"] = np.log(H / Lo).rolling(10, min_periods=8).mean() / vp; F["close_in_range"] = ((P - Lo) / (H - Lo)).where(H > Lo).rolling(5, min_periods=3).mean(); F["amihud"] = np.log((rp.abs() / V).rolling(60, min_periods=40).mean() + 1e-13)
    d = (np.log(Z["A"]).diff() - np.log(P).diff()).clip(0, .2); F["payout"] = d.rolling(250, min_periods=200).sum(); F["since_payout"] = _since(d > .0005)
    F["halflife"] = g.diff().rolling(250, min_periods=200).cov(g.shift()) / g.shift().rolling(250, min_periods=200).var(); F["link_worth"] = rp.rolling(120, min_periods=80).corr(rn)
    m = np.log(Z["spy"]).diff(); sd = m.rolling(60, min_periods=40).std(); wide = lambda s: pd.DataFrame(np.repeat(s.values[:, None], G.shape[1], 1), G.index, G.columns)
    F["us60"] = wide(m.rolling(60, min_periods=48).sum() / (sd.shift(60) * np.sqrt(60))); F["us5"] = wide(m.rolling(5).sum() / (sd.shift(5) * np.sqrt(5))); F["usvol"] = wide(np.log(sd)); F["allgap"] = wide(F["gapz250"].where(el).median(axis=1)); F["allgap5"] = wide(F["gapch5"].where(el).median(axis=1)); F["month"] = wide(pd.Series(G.index.month.astype(float), G.index)); F["kind"] = pd.DataFrame(np.repeat(grp.map({"equity": 0, "bond": 1, "muni": 2, "preferred": 3}).values[None, :].astype(float), len(G), 0), G.index, G.columns)
    return F


def _since(hit):
    v = hit.values; o = np.full(v.shape, np.nan); c = np.full(v.shape[1], 250.)
    for t in range(len(v)): c = np.where(v[t], 0, np.minimum(c + 1, 250)); o[t] = c
    return pd.DataFrame(o, hit.index, hit.columns)


def table(Z, el, F):
    """long table: facts as they are and as the day's percentile, targets = the day's percentile of the return from the next open, h sessions."""
    O = Z["O"]; ei, ej = np.where(el.values); D = pd.DataFrame({"date": Z["P"].index.values[ei], "sym": np.asarray(Z["P"].columns)[ej], "t": ei})
    for k, v in F.items(): D[k] = v.values[ei, ej].astype("float32")
    g = D.groupby("t"); own = [k for k in F if k not in ("us60", "us5", "usvol", "allgap", "allgap5", "month", "kind")]; R = g[own].rank(pct=True).astype("float32") - .5; R.columns = ["r_" + c for c in own]; D = pd.concat([D, R], axis=1)
    for h in HZ: y = (O.shift(-1 - h) / O.shift(-1) - 1); y = y.where(y.abs() < 1.5).values[ei, ej]; D[f"y{h}"] = y.astype("float32"); D[f"q{h}"] = (D.groupby("t")[f"y{h}"].rank(pct=True) - .5).astype("float32")
    n = D.groupby("t").sym.transform("size"); return D[n >= 15].reset_index(drop=True), list(F) + list(R.columns), list(R.columns)


_D = _X = None
def fit(a):
    Y, h, kind = a; D = _D; cut = np.searchsorted(_X, np.datetime64(f"{Y}-01-01")) - (h + 2); tr = D[(D.t < cut) & (D.t % 3 == 0) & D[f"q{h}"].notna()]; te = D[(D.date >= f"{Y}-01-01") & (D.date <= f"{Y}-12-31")]
    if kind == "line":
        A = np.nan_to_num(tr[FR].values); w = np.linalg.solve(A.T @ A + 50 * np.eye(A.shape[1]), A.T @ tr[f"q{h}"].values); return a, te.index.values, np.nan_to_num(te[FR].values) @ w
    m = lgb.train(dict(objective="regression", learning_rate=.03, num_leaves=15, min_data_in_leaf=max(200, len(tr) // 100), feature_fraction=.5, bagging_fraction=.6, bagging_freq=1, lambda_l2=5, verbose=-1, num_threads=1, seed=114, deterministic=True), lgb.Dataset(tr[FA].values, tr[f"q{h}"].values), 250); return a, te.index.values, m.predict(te[FA].values)


def links(D, k, el=None):
    a = D.groupby("t")[k].rank(pct=True); b = D.groupby("t").y20.rank(pct=True); q = pd.DataFrame(dict(d=D.date, a=a - .5, b=b - .5)).dropna(); q = q.assign(ab=q.a * q.b, aa=q.a ** 2, bb=q.b ** 2).groupby("d")[["ab", "aa", "bb"]].sum(); return q.ab / np.sqrt(q.aa * q.bb)


if __name__ == "__main__":
    t0 = time.time(); Z = L.panel(); el = L.usable(Z); F = facts(Z, el); _D, FA, FR = table(Z, el, F); _X = Z["P"].index.values; print(len(_D), "rows,", len(F), "indicators", f"{time.time()-t0:.0f}s", flush=True); last = _D.date.dt.year.max() if hasattr(_D.date, "dt") else 2019; jobs = [(Y, h, k) for Y in range(2005, last + 1) for h in HZ for k in ("line", "tree")]
    for h in HZ:
        for k in ("line", "tree"): _D[f"{k}{h}"] = np.nan
    with ProcessPoolExecutor(4) as ex:
        for (Y, h, k), i, p in ex.map(fit, jobs[::-1]): _D.loc[i, f"{k}{h}"] = p
    for k in ("line", "tree"): _D[k] = _D.groupby("t")[[f"{k}{h}" for h in HZ]].rank(pct=True).mean(axis=1).where(_D[f"{k}20"].notna())
    _D["both"] = (_D.groupby("t").line.rank(pct=True) + _D.groupby("t").tree.rank(pct=True)) / 2; _D["simple"] = -_D["gapz60"]; Q = _D[_D.date >= "2005-01-01"]; pickle.dump(dict(score={k: _D.pivot(index="date", columns="sym", values=k).reindex(index=Z["P"].index, columns=Z["P"].columns).astype("float32") for k in ("line", "tree", "both", "simple")}), open(os.path.join(L.BASE, "r114", f"score_{TAG}.pkl"), "wb")); print(f"models done {time.time()-t0:.0f}s", flush=True)
    for k in ("simple", "line", "tree", "both"):
        s = links(Q, k); r = Q.groupby("t")[k].rank(pct=True); pe = Q.groupby("t").y20.transform("mean"); o = f"{k:7s}"
        for n, a, b in E:
            m = (Q.date >= a) & (Q.date <= b); o += f" | {n} link {s.loc[a:b].mean():+.3f}, 20 sessions above peers: best tenth {100*(Q.y20-pe)[m & (r > .9)].mean():+.2f}%, best twentieth {100*(Q.y20-pe)[m & (r > .95)].mean():+.2f}%, worst tenth {100*(Q.y20-pe)[m & (r <= .1)].mean():+.2f}%"
        print(o)
    print(f"{time.time()-t0:.0f}s")
