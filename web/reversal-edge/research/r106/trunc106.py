"""Round 106 truncation test on the library: delete everything after a cut date, rebuild the panel, the 42 features, the cut quarter's four
ranker models, the weather and the trades, and compare with the full run. Any use of later data would show as a difference.
usage: python trunc106.py 2008-02-20 2012-08-29 2017-05-16   (each cut in its own process)"""
import os, sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../tadawul")); sys.path.insert(0, HERE)
import data106 as DA, rank106 as RK, r106 as R, leaders as L


def one(cut):
    import library as LB
    c = pd.Timestamp(cut); PN = LB.panel(start="2001-01-01", end=cut); D, feats = DA.dataset(PN); D["day"] = np.searchsorted(np.sort(D.date.unique()), D.date.values); RK._D = D
    q = str((c - pd.offsets.QuarterBegin(startingMonth=1) if not c.is_quarter_start else c).date()); X = None
    for h in RK.HZ:
        _, p, _ = RK.fit(("long", q, h)); p = p.rename(columns={"p": f"p{h}"}); X = p if X is None else X.merge(p, on=["date", "sym"])
    X["pred"] = X.groupby("date")[[f"p{h}" for h in RK.HZ]].rank(pct=True).mean(1)
    F = pd.read_parquet(f"{R.OUT}/rank_long.parquet"); M = F[(F.date >= q) & (F.date <= c)].merge(X, on=["date", "sym"], how="outer", suffixes=("", "_c"), indicator=True)
    same_rows = bool((M._merge == "both").all()); diff = float((M.pred - M.pred_c).abs().max())
    RC = pd.concat([F[F.date < q], X[F.columns]]); B = R.library_book(PN=PN, R=RC); BF = R.library_book()
    run = lambda b: L.run(b, [L.strategy_a(b, gated=False), L.engine(b)], start="2004-01-01"); eqc, _, tc, _ = run(B); eqf, _, tf, _ = run(BF)
    ok, n, bad = R.same_until(BF, tf, cut, R.key(B, tc)); e = float((eqc - eqf.reindex(eqc.index)).abs().max())
    return dict(cut=str(B.dates[-1].date()), quarter=q, readings=len(X), same_rows=same_rows, largest_rank_difference=diff, trades=n, different=bad, account_difference=e, identical=bool(ok and same_rows and diff == 0 and e < 1e-12))


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex: out = list(ex.map(one, sys.argv[1:]))
    for o in out: print(o)
    json.dump(out, open(f"{R.OUT}/r106_trunc_lib.json", "w"), indent=1)
