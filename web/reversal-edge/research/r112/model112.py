"""Round 112, attempt 2 of 2 (PREREG.md): the stock model's own recipe, with and without nine more facts.
R112_OPEN=1 python3 model112.py data sa | us      the training tables        R112_OPEN=1 python3 model112.py fit sa | us      walk-forward predictions        R112_OPEN=1 python3 model112.py judge"""
import os, sys, json, pickle, time, numpy as np, pandas as pd, lightgbm as lgb, lib112 as L
from concurrent.futures import ProcessPoolExecutor
import data106 as DA, rank106 as RK
OUT = os.path.join(L.ROOT, "model"); HZ = DA.HZ; EXTRA = ["pays", "raised", "yield", "steady", "shares", "alike", "alike5", "family", "month"]; _D = None


def _ohlc(a):
    import world111 as W1; s, f = a; d = W1.read((s, f))[1].loc["1986-01-01":L.END]
    if len(d) < 60: return None
    k, _ = W1.CL.fix(d); return s, pd.DataFrame(dict(H=d.high * k, L=d.low * k, VAL=d.volume * d.close)).astype("float64")


def table_us():
    """r106's data106.dataset, line for line, but only for each week's 200 most traded shares (the full table would not fit in memory)."""
    import world111 as W1; B = L.load("us"); M = L.us(); C = M["C"]; assert list(C.columns) == B["cols"]; a, b = W1.files(); F = [(s, f) for s, f in sorted({**a, **b}.items()) if s in set(C.columns)]
    with ProcessPoolExecutor(4) as ex: R = dict(x for x in ex.map(_ohlc, F, chunksize=16) if x)
    g = lambda q: pd.DataFrame({s: R[s][q] for s in C.columns}).reindex(C.index); nm = lambda x: x.set_axis(["00" + c for c in C.columns], axis=1)      # no sector codes in US names: the group facts read the whole market
    O = M["O"].fillna(C); F, _ = DA.base_features(nm(O), nm(np.maximum(g("H"), C)), nm(np.minimum(g("L"), C)), nm(C), nm(M["V"].where(M["V"] > 0)), nm(g("VAL").where(lambda x: x > 0)))
    wk = np.arange(260, len(C), 5); m = np.zeros(C.shape, bool); m[wk] = B["el"][wk]; ei, ej = np.where(m); D = pd.DataFrame(dict(date=C.index.values[ei], ti=ei, si=ej))
    for k, v in F.items(): D[k] = v.values[ei, ej].astype("float32")
    for k in EXTRA: D["x_" + k] = B["F"][k][ei, ej]
    feats = list(F) + ["x_" + k for k in EXTRA]; Of = O.where(C.notna()); g = D.groupby("date"); D[feats] = (g[feats].rank(pct=True) - .5).astype("float32")
    for h in HZ: D[f"y{h}"] = np.log(Of.shift(-(h + 1)) / Of.shift(-1)).values[ei, ej]; D[f"q{h}"] = (D.groupby("date")[f"y{h}"].rank(pct=True) - .5).astype("float32")
    return D[D.date >= "1988-01-01"], feats


def table_sa():
    B = L.load("sa"); S = pickle.load(open(f"{L.WORK}/r100_snapshot.pkl", "rb")); P = {k: S[k].loc[:L.END].astype(float) for k in ("O", "H", "L", "C", "V", "VAL")}; C = P["C"]; assert list(C.columns) == B["cols"]
    D, feats = DA.dataset(P, minval=1e6, extra={"x_" + k: pd.DataFrame(B["F"][k], C.index, C.columns) for k in EXTRA}); D["ti"] = np.searchsorted(C.index.values, D.date.values); D["si"] = pd.Index(C.columns).get_indexer(D.sym.values); return D[D.date >= "2011-01-01"].drop(columns="sym"), feats


def data(mk):
    os.makedirs(OUT, exist_ok=True); D, feats = dict(sa=table_sa, us=table_us)[mk](); D.reset_index(drop=True).to_parquet(f"{OUT}/{mk}.parquet"); json.dump(feats, open(f"{OUT}/{mk}_feats.json", "w")); print(mk, len(D), "rows", len(feats), "facts", D.date.min().date(), D.date.max().date(), "| known share of the new facts:", {k[2:]: round(float(D[k].notna().mean()), 2) for k in feats if k.startswith("x_")})


def fit(a):
    mk, v, q, h = a; global _D
    if _D is None: _D = pd.read_parquet(f"{OUT}/{mk}.parquet")
    D = _D; FE = json.load(open(f"{OUT}/{mk}_feats.json")); FE = FE if v == "M1" else [f for f in FE if not f.startswith("x_")]; a_ = pd.Timestamp(q); b_ = a_ + (pd.offsets.QuarterEnd(0) if mk == "sa" else pd.offsets.YearEnd(0)); d = np.sort(D.ti[D.date < a_].unique())
    cut = d.max() - (h + 2); tr = D[(D.ti <= cut) & D[f"q{h}"].notna()]; tr = tr[tr.ti % 2 == 0] if mk == "sa" else tr; te = D[(D.date >= a_) & (D.date <= b_)]; mcs = 1000 if len(tr) > 60000 else max(100, len(tr) // 60)
    m = lgb.LGBMRegressor(**{**RK.LGB, "min_child_samples": mcs}).fit(tr[FE], tr[f"q{h}"]); return v, h, pd.DataFrame(dict(ti=te.ti.values, si=te.si.values, p=m.predict(te[FE]))), len(tr), (dict(zip(FE, m.booster_.feature_importance("gain"))) if v == "M1" else {})


def walk(mk):
    t = time.time(); qs = pd.date_range("2013-01-01", "2026-10-01", freq="QS") if mk == "sa" else pd.date_range("1994-01-01", "2026-01-01", freq="YS"); jobs = [(mk, v, str(q.date()), h) for q in qs for h in HZ for v in ("M0", "M1")][::-1]; T, N = L.load(mk)["el"].shape; o = {}; gain = {}
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(fit, jobs, chunksize=2))
    for v in ("M0", "M1"):
        Z = np.zeros((T, N)); n = 0
        for h in HZ: X = np.full((T, N), np.nan); [X.__setitem__((r.ti.values, r.si.values), r.p.values) for vv, hh, r, _, _ in R if vv == v and hh == h]; Z = Z + pd.DataFrame(X).rank(axis=1, pct=True).values; n += 1
        o[v] = (Z / n).astype("float32")
    for *_, g in R:
        for k, x in g.items(): gain[k] = gain.get(k, 0) + x
    s = sum(gain.values()); pickle.dump(dict(o, gain={k: x / s for k, x in gain.items()}), open(f"{OUT}/{mk}_pred.pkl", "wb")); print(f"{mk}: {len(jobs)} fits, {time.time()-t:.0f} s; what the bigger model used most: " + ", ".join(f"{k} {100*x/s:.1f}%" for k, x in sorted(gain.items(), key=lambda z: -z[1])[:8]) + " | the nine new facts together " + f"{100*sum(x for k, x in gain.items() if k.startswith('x_'))/s:.0f}%: " + ", ".join(f"{k[2:]} {100*x/s:.1f}%" for k, x in sorted(gain.items(), key=lambda z: -z[1]) if k.startswith("x_")))


def judge():
    PS = [("13-16", "2013-01-01", "2016-12-31"), ("17-19", "2017-01-01", "2019-12-31"), ("20-26", "2020-01-01", "2026-12-31"), ("23-26", "2023-01-01", "2026-12-31")]; PU = [("94-03", "1994-01-01", "2003-12-31"), ("04-12", "2004-01-01", "2012-12-31"), ("13-19", "2013-01-01", "2019-12-31"), ("20-26", "2020-01-01", "2026-12-31"), ("23-26", "2023-01-01", "2026-12-31")]; O = {}
    for mk, PP in (("sa", PS), ("us", PU)):
        B = L.load(mk); Z = pickle.load(open(f"{OUT}/{mk}_pred.pkl", "rb")); X = L.result(B, 40); fell = np.nan_to_num(B["S"], nan=9.) <= -1; M = {"M0 the recipe today": Z["M0"], "M1 with nine more facts": Z["M1"]}
        if mk == "sa": M["the live stock model"] = np.where(np.isfinite(B["F"]["model"]), B["F"]["model"], np.nan)
        print(f"\n== {mk}: link x 100 / heavy third minus light third over 40 sessions" + "".join(f"{n:>15s}" for n, *_ in PP))
        for lab, only in (("all stocks", None), ("stocks that fell", fell)):
            q = {}
            for nm, s in M.items():
                r = "";
                for n, a, b in PP: z = L.judge(s, X, B["el"], L.weeks(B, a, b, 40), only); q[nm, n] = pd.DataFrame(z[:, 1:3], z[:, 0].astype(int)).dropna(); r += f"   {100*q[nm, n][0].mean():+5.1f}/{100*q[nm, n][1].mean():+5.2f}"; O[f"{mk}|{lab}|{nm[:2]}|{n}"] = (100 * q[nm, n][0].mean(), 100 * q[nm, n][1].mean())
                print(f"  {lab:18s}{nm:36s}" + r)
            r = ""
            for n, *_ in PP: d = (q["M1 with nine more facts", n][0] - q["M0 the recipe today", n][0]).dropna(); O[f"{mk}|{lab}|diff|{n}"] = (100 * d.mean(), L.nw(d.values)); r += f"   {100*d.mean():+5.2f} t{L.nw(d.values):+4.1f}"
            print(f"  {lab:18s}{'M1 minus M0, link x 100 (t)':36s}" + r)
    d = lambda mk, n, lab="all stocks": O[f"{mk}|{lab}|diff|{n}"]; s = lambda v, n: O[f"sa|all stocks|{v}|{n}"][1]
    ok = {"1 Saudi design: above in 2013-16 and 2017-19": d("sa", "13-16")[0] > 0 and d("sa", "17-19")[0] > 0, "2 Saudi: above in 2020-26 with t 1.65 or more, and in 2023-26": d("sa", "20-26")[0] > 0 and d("sa", "20-26")[1] >= 1.65 and d("sa", "23-26")[0] > 0, "3 Saudi: heavy minus light not smaller in 2020-26 and 2023-26": all(s("M1", n) >= s("M0", n) for n in ("20-26", "23-26")), "4 Saudi, stocks that fell: link not below in both": all(d("sa", n, "stocks that fell")[0] >= 0 for n in ("20-26", "23-26")), "5 US: above in 2 of 3 old windows and in 2020-26": sum(d("us", n)[0] > 0 for n in ("94-03", "04-12", "13-19")) >= 2 and d("us", "20-26")[0] > 0}
    print(); [print(f"  {'HOLDS' if v else 'FAILS'}  {k}") for k, v in ok.items()]; print("  =>", "PASSED" if all(ok.values()) else "DID NOT PASS"); json.dump(dict(lines={k: bool(v) for k, v in ok.items()}, numbers={k: list(map(float, v)) for k, v in O.items()}, gain={mk: pickle.load(open(f"{OUT}/{mk}_pred.pkl", "rb"))["gain"] for mk in ("sa", "us")}), open(os.path.join(L.HERE, "model112.json"), "w"), indent=1)


if __name__ == "__main__":
    assert L.OPEN, "needs R112_OPEN=1"; m = sys.argv[1]; judge() if m == "judge" else dict(data=data, fit=walk)[m](sys.argv[2])
