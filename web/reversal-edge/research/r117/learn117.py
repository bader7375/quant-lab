"""Round 117: the learned twins score. 45 facts for every paper and day, two models (trees, straight line), retrained each January on the past only (recipe of round 114).
python3 learn117.py  -> <work>/../r117/score_<design|open>.pkl, rank links, and the account of the simple rule"""
import lib117 as L, numpy as np, pandas as pd, pickle, os, sys, time, lightgbm as lgb, warnings; warnings.filterwarnings("ignore")
from concurrent.futures import ProcessPoolExecutor
HZ = (5, 10, 20, 40); TAG = "open" if L.OPEN else "design"; E = [("12-15", "2012-01-01", "2015-12-31"), ("16-19", "2016-01-01", "2019-12-31")] + ([("20-26", "2020-01-01", "2026-12-23"), ("23-26", "2023-01-01", "2026-12-23")] if L.OPEN else [])
SAMEALL = ("us60", "us5", "usvol", "bond5", "bond20", "all5", "all20", "allvol", "tomonthend", "month", "quarter")


def facts(Z, el, al):
    P, A, V, H, Lo, X = (Z[k] for k in ("P", "A", "V", "H", "L", "X")); lp = np.log(A.ffill(limit=5)); r = lp.diff().clip(-.3, .3); F = {}; dn, dt, da = L.others(Z, el, al, r); wide = lambda s: pd.DataFrame(np.repeat(np.asarray(s, float)[:, None], P.shape[1], 1), P.index, P.columns)
    for nm, q in (("nb", r - dn), ("tw", r - dt), ("all", r - da), ("own", r)):
        s = q.rolling(120, min_periods=60).std().clip(lower=.0007)
        for n in (3, 5, 10, 20, 60, 120): F[f"{nm}{n}"] = q.rolling(n, min_periods=int(np.ceil(.6 * n))).sum() / (s * np.sqrt(n))
    cum = (r - dn).fillna(0).cumsum(); F["nbz60"] = (cum - cum.rolling(60, min_periods=40).mean()) / cum.rolling(60, min_periods=40).std().clip(lower=.001); F["nbz250"] = (cum - cum.rolling(250, min_periods=120).mean()) / cum.rolling(250, min_periods=120).std().clip(lower=.001)
    par = P / P.rolling(1500, min_periods=60).median().where(lambda m: (m < 15) | (m > 60)).fillna(25.); F["par"] = par; yl = X.rolling(250, min_periods=100).sum(); F["yield"] = yl; F["yield_nb"] = yl - L.others(Z, el, al, yl.where(el))[0]; c = np.full(P.shape[1], 130.); v = (X > 0).values; o = np.full(P.shape, np.nan)
    for t in range(len(v)): c = np.where(v[t], 0, np.minimum(c + 1, 130)); o[t] = c
    F["sincepay"] = pd.DataFrame(o, P.index, P.columns); vol = r.rolling(60, min_periods=40).std().clip(lower=.0007); F["vol"] = np.log(vol); F["volnb"] = np.log(vol) - L.others(Z, el, al, np.log(vol).where(el))[0]; F["volch"] = np.log(r.rolling(10, min_periods=7).std().clip(lower=.0005) / vol); F["money"] = np.log(V.fillna(0).rolling(60, min_periods=40).median() + 1); F["shock"] = np.log((V.fillna(0).rolling(5).mean() + 1e3) / (V.fillna(0).rolling(60, min_periods=40).mean() + 1e3)); F["place"] = ((P - Lo) / (H - Lo)).where(H > Lo).rolling(5, min_periods=2).mean(); F["range"] = np.log((H / Lo).rolling(10, min_periods=7).mean()) / vol
    F["high"] = (lp - lp.rolling(250, min_periods=100).max()) / vol; F["age"] = np.log(P.notna().cumsum().clip(lower=1)); m = np.log(Z["spy"]).diff(); sd = m.rolling(60, min_periods=40).std(); F["us60"] = wide(m.rolling(60, min_periods=48).sum() / (sd.shift(60) * np.sqrt(60))); F["us5"] = wide(m.rolling(5).sum() / (sd.shift(5) * np.sqrt(5))); F["usvol"] = wide(np.log(sd))
    b = np.log(pd.read_csv(os.path.join(L.BASE, "r113", "funds", "etf", "TLT.csv"), index_col=0, parse_dates=True).adjclose.loc[:L.last()].reindex(P.index).ffill()).diff(); F["bond5"] = wide(b.rolling(5).sum()); F["bond20"] = wide(b.rolling(20).sum()); g = r.where(el).median(axis=1).fillna(0); F["all5"] = wide(g.rolling(5).sum()); F["all20"] = wide(g.rolling(20).sum()); F["allvol"] = wide(np.log(g.rolling(20).std().clip(lower=1e-4)))
    me = pd.Series(P.index, P.index); F["tomonthend"] = wide(np.busday_count(P.index.values.astype("datetime64[D]"), (P.index + pd.offsets.MonthEnd(0) + pd.Timedelta(days=1)).values.astype("datetime64[D]")) * 1.); F["month"] = wide(P.index.month); F["quarter"] = wide(P.index.month % 3); return F


def table(Z, el, F):
    O = Z["O"]; ei, ej = np.where(el.values); D = pd.DataFrame({"date": Z["P"].index.values[ei], "sym": np.asarray(Z["P"].columns)[ej], "t": ei})
    for k, v in F.items(): D[k] = v.values[ei, ej].astype("float32")
    g = D.groupby("t"); own = [k for k in F if k not in SAMEALL]; R = g[own].rank(pct=True).astype("float32") - .5; R.columns = ["r_" + c for c in own]; D = pd.concat([D, R], axis=1)
    for h in HZ: y = (O.shift(-1 - h) / O.shift(-1) - 1); y = y.where(y.abs() < .8).values[ei, ej]; D[f"y{h}"] = y.astype("float32"); D[f"q{h}"] = (D.groupby("t")[f"y{h}"].rank(pct=True) - .5).astype("float32")
    n = D.groupby("t").sym.transform("size"); return D[n >= 10].reset_index(drop=True), list(F) + list(R.columns), list(R.columns)


_D = _X = FA = FR = None
def fit(a):
    Y, h, kind = a; D = _D; cut = np.searchsorted(_X, np.datetime64(f"{Y}-01-01")) - (h + 2); tr = D[(D.t < cut) & (D.t % 2 == 0) & D[f"q{h}"].notna()]; te = D[(D.date >= f"{Y}-01-01") & (D.date <= f"{Y}-12-31")]
    if kind == "line": A = np.nan_to_num(tr[FR].values); w = np.linalg.solve(A.T @ A + 100 * np.eye(A.shape[1]), A.T @ tr[f"q{h}"].values); return a, te.index.values, np.nan_to_num(te[FR].values) @ w, w
    m = lgb.train(dict(objective="regression", learning_rate=.03, num_leaves=15, min_data_in_leaf=max(200, len(tr) // 100), feature_fraction=.5, bagging_fraction=.6, bagging_freq=1, lambda_l2=5, verbose=-1, num_threads=1, seed=117, deterministic=True), lgb.Dataset(tr[FA].values, tr[f"q{h}"].values), 250); return a, te.index.values, m.predict(te[FA].values), m.feature_importance("gain")


def scores(D, years):
    global _D; _D = D; jobs = [(Y, h, k) for Y in years for h in HZ for k in ("line", "tree")]; P = {f"{k}{h}": np.full(len(D), np.nan) for h in HZ for k in ("line", "tree")}; imp = 0
    with ProcessPoolExecutor(4) as ex:
        for (Y, h, k), i, p, w in ex.map(fit, jobs[::-1]): P[f"{k}{h}"][i] = p; imp = imp + w / w.sum() if k == "tree" and Y == max(years) else imp
    for c, v in P.items(): D[c] = v
    for k in ("line", "tree"): D[k] = D.groupby("t")[[f"{k}{h}" for h in HZ]].rank(pct=True).mean(axis=1).where(D[f"{k}20"].notna())
    D["both"] = (D.groupby("t").line.rank(pct=True) + D.groupby("t").tree.rank(pct=True)) / 2; D["simple"] = -D["nb20"]; return imp


def links(D, k): a = D.groupby("t")[k].rank(pct=True); b = D.groupby("t").y20.rank(pct=True); q = pd.DataFrame(dict(d=D.date, a=a - .5, b=b - .5)).dropna(); q = q.assign(ab=q.a * q.b, aa=q.a ** 2, bb=q.b ** 2).groupby("d")[["ab", "aa", "bb"]].sum(); return q.ab / np.sqrt(q.aa * q.bb)


def report(D):
    Q = D[D.date >= E[0][1]]; pe = Q.groupby("t").y20.transform("mean")
    for k in ("simple", "line", "tree", "both"): s = links(Q, k); r = Q.groupby("t")[k].rank(pct=True); print(f"{k:7s}" + "".join(f" | {n} link {s.loc[a:b].mean():+.3f}, best tenth {100*(Q.y20-pe)[(Q.date >= a) & (Q.date <= b) & (r > .9)].mean():+.2f}%, best fifth {100*(Q.y20-pe)[(Q.date >= a) & (Q.date <= b) & (r > .8)].mean():+.2f}%, worst tenth {100*(Q.y20-pe)[(Q.date >= a) & (Q.date <= b) & (r <= .1)].mean():+.2f}%" for n, a, b in E) + " | by year " + " ".join(f"{y}:{v:+.2f}" for y, v in s.groupby(s.index.year).mean().items()), flush=True)


if __name__ == "__main__":
    t0 = time.time(); Z = L.panel(); el = L.usable(Z); al = L.alike(Z); F = facts(Z, el, al); D, FA, FR = table(Z, el, F); _X = Z["P"].index.values; print(len(D), "rows,", len(F), "facts", f"{time.time()-t0:.0f}s", flush=True); imp = scores(D, range(2012, int(pd.DatetimeIndex(D.date).year.max()) + 1)); report(D)
    q = pd.Series(imp, FA); q = q.groupby([c[2:] if c.startswith("r_") else c for c in FA]).sum().sort_values(ascending=False); print("what the trees read in the last year: " + ", ".join(f"{k} {100*v/q.sum():.0f}%" for k, v in q.head(16).items()))
    pickle.dump(dict(score={k: D.pivot(index="date", columns="sym", values=k).reindex(index=Z["P"].index, columns=Z["P"].columns).astype("float32") for k in ("simple", "line", "tree", "both")}), open(os.path.join(L.DATA, f"score_{TAG}.pkl"), "wb")); print(f"{time.time()-t0:.0f}s")
