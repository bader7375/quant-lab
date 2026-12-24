"""Round 107, step 3 (design years only): reversal of fallen stocks by the market's weather, bin by bin. Each day counts once; 0.4% a round trip."""
import lib107 as M, resid107 as R7, numpy as np, pandas as pd, sys, os
from concurrent.futures import ProcessPoolExecutor
HZ = (5, 10, 20, 40); PER = R7.PER
def one(mk):
    C, O, el = R7.load(mk); el = el & (C.index >= "2004-01-01")[:, None]; r, m, MS, Z = R7.readings(C, el); O = O.where(O > 0, C); F = {h: M.fwd(O, h) for h in HZ}; base = {h: F[h].where(el).mean(1) for h in HZ}
    m10 = m.rolling(10).sum(); ms = MS.values[:, None]; bins = {"calm >0.5": ms > .5, "calm -.59..0.5": (ms > -.59) & (ms <= .5), "clouds": (ms <= -.59) & (ms > -1.18), "storm": (ms <= -1.18) & (ms > -2.53), "deep": ms <= -2.53,
        "not calm, market falling": (ms <= -.59) & (m10.values[:, None] <= 0), "not calm, market rising": (ms <= -.59) & (m10.values[:, None] > 0)}
    S = (M.stretch(C, 10) + M.stretch(C, 20) + M.stretch(C, 60)) / 3; Q = Z[60].where(el).rank(axis=1, pct=True); Q20 = Z[20].where(el).rank(axis=1, pct=True)
    sigs = {"everything": el, "own fall 60d <-2": Z[60] <= -2, "own fall 20d <-2": Z[20] <= -2, "lowest tenth, own 60d": Q <= .1, "lowest tenth, own 20d": Q20 <= .1, "stretch S<-2.22": S <= -2.22, "stretch S<-1.5": S <= -1.5}; out = []
    for bn, bm in bins.items():
        for k, s in sigs.items():
            mk_ = s & el & bm; row = dict(market=mk, state=bn, sig=k, n=mk_.values.sum(), share=float(np.nanmean(bm)))
            for h in HZ:
                d = M.daily(mk_, F[h]); x = d - base[h].reindex(d.index); row[f"a{h}"] = d.mean(); row[f"x{h}"] = x.mean(); row[f"s{h}"] = d.std()
                for pn, a, b in PER: row[f"a{h}_{pn}"] = d.loc[a:b].mean() if len(d.loc[a:b]) > 8 else np.nan
            out.append(row)
    return out
if __name__ == "__main__":
    W = "australia brazil canada china egypt france germany hongkong india indonesia japan korea malaysia mexico qatar southafrica switzerland taiwan thailand turkey uk".split()
    with ProcessPoolExecutor(4) as ex: R = pd.DataFrame([x for y in ex.map(one, ["saudi", "funds"] + W) for x in y])
    R.to_pickle(os.path.join(os.path.dirname(M.DATA), "weather.pkl"))
    for nm, mk in (("SAUDI", ["saudi"]), ("21 FOREIGN MARKETS (average; [markets above 0])", W), ("FUNDS", ["funds"])):
        print("==", nm, "| after costs / above the market's average the same days, by holding time | after costs at 20 by era")
        q0 = R[R.market.isin(mk)]
        for bn in R.state.unique():
            for k in R.sig.unique():
                q = q0[(q0.state == bn) & (q0.sig == k)]; c = (lambda h: f"[{(q[f'x{h}']>0).sum():2d}]") if len(mk) > 1 else (lambda h: "")
                print(f"{bn:25s} {k:22s} " + " ".join(f"{100*q[f'a{h}'].mean():+5.2f}/{100*q[f'x{h}'].mean():+5.2f}{c(h)}" for h in HZ) + f" | {q.n.mean()/16:5.0f}/y | " + " ".join(f"{100*q[f'a20_{p[0]}'].mean():+6.2f}" for p in PER))
