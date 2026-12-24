"""Round 121, AFTER the second question (information only): the frozen Leaders book on Saudi stocks with three scores: S, B and the live recipe.   R121_OPEN=1 python3 leaders121.py"""
import lib121 as L, os, pickle, numpy as np, pandas as pd, sys
os.environ["R112_OPEN"] = "1"; import lib112 as M, r106 as R6
LE = L.LE; B0 = M.load("sa"); BB, X = R6.live_book(); PER = [("13-19", "2013-01-01", "2019-12-31"), ("20-26", "2020-01-01", "2026-12-23"), ("23-26", "2023-01-01", "2026-12-23")]
a, b = pickle.load(open(os.path.join(L.ROOT, "saudi.pkl"), "rb")), pickle.load(open(os.path.join(L.ROOT, "saudi_open.pkl"), "rb")); days, cols = np.asarray(B0["dates"] if "dates" in B0 else pd.read_pickle(f"{M.WORK}/r100_snapshot.pkl")["C"].loc[:M.END].index), B0["cols"]
def full(k): z = np.full(B0["el"].shape, np.nan); z[a["ti"], a["si"]] = a[k]; z[b["ti"], b["si"]] = b[k]; return pd.DataFrame(z, days, cols).reindex(index=BB.dates, columns=BB.cols).values
SC = {"S, Saudi rows only": full("S"), "B, with Gulf rows": full("B"), "live recipe, each quarter": pd.DataFrame(pickle.load(open(f"{L.TOP}/r112/model/sa_pred.pkl", "rb"))["M0"], days, cols).reindex(index=BB.dates, columns=BB.cols).values}
print(f"{'the Leaders alone, 75% of the account, growth a year / worst fall, mean of five weekdays':84s}" + "".join(f"{p:>14s}" for p, *_ in PER))
for nm, s in SC.items():
    r = []
    for day in range(5):
        e = LE.run(BB, [LE.engine(BB, score=s, when=LE.week_pos(BB.dates) == day)])[0]; r.append([[q["g"], q["dd"]] for q in (L.S6.perf(e.dropna(), u, v) for _, u, v in PER)])
    m = np.mean(r, 0); t = r[-1]; print(f"  {nm:82s}" + "".join(f"{100*g:+7.1f}/{100*f:5.1f} " for g, f in m) + "   Thursday only: " + ", ".join(f"{100*g:+.1f}/{100*f:.1f}" for g, f in t))
