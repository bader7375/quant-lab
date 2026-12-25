"""Round 130: one row for every US share and month-end evening (fifth-last session), its 25 facts and what the next weeks brought.   python3 lib130.py   (up to January 2019)      R130_OPEN=1 python3 lib130.py   (all)"""
import os, sys, glob, time, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from concurrent.futures import ProcessPoolExecutor
WORK = os.environ["RE_WORK"].rstrip("/"); TOP = os.path.dirname(WORK); OPEN = os.environ.get("R130_OPEN") == "1"; END = "2026-12-23" if OPEN else "2019-02-28"; OUT = os.path.join(TOP, "r130"); TAG = "_open" if OPEN else ""
FE = ["r5", "r20", "r60", "r120", "r250", "r500", "hi", "lo", "under", "v20", "v60", "v250", "z20", "z100", "money", "surge20", "surge5", "down", "worst", "best", "lastjan", "beta", "m20", "m250", "many"]


def cal():
    """New York sessions, and for every month: the evening (fifth-last session), the purchase, the sale (first session after the end of the next month)"""
    d = pd.read_csv(f"{TOP}/r107/stocks/us/KO.csv", index_col=0, parse_dates=True).index; d = d[(d >= "1969-06-01") & (d <= END)]; m = d.to_period("M"); o = []
    for p in m.unique()[12:]:
        i = np.flatnonzero(m == p)
        if len(i) < 10: continue
        e = i[-5]; k = np.flatnonzero(m == p + 2)
        if len(k): o.append((p, e, e + 1, k[0]))
    return d, pd.DataFrame(o, columns=["m", "e", "buy", "sell"])


def one(f):
    d, M = cal(); s = os.path.basename(f)[:-4]; x = pd.read_csv(f, index_col=0, parse_dates=True); x = x[~x.index.duplicated(keep="last")].sort_index(); x = x[(x.close > 0) & (x.adjclose > 0)].reindex(d); own = x.close.notna()
    if own.sum() < 300: return None
    k = x.adjclose / x.close; C = x.adjclose.ffill(limit=5); O = (x.open.where(x.open > 0, x.close) * k); raw = x.close; val = (x.volume * x.close); r = np.log(C).diff(); lr = lambda n: np.log(C / C.shift(n)); y = np.arange(len(d)); age = own.cumsum(); big = (r.abs() > np.log(1.6)).rolling(250, min_periods=1).max().fillna(0)
    vv = val.fillna(0); wp = (C * vv).rolling(250, min_periods=200).sum() / vv.rolling(250, min_periods=200).sum(); R = lambda n: r.rolling(n, min_periods=int(.8 * n)); med = vv.rolling(60, min_periods=50).median(); m250 = vv.rolling(250, min_periods=200).mean()
    T = dict(r5=lr(5), r20=lr(20), r60=lr(60), r120=lr(120), r250=lr(250), r500=lr(500), hi=C / C.rolling(250, min_periods=200).max() - 1, lo=C / C.rolling(250, min_periods=200).min() - 1, under=C / wp - 1, v20=R(20).std(), v60=R(60).std(), v250=R(250).std(), z20=(C - C.rolling(20).mean()) / C.rolling(20).std(), z100=(C - C.rolling(100, min_periods=80).mean()) / C.rolling(100, min_periods=80).std(),
             money=np.log(med.where(med > 0)), surge20=np.log((vv.rolling(20).mean() + 1) / (m250 + 1)), surge5=np.log((vv.rolling(5).mean() + 1) / (m250 + 1)), down=(r < 0).astype(float).rolling(60).mean(), worst=R(60).min(), best=R(60).max())
    e = M.e.values; F = pd.DataFrame({a: b.values[e] for a, b in T.items()}).astype("float32"); F["m"] = M.m.astype(str).values; F["s"] = s; o = O.values; oo = pd.Series(o).bfill(limit=3).values; b, z = M.buy.values, M.sell.values
    F["ret"] = oo[z] / oo[b] - 1; F["late"] = oo[z] / oo[np.minimum(b + 1, len(d) - 1)] - 1; F["ok"] = (age.values[e] >= 250) & own.values[e] & (big.values[e] == 0); F["med"] = med.values[e]; F["e"] = e
    jump = (r.abs() > np.log(2.5)).cumsum().values; F.loc[jump[z] != jump[e], "ret"] = np.nan                                                          # a move of 150% in one day inside the weeks: a broken price, no trade
    prev = pd.Series(F.ret.values, F.m); F["lastjan"] = [prev.get(f"{int(q[:4]) - 1}-12", np.nan) for q in F.m]; return F[F.ok & F.ret.notna()]


if __name__ == "__main__":
    t0 = time.time(); os.makedirs(OUT, exist_ok=True); fs = {os.path.basename(f): f for q in ("us_more", "us") for f in sorted(glob.glob(f"{TOP}/r107/stocks/{q}/**/*.csv", recursive=True))}; print(len(fs), "files")
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 4))) as ex: D = pd.concat([x for x in ex.map(one, list(fs.values()), chunksize=20) if x is not None], ignore_index=True)
    yr = D.m.str[:4].astype(int); D["need"] = 2e6 * .95 ** (2026 - yr); D = D[D.med >= D.need].copy(); D["big"] = D.med >= 10 * D.need; g = D.groupby("m"); mk = g.r20.transform("mean"); D["m20"] = mk; D["m250"] = g.r250.transform("mean"); D["many"] = g.r250.transform(lambda q: (q < 0).mean()); D["beta"] = D.v250 / g.v250.transform("median"); D["avg"] = g.ret.transform("mean"); D["yr"] = D.m.str[:4].astype(int); D["mo"] = D.m.str[5:].astype(int); D.to_pickle(f"{OUT}/rows{TAG}.pkl")
    print(len(D), "rows,", D.s.nunique(), "shares,", D.m.nunique(), "evenings; shares on a December evening: " + ", ".join(f"{y} {len(q)} ({q.big.sum()} big)" for y, q in D[D.mo == 12].groupby("yr") if y % 6 == 0), f"| {time.time()-t0:.0f}s")
