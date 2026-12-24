"""Round 107, step 7 (design years only): Saudi. Inside the ranker's best stocks, is a stock that has just dipped a better buy?"""
import lib107 as M, resid107 as R7, numpy as np, pandas as pd, sys, os
import leaders as L
HZ = (5, 10, 20, 40); PER = [("04-08", "2004-01-01", "2008-12-31"), ("09-12", "2009-01-01", "2012-12-31"), ("13-16", "2013-01-01", "2016-12-31"), ("17-19", "2017-01-01", "2019-12-31")]
if __name__ == "__main__":
    import r106; B = r106.library_book(); d = B.dates; C = pd.DataFrame(B.Cl, d, B.C.columns if hasattr(B, "C") else None).loc["2002":"2019-12-31"]; i0 = d.get_indexer([C.index[0]])[0]; n = len(C); sl = slice(i0, i0 + n)
    O = pd.DataFrame(B.Of[sl], C.index, C.columns); el = pd.DataFrame(B.EL[sl], C.index, C.columns) & (C.index >= "2004-01-01")[:, None]; q = pd.DataFrame(B.PCT[sl], C.index, C.columns).where(el).rank(axis=1, pct=True); ms = np.nan_to_num(np.asarray(B.MS)[sl], nan=9.)
    r, m, MS2, Z = R7.readings(C, el); F = {h: M.fwd(O.where(O > 0, C), h) for h in HZ}; base = {h: F[h].where(el).mean(1) for h in HZ}; z = {k: M.stretch(C, k) for k in (3, 5, 10)}; Rk = {k: Z[k].where(el).rank(axis=1, pct=True) for k in (5, 10, 20)}; hi = C / C.rolling(250, min_periods=200).max() - 1
    print("days with a ranker score:", int((q.notna().sum(1) > 0).sum()), "| first", q.dropna(how="all").index[0].date())
    dips = {"all of them": el, "z3<-1": z[3] <= -1, "z5<-1": z[5] <= -1, "z5<-1.5": z[5] <= -1.5, "own 5d lowest fifth": Rk[5] <= .2, "own 10d lowest fifth": Rk[10] <= .2, "own 20d lowest fifth": Rk[20] <= .2, "own 5d highest fifth": Rk[5] >= .8, "own 20d highest fifth": Rk[20] >= .8, "within 5% of 1y high": hi >= -.05, "5% high & 5d low fifth": (hi >= -.05) & (Rk[5] <= .2), "15% high & 5d low fifth": (hi >= -.15) & (Rk[5] <= .2)}
    print("after costs / above the market's average the same days, by holding time | above the market at 20 by era")
    for wn, wm in (("calm", ms > -.59), ("not calm", ms <= -.59)):
        for pn, p in (("ranker top tenth", q >= .9), ("ranker top fifth", q >= .8), ("ranker top half", q >= .5), ("ranker bottom fifth", q <= .2), ("everyone", el)):
            for k, s in dips.items():
                mk = p & s & el & wm[:, None]; o = f"{wn:8s} {pn:19s} {k:24s}"
                for h in HZ: a = M.daily(mk, F[h]); x = a - base[h].reindex(a.index); o += f" {100*a.mean():+5.2f}/{100*x.mean():+5.2f}"; X = x if h == 20 else (X if h != 5 else None)
                print(o + f" | {mk.values.sum()/16:5.0f}/y | " + " ".join(f"{100*X.loc[a:b].mean():+6.2f}" for _, a, b in PER))
