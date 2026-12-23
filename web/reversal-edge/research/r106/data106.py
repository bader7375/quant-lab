"""Round 106 data on the cleaned Tadawul library (2001-2019, price only): the ranker's 42 price features, forward targets and the
market weather, all known at the close of day t. Nothing after END is read (END = 2019-12-31: 2020-26 stays closed in the design work).
The 42 features are the ones ranker C uses (r27/ds27.py, the "base" list), rebuilt here line by line on the library panel.
  python data106.py   -> <work>/r106/{panel.pkl, ds.parquet, feats.json}"""
import os, sys, json, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../tadawul"))
END = "2019-12-31"; OUT = os.path.join(os.environ.get("RE_WORK", "."), "r106"); HZ = (5, 10, 20, 60)


def rsi(x, n):
    d = x.diff(); up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)


def base_features(O, H, L, C, V, VAL):
    """the 42 features of ranker C (dates x stocks tables), from prices up to each close."""
    cc = np.log(C).diff(); bad = cc.abs() > np.log(1.25)
    gap = np.log(O / C.shift()); gap[gap.abs() > np.log(1.12)] = np.nan
    oc = np.log(C / O); oc[oc.abs() > np.log(1.25)] = np.nan; cc[bad] = np.nan
    F = {}
    for n in (1, 2, 5, 10, 20, 60, 120): F[f"r{n}"] = cc.rolling(n, min_periods=max(1, int(n * .8))).sum()
    F["mom12_1"] = cc.shift(21).rolling(230, min_periods=180).sum()
    for n in (5, 20):
        F[f"ovn{n}"] = gap.rolling(n, min_periods=int(n * .8)).sum(); F[f"intra{n}"] = oc.rolling(n, min_periods=int(n * .8)).sum()
    F["vol20"] = cc.rolling(20, min_periods=15).std(); F["vol60"] = cc.rolling(60, min_periods=45).std(); F["volratio"] = F["vol20"] / F["vol60"]
    F["max20"] = cc.rolling(20, min_periods=15).max(); F["min20"] = cc.rolling(20, min_periods=15).min(); F["skew60"] = cc.rolling(60, min_periods=45).skew()
    F["rsi2"] = rsi(C, 2); F["rsi14"] = rsi(C, 14)
    m20, s20 = C.rolling(20).mean(), C.rolling(20).std(); F["bbpb"] = (C - (m20 - 2 * s20)) / (4 * s20)
    for n in (20, 50, 200): F[f"dma{n}"] = np.log(C / C.rolling(n, min_periods=int(n * .8)).mean())
    F["hi52"] = np.log(C / C.rolling(250, min_periods=200).max()); F["lo52"] = np.log(C / C.rolling(250, min_periods=200).min())
    F["vratio5"] = np.log(V.rolling(5, min_periods=3).mean() / V.rolling(60, min_periods=40).mean())
    F["vratio1"] = np.log(V / V.rolling(20, min_periods=15).mean())
    F["size"] = np.log(VAL.rolling(60, min_periods=20).median()); F["amihud"] = np.log((cc.abs() / VAL).rolling(60, min_periods=40).mean() + 1e-15)
    F["range20"] = (np.log(H / L)).rolling(20, min_periods=15).mean()
    F["clv"] = ((C - L) / (H - L)).where(H > L); F["clv5"] = F["clv"].rolling(5, min_periods=3).mean()
    F["gap_t"] = gap; F["oc_t"] = oc
    F["limup20"] = (cc > np.log(1.09)).astype(float).where(cc.notna()).rolling(20, min_periods=15).sum()
    F["limdn20"] = (cc < np.log(0.91)).astype(float).where(cc.notna()).rolling(20, min_periods=15).sum()
    F["age"] = np.log1p(C.notna().cumsum()); grp = pd.Series({s: s[:2] for s in C.columns})
    for n in (5, 20):
        g = F[f"r{n}"].T.groupby(grp).transform("median").T; F[f"grp_r{n}"] = g; F[f"rel_grp_r{n}"] = F[f"r{n}"] - g
    return F, cc


def dataset(P, minval=1e6, extra=None):
    """long table (date, sym, 42 features as daily percentile ranks, targets q5..q60 as daily ranks, val)."""
    O, H, L, C, V, VAL = (P[k] for k in ("O", "H", "L", "C", "V", "VAL")); O = O.fillna(C)
    F, cc = base_features(O, H, L, C, V, VAL)
    if extra: F.update(extra)
    elig = C.notna() & (C.notna().cumsum() >= 120) & (VAL.rolling(60, min_periods=20).median() >= minval)
    Of = O.where(C.notna()); T = {f"y{h}": np.log(Of.shift(-(h + 1)) / Of.shift(-1)) for h in HZ}
    ei, ej = np.where(elig.values); D = pd.DataFrame({"date": C.index.values[ei], "sym": np.asarray(C.columns)[ej]})
    for k, v in F.items(): D[k] = v.reindex(columns=C.columns).values[ei, ej].astype("float32")
    for k, v in T.items(): D[k] = v.values[ei, ej].astype("float32")
    D["val"] = VAL.rolling(60, min_periods=20).median().values[ei, ej]
    g = D.groupby("date"); feats = list(F)
    D[feats] = (g[feats].rank(pct=True) - .5).astype("float32")
    for h in HZ: D[f"q{h}"] = (g[f"y{h}"].rank(pct=True) - .5).astype("float32"); D[f"x{h}"] = (D[f"y{h}"] - g[f"y{h}"].transform("mean")).astype("float32")
    return D, feats


if __name__ == "__main__":
    import time, library as LB; t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    P = LB.panel(start="2001-01-01", end=END); pickle.dump(P, open(f"{OUT}/panel.pkl", "wb"))
    D, feats = dataset(P); D.to_parquet(f"{OUT}/ds.parquet"); json.dump(feats, open(f"{OUT}/feats.json", "w"))
    n = D.groupby("date").size()
    print(len(feats), "features,", len(D), "rows,", D.date.min().date(), "..", D.date.max().date(), "| stocks a day by year:",
          n.groupby(n.index.year).median().astype(int).to_dict(), f"| {time.time() - t0:.0f}s")
