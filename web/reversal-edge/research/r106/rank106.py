"""Round 106: ranker C's recipe (r27/wfC.py: LightGBM on the 42 features, 5/10/20/60-session rank targets, refit every quarter, purged by
horizon + 2 sessions, trained on every 2nd day, daily ranks averaged) run walk-forward on the library.
  long:  trained on everything since 2002 (a history ranker C never had); predictions 2004-2019
  short: trained since 2011 only, like ranker C today; predictions 2013-2019
usage: python rank106.py long|short            -> <work>/r106/rank_<name>.parquet (date, sym, p5, p10, p20, p60, pred)"""
import os, sys, json, time, numpy as np, pandas as pd, lightgbm as lgb, warnings; warnings.filterwarnings("ignore")
from concurrent.futures import ProcessPoolExecutor
OUT = os.path.join(os.environ.get("RE_WORK", "."), "r106"); HZ = (5, 10, 20, 60)
LGB = dict(n_estimators=400, learning_rate=0.03, num_leaves=31, min_child_samples=1000, subsample=0.7, subsample_freq=1, colsample_bytree=0.7, reg_lambda=5, verbose=-1, n_jobs=1)
VAR = {"long": ("2002-01-01", "2004-01-01"), "short": ("2011-01-01", "2013-01-01")}
_D = None


def _load():
    global _D
    if _D is None:
        _D = pd.read_parquet(f"{OUT}/ds.parquet"); _D["day"] = np.searchsorted(np.sort(_D.date.unique()), _D.date.values)
    return _D


def fit(a):
    name, q, h = a; D = _load(); FE = json.load(open(f"{OUT}/feats.json")); t0, _ = VAR[name]
    a_, b_ = pd.Timestamp(q), pd.Timestamp(q) + pd.offsets.QuarterEnd(0); dates = np.sort(D.date.unique())
    cut = dates[dates < np.datetime64(a_)][-(h + 2)]; te = D[(D.date >= a_) & (D.date <= b_)]
    tr = D[(D.date >= t0) & (D.date <= cut) & D[f"q{h}"].notna() & (D.day % 2 == 0)]
    mcs = 1000 if len(tr) > 60000 else max(100, len(tr) // 60)          # the first years have few rows: smaller leaves are allowed there
    m = lgb.LGBMRegressor(**{**LGB, "min_child_samples": mcs}).fit(tr[FE], tr[f"q{h}"])
    return h, pd.DataFrame({"date": te.date.values, "sym": te.sym.values, "p": m.predict(te[FE])}), len(tr)


def run(name, workers=4):
    t = time.time(); qs = pd.date_range(VAR[name][1], "2019-10-01", freq="QS"); jobs = [(name, str(q.date()), h) for q in qs for h in HZ][::-1]
    with ProcessPoolExecutor(workers) as ex: R = list(ex.map(fit, jobs, chunksize=2))
    X = None
    for h in HZ:
        p = pd.concat([r for hh, r, _ in R if hh == h]).rename(columns={"p": f"p{h}"}); X = p if X is None else X.merge(p, on=["date", "sym"])
    X["pred"] = X.groupby("date")[[f"p{h}" for h in HZ]].rank(pct=True).mean(1); X = X.sort_values(["date", "sym"]); X.to_parquet(f"{OUT}/rank_{name}.parquet")
    print(name, len(X), "rows", X.date.min().date(), X.date.max().date(), len(jobs), "fits", f"{time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "time":
        t = time.time(); r = fit(("long", "2019-10-01", 20)); print("one full-size fit, one thread:", f"{time.time() - t:.1f}s", r[2], "rows")
    else: run(sys.argv[1])
