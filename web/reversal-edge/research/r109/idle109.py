"""Round 109, arithmetic: what the waiting dollars would add if they earned the 13-week US government rate (Yahoo ^IRX) less 0.25% a year for the fund. The rule and its trades do not change.
python3 idle109.py"""
import risk109 as RK, data107 as D, clean107 as CL, numpy as np, pandas as pd, pickle, os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../edge26")); import yf
import sim106 as S
f = os.path.join(D.ROOT, "bench"); p = os.path.join(f, "IRX.csv")
if not os.path.exists(p): print(yf.daily("^IRX", f))
r = pd.read_csv(p, parse_dates=["date"], index_col="date").close; R = pickle.load(open(RK.F, "rb")); E = RK.E + [("13-19", "2013-01-01", "2019-12-31"), ("23-26", "2023-01-01", RK.END), ("13-26", "2013-01-01", RK.END)]; out = {}
print(f"rate: {r.index[0].date()} to {r.index[-1].date()}; average by period: " + ", ".join(f"{n} {r.loc[a:b].mean():.1f}%" for n, a, b in E)); print(" " * 44 + " ".join(f"{e[0]:>10s}" for e in E))
for k, nm in zip(RK.K, ("1", "1.5", "2")):
    e, i, t = R[(k, .002, 0)]; d = e.pct_change().fillna(e.iloc[0] - 1); q = (r.reindex(e.index, method="ffill") - .25).clip(lower=0) / 100 / 252; idle = (1 - i.reindex(e.index)).clip(0, 1); x = (1 + d + (idle * q).shift(1).fillna(0)).cumprod()
    for lab, s in (("idle money earns nothing", e), ("idle money earns the short rate", x)): print(f"{k:24s} {lab[11:]:19s}" + " ".join(f"{100*S.perf(s, a, b)['g']:+5.1f}/{100*S.perf(s, a, b)['dd']:4.1f}" for _, a, b in E))
    out[nm] = {n: [round(S.perf(x, a, b)["g"], 4), round(S.perf(x, a, b)["dd"], 4)] for n, a, b in E}
json.dump(out, open(os.path.join(D.ROOT, f"idle{RK.TAG}.json"), "w"))
