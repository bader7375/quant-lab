"""Round 128, step 2: a learned payout score.  Taught by the payouts of 20 other countries (none Saudi, none Gulf), known results only, again every January; judged on Saudi 2013-19.
python3 learn128.py            the design years          R128_OPEN=1 python3 learn128.py exam   (only if step 2 holds)"""
import os, glob, sys, pickle, numpy as np, pandas as pd, lightgbm as lgb, lib128 as L
from sklearn.linear_model import Ridge
FE = ["y", "yrel", "grow", "before", "r5", "r20", "r60", "r250", "vol", "z100", "high", "liq", "m20", "m60", "month", "wday", "surge", "crowd"]
SKIP = ("kuwait", "qatar", "dubai")


def country(c):
    D = {}; E = []
    for f in sorted(glob.glob(f"{L.TOP}/world/{c}/*.csv")):
        s = os.path.basename(f)[:-4]; d = pd.read_csv(f, index_col=0, parse_dates=True); d = d[~d.index.duplicated(keep="last")].sort_index().loc[:L.END]; d = d[(d.close > 0) & (d.adjclose > 0)]
        if len(d) < 300: continue
        k = d.adjclose / d.close; d["c"] = d.adjclose; d["o"] = d.open.where(d.open > 0, d.close) * k; d["val"] = d.volume * d.close; D[s] = d; j = np.log(k).diff(); e = j[(j > .0015) & (j < .25)]; e = e[(e < .1054) | (-np.log(d.close).diff()[e.index] >= .5 * e)]; E += [(s, t, float(d.close.shift(1)[t] * (1 - np.exp(-v)))) for t, v in e.items()]
    return L.pack(D, E, 0.) if len(D) >= 5 else None


def facts(P, E, k):
    """what is known at the close before the purchase (the evening of D-k-1)"""
    C, d = P["C"], P["d"]; n = C.shape[0]; lc = np.log(C); cum = P["cum"][:n]; ret = np.vstack([np.full(C.shape[1], np.nan), np.diff(lc, axis=0)]); R = pd.DataFrame(ret); vol = R.rolling(60, min_periods=40).std().values; CC = pd.DataFrame(C); z = ((CC - CC.rolling(100, min_periods=60).mean()) / CC.rolling(100, min_periods=60).std()).values
    hi = (CC / CC.rolling(250, min_periods=120).max() - 1).values; VAL = pd.DataFrame(P["val"]); liq = VAL.where(pd.DataFrame(P["el"])).rank(axis=1, pct=True).values; o = []; cal = np.sort(E.i.values)
    for s, g in E.groupby("s"):
        ds, dv, yy = g.date.values, g["div"].values, g.y.values
        for q, x in enumerate(g.itertuples()):
            t = x.i - k - 1; j = x.j
            if t < 260: o.append((x.Index,) + (np.nan,) * len(FE)); continue
            past = (ds < ds[q]) & (ds >= ds[q] - np.timedelta64(1100, "D")); yo = np.nanmean(yy[past]) if past.any() else np.nan; a = np.abs((ds[q] - ds) / np.timedelta64(1, "D") - 364) <= 60; lg = lambda h: lc[t, j] - lc[t - h, j] - (cum[t] - cum[t - h])
            o.append((x.Index, x.y, x.y / yo if yo and yo > 0 else np.nan, np.log(dv[q] / dv[a][-1]) if a.any() else np.nan, x.before, lg(5), lg(20), lg(60), lg(250), vol[t, j], z[t, j], hi[t, j], liq[t, j], cum[t] - cum[t - 20], cum[t] - cum[t - 60], x.date.month, x.date.dayofweek, np.nan, int(np.searchsorted(cal, x.i + 5, side="right") - np.searchsorted(cal, x.i - 5))))
    F = pd.DataFrame(o, columns=["ix"] + FE).set_index("ix"); return F


def surge(P, D):
    return None


def table(P, k, cost=0.):
    E = L.events(P, (1, 1), (12, 31)); T = L.trade(P, E, k, 0, cost=cost); F = facts(P, E, k); T = T.join(F.drop(columns=["y", "before"])); T["n1"] = T.before <= 1; T["yr"] = T.date.dt.year; return T


def world(k):
    p = f"{L.TOP}/r128_world_{k}{'_open' if L.OPEN else ''}.pkl"
    if os.path.exists(p): return pd.read_pickle(p)
    o = []
    for c in sorted(os.listdir(f"{L.TOP}/world")):
        if c in SKIP or not os.path.isdir(f"{L.TOP}/world/{c}"): continue
        P = country(c)
        if P is None: continue
        T = table(P, k); T["c"] = c; o.append(T)
    W = pd.concat(o, ignore_index=True); W.to_pickle(p); return W


def fit(W, year, k):
    """trees and a straight line, both taught by the place of a payout's gain among the payouts of the same country and year; results known before 1 January only"""
    A = W[(W.buy < pd.Timestamp(f"{year}-01-01") - pd.Timedelta(days=20)) & W.x.notna() & W.r20.notna()].copy(); A["q"] = A.groupby(["c", "yr"]).x.rank(pct=True) - .5; X = A[FE2]; mu, sd = X.mean(), X.std().replace(0, 1); lo, hi = X.quantile(.01), X.quantile(.99)
    t = lgb.LGBMRegressor(n_estimators=200, learning_rate=.03, num_leaves=8, min_child_samples=max(100, len(A) // 60), subsample=.7, subsample_freq=1, colsample_bytree=.6, reg_lambda=10, verbose=-1, random_state=1, n_jobs=3).fit(X, A.q); l = Ridge(alpha=len(A) * .05).fit(((X.clip(lo, hi, axis=1) - mu) / sd).fillna(0), A.q)
    return lambda Z: (pd.Series(t.predict(Z[FE2]), Z.index), pd.Series(l.predict(((Z[FE2].clip(lo, hi, axis=1) - mu) / sd).fillna(0)), Z.index), len(A))
FE2 = [f for f in FE if f != "surge"]


if __name__ == "__main__":
    assert not L.OPEN or sys.argv[1:] == ["exam"]; rules = (("assembly", 7, .02), ("board", 2, 0.)); S = L.saudi()
    for kind, k, y in rules:
        W = world(k); print(f"\n=== {kind}: bought D-{k}, sold at the open of D ===\nthe same trade in 20 other countries (before costs, over the own market; payouts of 2% or more, at most one other payout in the 330 days before):" if kind == "assembly" else f"\n=== {kind}: bought D-{k}, sold at the open of D ===\nthe same trade in 20 other countries (before costs, over the own market; all payouts):")
        B = W[W.n1 & (W.y >= .02)] if kind == "assembly" else W; print("   " + "  ".join(f"{c} {100*g.x.mean():+.2f} ({len(g)})" for c, g in B.groupby("c"))); print(f"   all together {100*B.x.mean():+.2f}%, t {L.tw(B):.1f}, n {len(B)}; up to 2012 {100*B[B.yr<=2012].x.mean():+.2f}%, 2013-19 {100*B[(B.yr>2012)&(B.yr<2020)].x.mean():+.2f}%")
        T = table(S, k); T = T[(T.yr >= 2013) & (T.yr <= 2019)]; E = L.events(S); kd = E.set_index(["s", "date"]).kind; T["kind"] = [kd.get((a, b)) for a, b in zip(T.s, T.date)]; T = T[(T.kind == kind) & (T.y >= y)].copy(); T["net"] = T.x - L.COST; out = []
        for yy, g in T.groupby("yr"): a, b, n = fit(W, yy, k)(g); out.append(pd.DataFrame({"tree": a, "line": b, "n": n}))
        Q = T.join(pd.concat(out)); Q["mix"] = Q.tree.rank(pct=True) + Q.line.rank(pct=True); print(f"Saudi 2013-19: plain rule {100*Q.net.mean():+.2f}% after costs over the market, {len(Q)} trades; taught by {int(Q.n.min())} to {int(Q.n.max())} payouts of other countries")
        for m in ("tree", "line", "mix"):
            med = Q.groupby("yr")[m].transform("median"); hiq = Q[Q[m] >= med]; loq = Q[Q[m] < med]; print(f"   {m:5s} better half {100*hiq.net.mean():+.2f}% (t {L.tw(hiq.assign(x=hiq.net)):.1f}), other half {100*loq.net.mean():+.2f}% | place link {Q[m].corr(Q.x, method='spearman'):+.3f} | better half 2013-16 {100*hiq[hiq.yr<2017].net.mean():+.2f}%, 2017-19 {100*hiq[hiq.yr>=2017].net.mean():+.2f}% -> {'HOLDS' if hiq.net.mean() - Q.net.mean() >= .003 else 'does not hold'} (needs +0.30 points more than the plain rule: {100*(hiq.net.mean()-Q.net.mean()):+.2f})")
