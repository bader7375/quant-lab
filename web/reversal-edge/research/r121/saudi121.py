"""Round 121, second question.   python3 saudi121.py            (up to 2019)      R121_OPEN=1 python3 saudi121.py open      (2020-26, only if step 1 holds)"""
import lib121 as L, os, sys, json, pickle, time, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
if __name__ == "__main__":
    t0 = time.time(); OPEN = "open" in sys.argv; assert OPEN == L.OPEN; y0, y1 = (2020, 2026) if OPEN else (2013, 2019); T = [L.table(mk) for mk in L.MK]; FE = T[0][2]; G = pd.concat([d for _, d, _ in T], ignore_index=True); sa, _ = L.saudi_rows(); F = pd.read_parquet(f"{L.TOP}/r112/model/sa.parquet"); F = F[(F.date >= f"{y0}-01-01") & (F.date <= L.END)].reset_index(drop=True); te = {y: np.flatnonzero((F.date.dt.year == y).values) for y in range(y0, y1 + 1)}
    L._T.update(FE=FE, sa=sa, gulf=G[G.ti % 2 == 0], te=te, X=F[FE].values); jobs = [(s, y, h) for y in te for s in ("S", "B") for h in L.HZ][::-1]; Z = {s: np.zeros(len(F)) for s in ("S", "B")}
    with ProcessPoolExecutor(4) as ex:
        for s, y, h, p, k in ex.map(L.fit, jobs): i = te[y]; Z[s][i] += pd.Series(p).groupby(F.ti.values[i]).rank(pct=True).values / len(L.HZ)
    pickle.dump(dict(ti=F.ti.values, si=F.si.values, **Z), open(os.path.join(L.ROOT, f"saudi{L.TAG}.pkl"), "wb")); print(len(jobs), "models", f"{time.time()-t0:.0f}s")
    os.environ["R112_OPEN"] = "1"; import lib112 as M; B = M.load("sa"); X = M.result(B, 40); fell = np.nan_to_num(B["S"], nan=9.) <= -1; PP = [("20-26", "2020-01-01", "2026-12-31"), ("23-26", "2023-01-01", "2026-12-31")] if OPEN else [("13-16", "2013-01-01", "2016-12-31"), ("17-19", "2017-01-01", "2019-12-31")]; O = {}
    def full(v): z = np.full(B["el"].shape, np.nan); z[F.ti.values, F.si.values] = v; return z
    SC = {k: full(Z[k]) for k in Z}; live = pickle.load(open(f"{L.TOP}/r112/model/sa_pred.pkl", "rb"))["M0"]; SC["Q"] = live; print(f"{'link x 100 / heavy third minus light third, 40 sessions':60s}" + "".join(f"{p:>16s}" for p, *_ in PP))
    for lab, only in (("all stocks", None), ("stocks that fell", fell)):
        q = {(k, p): (lambda z: pd.DataFrame(z[:, 1:3], z[:, 0].astype(int)).dropna())(M.judge(SC[k], X, B["el"], M.weeks(B, a, b, 40), only)) for k in SC for p, a, b in PP}
        for k, nm in (("S", "S, Saudi rows only, each January"), ("B", "B, Saudi and Gulf rows, each January"), ("Q", "(the live recipe, each quarter)")): print(f"  {lab:18s}{nm:40s}" + "".join(f"  {100*q[k, p][0].mean():+7.2f}/{100*q[k, p][1].mean():+5.2f}" for p, *_ in PP)); O.update({f"{lab}|{k}|{p}": [100 * q[k, p][0].mean(), 100 * q[k, p][1].mean()] for p, *_ in PP})
        r = ""
        for p, *_ in PP: d = (q["B", p][0] - q["S", p][0]).dropna(); O[f"{lab}|B-S|{p}"] = [100 * d.mean(), float(M.nw(d.values))]; r += f"  {100*d.mean():+7.2f} (t{M.nw(d.values):+.1f})"
        print(f"  {lab:18s}{'B minus S':40s}" + r)
    d = lambda p, lab="all stocks": O[f"{lab}|B-S|{p}"]; json.dump(O, open(os.path.join(L.HERE, f"saudi121{L.TAG}.json"), "w"), indent=0)
    if not OPEN: print("step 1:", "goes on" if all(d(p)[0] > 0 for p, *_ in PP) else "stops")
    else: LN = [("1 above in 2020-26 with t 1.65 or more, above in 2023-26", d("20-26")[0] > 0 and d("20-26")[1] >= 1.65 and d("23-26")[0] > 0), ("2 heavy minus light not smaller in both", all(O[f"all stocks|B|{p}"][1] >= O[f"all stocks|S|{p}"][1] for p, *_ in PP)), ("3 stocks that fell: not below in both", all(d(p, "stocks that fell")[0] >= 0 for p, *_ in PP))]; [print(("HOLDS " if ok else "FAILS ") + n) for n, ok in LN]
    print(f"{time.time()-t0:.0f}s")
