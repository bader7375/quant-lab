"""Round 107, step 6 (design years only): short dips inside strong stocks. Is a leader that has just dipped a better buy than a leader that has not?"""
import lib107 as M, resid107 as R7, numpy as np, pandas as pd, sys, os
from concurrent.futures import ProcessPoolExecutor
HZ = (5, 10, 20, 40); PER = R7.PER
W = "australia brazil canada china egypt france germany hongkong india indonesia japan korea malaysia mexico qatar southafrica switzerland taiwan thailand turkey uk".split()
def one(mk):
    C, O, el = R7.load(mk); el = el & (C.index >= "2004-01-01")[:, None]; r, m, MS, Z = R7.readings(C, el); O = O.where(O > 0, C); F = {h: M.fwd(O, h) for h in HZ}; base = {h: F[h].where(el).mean(1) for h in HZ}
    mom = (C.shift(20) / C.shift(250) - 1).where(el).rank(axis=1, pct=True); m6 = (C / C.shift(120) - 1).where(el).rank(axis=1, pct=True); hi = C / C.rolling(250, min_periods=200).max() - 1; z = {k: M.stretch(C, k) for k in (3, 5, 10)}; Rk = {k: Z[k].where(el).rank(axis=1, pct=True) for k in (5, 10, 20)}
    cal = (MS > -.59).values[:, None]; pools = {"leaders (12-1 months, top fifth)": mom >= .8, "leaders (6 months, top fifth)": m6 >= .8, "laggards (12-1 months, bottom fifth)": mom <= .2, "near the 1-year high (within 5%)": hi >= -.05}
    dips = {"all of them": el, "z3<-1.5": z[3] <= -1.5, "z5<-1.5": z[5] <= -1.5, "z5<-2": z[5] <= -2, "z10<-1.5": z[10] <= -1.5, "own 5d lowest fifth": Rk[5] <= .2, "own 10d lowest fifth": Rk[10] <= .2, "own 20d lowest fifth": Rk[20] <= .2, "own 5d highest fifth": Rk[5] >= .8, "own 20d highest fifth": Rk[20] >= .8}; out = []
    for bn, bm in (("calm", cal), ("not calm", ~cal)):
        for pn_, p in pools.items():
            for k, s in dips.items():
                mk_ = p & s & el & bm; row = dict(market=mk, state=bn, pool=pn_, sig=k, n=mk_.values.sum())
                for h in HZ:
                    d = M.daily(mk_, F[h]); x = d - base[h].reindex(d.index); row[f"a{h}"] = d.mean(); row[f"x{h}"] = x.mean()
                    for pn, a, b in PER: row[f"x{h}_{pn}"] = x.loc[a:b].mean() if len(x.loc[a:b]) > 8 else np.nan
                out.append(row)
    return out
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: R = pd.DataFrame([x for y in ex.map(one, ["saudi", "funds"] + W) for x in y])
    R.to_pickle(os.path.join(os.path.dirname(M.DATA), "dip.pkl"))
    for nm, mk in (("SAUDI", ["saudi"]), ("21 FOREIGN MARKETS (average; [markets above the market])", W), ("FUNDS", ["funds"])):
        print("==", nm, "| after costs / above the market's average the same days, by holding time | above the market at 20 by era")
        q0 = R[R.market.isin(mk)]
        for bn in ("calm", "not calm"):
            for p in R["pool"].unique():
                for k in R.sig.unique():
                    q = q0[(q0.state == bn) & (q0["pool"] == p) & (q0.sig == k)]; c = (lambda h: f"[{(q[f'x{h}']>0).sum():2d}]") if len(mk) > 1 else (lambda h: "")
                    print(f"{bn:8s} {p[:34]:34s} {k:22s} " + " ".join(f"{100*q[f'a{h}'].mean():+5.2f}/{100*q[f'x{h}'].mean():+5.2f}{c(h)}" for h in HZ) + f" | {q.n.mean()/16:5.0f}/y | " + " ".join(f"{100*q[f'x20_{p_[0]}'].mean():+6.2f}" for p_ in PER))
