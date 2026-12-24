"""Round 109, arithmetic: the two-pot plan when the waiting money of BOTH pots earns the short US rate (the riyal is fixed to the dollar). Trades do not change.
Saudi pot: round 106's own switch (cash=True). US pot: the 13-week US government rate less 0.25% a year for the fund, as in idle109.py.
python3 idlemix109.py"""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../r106")); sys.path.insert(0, os.path.join(H, "../../fable"))
import risk109 as RK, data107 as D, numpy as np, pandas as pd, pickle, json
import together108 as T, r106 as R6, leaders as LE
import sim106 as S
E3 = T.E3; r = pd.read_csv(os.path.join(D.ROOT, "bench", "IRX.csv"), parse_dates=["date"], index_col="date").close; R = pickle.load(open(RK.F, "rb")); q = pickle.load(open(os.path.join(D.ROOT, "saudi_accounts.pkl"), "rb")); q = pd.DataFrame(q)
B, X = R6.live_book(); loss = B.LOSS if json.load(open(f"{R6.OUT}/r106_d2.json"))["leave_out_losses"] else None; A = LE.strategy_a(B, gated=True); go = lambda E, **k: LE.run(B, E, **k)[0].dropna()
SA = {"A alone": [A], "A + Leaders 50%": [A, LE.engine(B, loss=loss, w=.05)], "A + Leaders 75%": [A, LE.engine(B, loss=loss, w=.075)]}
def us(k):
    e, i, t = R[(k, .002, 0)]; d = e.pct_change().fillna(0); w = (r.reindex(e.index, method="ffill") - .25).clip(lower=0) / 100 / 252; idle = (1 - i.reindex(e.index)).clip(0, 1); return e.loc["2012-12-31":], (1 + d + (idle * w).shift(1).fillna(0)).cumprod().loc["2012-12-31":]
print(" " * 66 + " ".join(f"{e[0]:>10s}" for e in E3)); out = {}
for nm, E in SA.items():
    a0, a1 = go(E), go(E, cash=True); x = q[nm].dropna(); j = a0.index.intersection(x.index); d = float((a0.loc[j] / a0.loc[j].iloc[0] / (x.loc[j] / x.loc[j].iloc[0]) - 1).abs().max()); print(f"[{nm}: rebuilt account against the stored one, largest gap in level {100*d:.1f}% (the ranker was retrained in between)]"); assert d < .05, (nm, d)
    for k, sz in zip(RK.K, ("normal size", "1.5 times", "twice the size")):
        u0, u1 = us(k)
        for lab, p, u in (("earns nothing", a0, u0), ("earns the short rate", a1, u1)): e = T.mix([(.5, p), (.5, u)]); T.show(f"half {nm} + half US {sz}: idle {lab}", e); out[f"{nm}|{sz}|{lab}"] = [[round(S.perf(e, a, b)[z], 4) for z in ("g", "dd")] for _, a, b in E3]
json.dump(out, open(os.path.join(D.ROOT, f"idlemix{RK.TAG}.json"), "w"))
