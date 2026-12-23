"""Round 106, information only (PREREG.md, addendum): the Leaders' recipe in 24 other stock markets. No Saudi data is used anywhere here.
  python3 world106.py data   <folder of world.py> <folder of the US large caps>   tables per market  -> <work>/r106/world/<market>.*
  python3 world106.py fit                                                        one model per year and horizon, all markets together
  python3 world106.py report                                                     readings, rank links, the Leaders against random books
Needs RE_WORK. Prices: research/r72/world.py (today's large caps: levels are flattered, only comparisons inside a market count)."""
import os, sys, json, glob, time, numpy as np, pandas as pd, lightgbm as lgb, warnings; warnings.filterwarnings("ignore")
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("../r72", "../../fable", "."): sys.path.insert(0, os.path.join(HERE, _p))
import data106 as DA, rank106 as RK, sim106 as S, leaders as L, wpanel
from engine import Book
OUT = os.path.join(os.environ.get("RE_WORK", "."), "r106", "world"); HZ = DA.HZ; YEARS = range(2007, 2027); STEP = 10
ERAS = [("2007-12", "2007-01-01", "2012-12-31"), ("2013-19", "2013-01-01", "2019-12-31"), ("2020-26", "2020-01-01", "2026-12-31")]


def table(a):
    """one market: cleaned prices, the 42 features and four targets as daily percentile ranks inside the market."""
    mk, folder = a; P = wpanel.panel(folder)
    if P is None: return mk, None
    nm = {c: "00" + c for c in P["C"].columns}                                    # one group: no sector codes exist here, so the group features read the whole market
    Q = {k: P[k].rename(columns=nm).astype(float) for k in ("C", "O", "H", "L", "V")}; Q["VAL"] = Q["C"] * Q["V"]; el = P["elig"].rename(columns=nm)
    D, feats = DA.dataset(Q, minval=0.0); D = D.dropna(subset=["r20"]); day = np.searchsorted(Q["C"].index.values, D.date.values)
    keep = ["date", "sym"] + feats + [f"q{h}" for h in HZ] + ["y20"]; D = D[keep]; D.to_parquet(f"{OUT}/{mk}.all.parquet"); D[day % STEP == 0].to_parquet(f"{OUT}/{mk}.train.parquet")
    pd.to_pickle(dict(C=Q["C"], O=Q["O"], elig=el), f"{OUT}/{mk}.panel.pkl"); json.dump(feats, open(f"{OUT}/feats.json", "w"))
    return mk, (P["n"], int(el.sum(1).loc["2020":].median()), str(Q["C"].index[0].date()), len(D))


_T = None
def fit(a):
    y, h = a; FE = json.load(open(f"{OUT}/feats.json")); cut = pd.Timestamp(f"{y}-01-01") - pd.Timedelta(days=int((h + 2) * 7 / 5) + 10)
    tr = _T[(_T.date <= cut) & _T[f"q{h}"].notna()]; m = lgb.LGBMRegressor(**RK.LGB).fit(tr[FE], tr[f"q{h}"]); m.booster_.save_model(f"{OUT}/m_{y}_{h}.txt"); return y, h, len(tr)


def report(mk):
    FE = json.load(open(f"{OUT}/feats.json")); D = pd.read_parquet(f"{OUT}/{mk}.all.parquet"); D = D[D.date >= "2007-01-01"]; yr = D.date.dt.year.values
    for h in HZ:
        p = np.full(len(D), np.nan)
        for y in YEARS:
            i = np.where(yr == y)[0]
            if len(i): p[i] = lgb.Booster(model_file=f"{OUT}/m_{y}_{h}.txt").predict(D[FE].iloc[i], num_threads=1)
        D[f"p{h}"] = p
    D["pred"] = D.groupby("date")[[f"p{h}" for h in HZ]].rank(pct=True).mean(1); P = pd.read_pickle(f"{OUT}/{mk}.panel.pkl"); C = P["C"]
    B = Book(C=C, O=P["O"], elig=P["elig"], week="W-FRI"); B._fall = None; s = D.pivot(index="date", columns="sym", values="pred").reindex(index=B.dates, columns=B.cols).values
    calm = pd.Series(~L.out_days(B), index=B.dates); el = pd.DataFrame(B.EL, index=B.dates, columns=B.cols); E = D[el.stack().reindex(pd.MultiIndex.from_frame(D[["date", "sym"]])).fillna(False).values.astype(bool)]
    n = E.groupby("date").size(); E = E[E.date.isin(n[n >= 10].index)]; ic = E.groupby("date").apply(lambda g: g.pred.corr(g.y20, method="spearman")); o = dict(market=mk, days=int(len(ic)))
    for p, a, b in ERAS + [("2007-26", "2007-01-01", "2026-12-31")]:
        q = ic.loc[a:b]; o[p] = dict(ic=round(float(q.mean()), 4), ic_calm=round(float(q[calm.reindex(q.index).values].mean()), 4), days=int(len(q)))
    pos = pd.Series(1, index=range(B.T)).groupby(np.asarray(pd.PeriodIndex(B.dates, freq="W-SAT").astype(str))).cumcount().values; when = pos == 4      # the fifth session of a Sunday-Saturday week
    typ = int(el.sum(1).loc["2007":].replace(0, np.nan).median()); k = max(3, round(typ / 10)); go = lambda sc: L.run(B, [L.engine(B, score=sc, when=when, slots=k, w=1 / k)], start="2007-01-01")[0]
    real = go(s); idx = (1 + B.mret.where(calm.shift(1).fillna(False).astype(bool), 0).fillna(0)); rng = np.random.default_rng(1060); a_ = .97; R = []; o.update(places=k, stocks=typ)
    for _ in range(100):
        e = rng.standard_normal((B.T, B.N)); x = np.empty_like(e); x[0] = e[0]
        for t in range(1, B.T): x[t] = a_ * x[t - 1] + np.sqrt(1 - a_ * a_) * e[t]
        R.append(go(np.where(np.isfinite(s), x, np.nan)))
    for p, a, b in ERAS + [("2007-26", "2007-01-01", "2026-12-31")]:
        r = S.perf(real, a, b); g = np.array([S.perf(x, a, b)["g"] for x in R]); o[p].update(g=round(float(r["g"]), 4), dd=round(float(r["dd"]), 4), random=round(float(np.median(g)), 4), beats=round(float((g < r["g"]).mean()), 2))
    return o


if __name__ == "__main__":
    t0 = time.time(); os.makedirs(OUT, exist_ok=True); mode = sys.argv[1]
    if mode == "data":
        jobs = [(os.path.basename(d.rstrip("/")), d) for d in sorted(glob.glob(os.path.join(sys.argv[2], "*/")))] + [("us", sys.argv[3])]
        with ProcessPoolExecutor(int(os.environ.get("WORKERS", 4))) as ex:
            for mk, r in ex.map(table, jobs): print(f"{mk:12s}", "too few stocks" if r is None else f"{r[0]} stocks, {r[1]} usable in a normal session since 2020, from {r[2]}, {r[3]} rows", flush=True)
    if mode == "fit":
        _T = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"{OUT}/*.train.parquet"))], ignore_index=True); print(len(_T), "training rows from", len(glob.glob(f"{OUT}/*.train.parquet")), "markets", flush=True)
        jobs = [(y, h) for y in YEARS for h in HZ][::-1]
        with ProcessPoolExecutor(int(os.environ.get("WORKERS", 4))) as ex: n = [r for r in ex.map(fit, jobs)]
        print(len(n), "models, the last one on", max(x[2] for x in n), "rows")
    if mode == "report":
        mks = [os.path.basename(f)[:-10] for f in sorted(glob.glob(f"{OUT}/*.panel.pkl"))]
        with ProcessPoolExecutor(int(os.environ.get("WORKERS", 4))) as ex: res = list(ex.map(report, mks))
        ps = [e[0] for e in ERAS] + ["2007-26"]; print("market        " + " | ".join(f"{p}: link (calm), growth, random, beats" for p in ps))
        for o in sorted(res, key=lambda o: -o["2020-26"]["ic"]): print(f"{o['market']:12s}  " + " | ".join(f"{o[p]['ic']:+.3f} ({o[p]['ic_calm']:+.3f}) {100*o[p]['g']:+6.1f}% {100*o[p]['random']:+6.1f}% {100*o[p]['beats']:3.0f}%" for p in ps) + f" | {o['stocks']} stocks, {o['places']} places")
        n = len(res); sm = {p: dict(link_above_0=sum(o[p]["ic"] > 0 for o in res), calm_link_above_0=sum(o[p]["ic_calm"] > 0 for o in res), with_data=sum(o[p]["days"] > 0 for o in res), mean_link=round(float(np.nanmean([o[p]["ic"] for o in res])), 4), mean_calm_link=round(float(np.nanmean([o[p]["ic_calm"] for o in res])), 4),
                                    beats_middle_random=sum(o[p]["g"] > o[p]["random"] for o in res), mean_gain=round(float(np.mean([o[p]["g"] - o[p]["random"] for o in res])), 4)) for p in ps}
        for p in ps: print(p, sm[p], "of", n)
        w = sm["2020-26"]; ok = w["link_above_0"] >= 18 and w["beats_middle_random"] >= 17; print("works abroad (as written before the run):", "yes" if ok else "no"); json.dump(json.loads(json.dumps(dict(markets=res, summary=sm, count=n, works_abroad=bool(ok))), parse_constant=lambda _: None), open(os.path.join(OUT, "..", "r106_world.json"), "w"), indent=1)      # no data = null
    print(f"{time.time() - t0:.0f}s")
