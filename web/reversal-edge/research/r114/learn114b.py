"""Round 114, score version 2: the 51 indicators of version 1 plus look-alike funds, payment cuts, tax-season pressure, night against day, the pull back to normal.
python3 learn114b.py [shuffle|transfer|importance]   (design years unless R114_OPEN=1)"""
import lib114 as L, learn114 as T4, numpy as np, pandas as pd, pickle, os, sys, time, lightgbm as lgb
from concurrent.futures import ProcessPoolExecutor
HZ = T4.HZ; TAG = T4.TAG


def neighbours(Z, el, k=10, n=250):
    """each month: the k funds whose worth moved most alike over the last n sessions (known then); returns their average gap, day by day until the next month."""
    G = Z["G"].ffill(limit=5); r = np.log(Z["N"].ffill(limit=5)).diff().clip(-.1, .1); R = r.values; g = G.values; T, N = g.shape; out = np.full((T, N), np.nan); mo = pd.Series(Z["P"].index.year * 12 + Z["P"].index.month); st = np.flatnonzero(mo.diff().fillna(0).values > 0); E = el.values; near = np.full((T, N), np.nan)
    for a, b in zip(st, list(st[1:]) + [T]):
        if a < n: continue
        X = R[a - n:a]; ok = (np.isfinite(X).mean(0) > .9) & E[max(0, a - 20):a].any(0); j = np.flatnonzero(ok)
        if len(j) < k + 5: continue
        q = np.nan_to_num(X[:, j]); q = q - q.mean(0); q = q / (np.sqrt((q ** 2).sum(0)) + 1e-12); C = q.T @ q; np.fill_diagonal(C, -9); top = np.argsort(-C, axis=1)[:, :k]
        for z, jj in enumerate(j): out[a:b, jj] = np.nanmean(g[a:b][:, j[top[z]]], axis=1); near[a:b, jj] = C[z, top[z]].mean()
    return pd.DataFrame(out, G.index, G.columns), pd.DataFrame(near, G.index, G.columns)


def facts(Z, el):
    F = T4.facts(Z, el); P, G, A, O, N = (Z[k] for k in ("P", "G", "A", "O", "N")); g = G.ffill(limit=5); lp = np.log(A.ffill(limit=5)); rp = lp.diff().clip(-.3, .3); vp = rp.rolling(60, min_periods=40).std().clip(lower=.001); ln = np.log(N.ffill(limit=5))
    m, near = neighbours(Z, el); s = g - m; F["nb_gap"] = s; F["nb_z60"] = L.gapz(s, 60); F["nb_z250"] = L.gapz(s, 250); F["nb_near"] = near
    for n in (1, 5, 20): F[f"nb_ch{n}"] = s - s.shift(n)
    d = (np.log(A).diff() - np.log(P).diff()).clip(0, .2); pay = d.where(d > .0005); last, prev, six = {}, {}, {}
    for c in pay.columns: q = pay[c].dropna(); last[c] = q; prev[c] = q.shift(1); six[c] = q.shift(1).rolling(6, min_periods=3).median()
    al = lambda x: pd.DataFrame({c: x[c].reindex(pay.index).ffill(limit=130) for c in pay.columns}); la = al(last); F["paycut"] = np.log(la / al(prev)).clip(-1, 1); F["paytrend"] = np.log(la / al(six)).clip(-1, 1)
    y = pd.Series(lp.index.year, lp.index); base = lp.groupby(y.values).transform("first"); F["ytd"] = (lp - base) / vp; late = pd.Series((lp.index.month >= 10).astype(float), lp.index); F["taxsell"] = F["ytd"].mul(late, axis=0); jan = pd.Series((lp.index.month <= 1).astype(float), lp.index); prevy = (base - base.groupby(y.values).transform("first").shift(252)); F["taxback"] = ((lp - lp.shift(252)) / vp).mul(jan, axis=0); F["high250"] = (lp - lp.rolling(250, min_periods=200).max()) / vp
    ni = np.log(O / A.shift()).clip(-.2, .2); da = np.log(A / O).clip(-.2, .2)
    for n in (5, 20): F[f"night{n}"] = ni.rolling(n, min_periods=int(.8 * n)).sum() / (vp * np.sqrt(n)); F[f"day{n}"] = da.rolling(n, min_periods=int(.8 * n)).sum() / (vp * np.sqrt(n))
    phi = (1 + F["halflife"]).clip(0, 1); F["pull"] = (1 - phi ** 20) * (g.rolling(250, min_periods=200).mean() - g) / vp; F["gapvol"] = np.log(g.diff().rolling(60, min_periods=40).std().clip(lower=.0003)); F["lag1"] = (ln.diff() - rp) / vp; F["lag3"] = ((ln - ln.shift(3)) - (lp - lp.shift(3))) / vp; F["skew60"] = rp.rolling(60, min_periods=40).skew(); return F


def run(D, FA, FR, X, hz=HZ, kinds=("line", "tree"), years=None):
    T4._D, T4._X, T4.FA, T4.FR = D, X, FA, FR; last = pd.DatetimeIndex(D.date).year.max(); jobs = [(Y, h, k) for Y in (years or range(2005, last + 1)) for h in hz for k in kinds]; P = {f"{k}{h}": np.full(len(D), np.nan) for h in hz for k in kinds}
    with ProcessPoolExecutor(4) as ex:
        for (Y, h, k), i, p in ex.map(T4.fit, jobs[::-1]): P[f"{k}{h}"][i] = p
    for c, v in P.items(): D[c] = v
    for k in kinds: D[k] = D.groupby("t")[[f"{k}{h}" for h in hz]].rank(pct=True).mean(axis=1).where(D[f"{k}{hz[-1]}"].notna())
    if len(kinds) == 2: D["both"] = (D.groupby("t").line.rank(pct=True) + D.groupby("t").tree.rank(pct=True)) / 2
    return D


def report(D, cols, E=T4.E):
    Q = D[D.date >= "2005-01-01"]; pe = Q.groupby("t").y20.transform("mean")
    for k in cols:
        s = T4.links(Q, k); r = Q.groupby("t")[k].rank(pct=True); print(f"{k:7s}" + "".join(f" | {n} link {s.loc[a:b].mean():+.3f}, best tenth {100*(Q.y20-pe)[(Q.date >= a) & (Q.date <= b) & (r > .9)].mean():+.2f}%, best twentieth {100*(Q.y20-pe)[(Q.date >= a) & (Q.date <= b) & (r > .95)].mean():+.2f}%, worst tenth {100*(Q.y20-pe)[(Q.date >= a) & (Q.date <= b) & (r <= .1)].mean():+.2f}%" for n, a, b in E), flush=True)


if __name__ == "__main__":
    t0 = time.time(); arg = sys.argv[1] if len(sys.argv) > 1 else ""; Z = L.panel(); el = L.usable(Z); F = facts(Z, el) if arg != "shuffle" else T4.facts(Z, el); D, FA, FR = T4.table(Z, el, F); X = Z["P"].index.values; print(len(D), "rows,", len(F), "indicators", f"{time.time()-t0:.0f}s", flush=True)
    if arg == "shuffle":
        g = np.random.default_rng(114); D["_k"] = g.random(len(D))
        for h in HZ: D[f"q{h}"] = D.sort_values(["t", "_k"])[f"q{h}"].values if False else D.groupby("t")[f"q{h}"].transform(lambda s: g.permutation(s.values))
        run(D, FA, FR, X, hz=(10, 20)); print("trained on shuffled results (must be about zero):"); report(D, ("line", "tree", "both")); sys.exit()
    run(D, FA, FR, X); report(D, ("line", "tree", "both")); pickle.dump(dict(score={k: D.pivot(index="date", columns="sym", values=k).reindex(index=Z["P"].index, columns=Z["P"].columns).astype("float32") for k in ("line", "tree", "both")}), open(os.path.join(L.BASE, "r114", f"score2_{TAG}.pkl"), "wb")); print(f"{time.time()-t0:.0f}s")
