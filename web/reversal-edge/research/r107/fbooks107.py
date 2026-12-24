"""Round 107, step 5 (design years only): one account that buys stretched funds. Which funds, which reading, which holding time, which weather."""
import lib107 as M, numpy as np, pandas as pd, sys, os
import multi106 as MU, sim106 as S
ER = [("04-07", "2004-01-01", "2007-12-31"), ("08-09", "2008-01-01", "2009-12-31"), ("10-13", "2010-01-01", "2013-12-31"), ("14-16", "2014-01-01", "2016-12-31"), ("17-19", "2017-01-01", "2019-12-31"), ("04-19", "2004-01-01", "2019-12-31")]


class F:
    def __init__(s, name="design", rho=.90, groups=None):
        P = M.cached(name); s.P = P; C, O, H, L, V = (P[k] for k in ("C", "O", "H", "L", "V")); s.C, s.O, s.H, s.L, s.V, s.dates = C, O, H, L, V, C.index; s.group = P["group"]; el = P["elig"]
        if groups: el = el & s.group.isin(groups).values
        s.liq = el; s.el = M.distinct(C, V, el, rho) if rho else el; s.Z = {k: M.stretch(C, k) for k in (3, 5, 10, 20, 60)}; s.S = (s.Z[10] + s.Z[20] + s.Z[60]) / 3
        eq = s.group.isin(M.EQ).values; r = np.log(C).diff().clip(-.25, .25); s.m = r.where(P["elig"] & eq).mean(1); sd = s.m.rolling(60, min_periods=40).std(); s.MS = (s.m.rolling(60, min_periods=48).sum() / (sd.shift(60) * np.sqrt(60)))
        s.up = C > C.rolling(200, min_periods=150).mean(); s.vol = r.rolling(60, min_periods=40).std(); Cf = C.ffill(); s.pan = dict(dates=C.index, Of=O.where(O > 0, C).ffill().values, Cl=C.values, Cf=Cf.fillna(0).values)

    def go(s, cand, rank, hold=10, exit=None, slots=10, w=.10, per_day=3, regime=None, side=.002, late=0, start="2004-01-01", size=None, el=None):
        c = (cand & (s.el if el is None else el)).values; e = dict(cand=c, rank=np.nan_to_num(np.asarray(rank, float), nan=-9e9), slots=slots, w=w, per_day=per_day, cap=hold)
        if exit is not None: e["exit"] = np.asarray(exit, bool)
        if regime is not None: e["regime"] = np.asarray(regime, bool)
        if size is not None: e["size"] = size
        eq, inv, tr, miss = MU.account(s.pan, [e], side=side, late=late, start=start); tr["t"] = s.C.columns[tr.j.values]; tr["buy"] = s.dates[tr.d1.values]; return eq, inv.iloc[:, 0], tr


def row(nm, r, ER=ER):
    eq, inv, tr = r; o = f"{nm:52s}"
    for p, a, b in ER: q = S.perf(eq, a, b); o += f" {100*q['g']:+5.1f}/{100*q['dd']:4.1f}"
    y = max((eq.index[-1] - eq.dropna().index[0]).days / 365.25, .1); return o + f" | {len(tr)/y:4.0f}/y {100*(tr.net>0).mean():3.0f}% {100*tr.net.mean():+5.2f}% in use {100*inv.mean():3.0f}%"


if __name__ == "__main__":
    import time; t0 = time.time()
    f = {"equity": F(groups=M.EQ), "all": F()}; print("built", round(time.time() - t0, 1), "s; distinct funds by year:", {k: [int(x.el.loc[str(y)].sum(1).mean()) for y in (2004, 2007, 2010, 2013, 2016, 2019)] for k, x in f.items()})
    print("growth a year / worst fall; 0.4% a round trip; idle money earning nothing; 10 places of 10%\n" + " " * 52 + " ".join(f"{e[0]:>10s}" for e in ER))
    for u, x in f.items():
        Z, SS = x.Z, x.S; print("--", u)
        for h in (5, 10, 20):
            for nm, c, rk in (("z5<-3", Z[5] <= -3, -Z[5]), ("z10<-3", Z[10] <= -3, -Z[10]), ("z10<-2.5", Z[10] <= -2.5, -Z[10]), ("z20<-2.5", Z[20] <= -2.5, -Z[20]), ("z20<-3", Z[20] <= -3, -Z[20]), ("S<-2.22", SS <= -2.22, -SS), ("S<-2.62", SS <= -2.62, -SS)): print(row(f"{nm}, hold {h}", x.go(c, rk, h)), flush=True)
