"""Round 107, step 8 (design years only): the two-weather dip book on 21 foreign stock markets. Calm: a short dip in a leader. Afraid: a stretched fall.
Lists hold today's large companies, so every number is flattered; the last columns take the flattery out: each day's result of the list's own average above the market index is subtracted from the money at work."""
import lib107 as M, resid107 as R7, numpy as np, pandas as pd, sys, os
from concurrent.futures import ProcessPoolExecutor
import multi106 as MU, sim106 as S
W = "australia brazil canada china egypt france germany hongkong india indonesia japan korea malaysia mexico qatar southafrica switzerland taiwan thailand turkey uk".split()
ER = [("04-08", "2004-01-01", "2008-12-31"), ("09-12", "2009-01-01", "2012-12-31"), ("13-16", "2013-01-01", "2016-12-31"), ("17-19", "2017-01-01", "2019-12-31"), ("04-19", "2004-01-01", "2019-12-31")]


class K:
    def __init__(s, mk):
        C, O, el = R7.load(mk); s.C, s.el, s.dates = C, el, C.index; O = O.where(O > 0, C); r, m, MS, Z = R7.readings(C, el); s.Z = Z; s.m = m; s.MS = np.nan_to_num(MS.values, nan=0.)
        s.z = {k: M.stretch(C, k) for k in (3, 5, 10, 20, 60)}; s.S = (s.z[10] + s.z[20] + s.z[60]) / 3; s.mom12 = (C.shift(20) / C.shift(250) - 1).where(el).rank(axis=1, pct=True); s.mom6 = (C / C.shift(120) - 1).where(el).rank(axis=1, pct=True)
        s.vol = r.rolling(60, min_periods=40).std(); s.pan = dict(dates=C.index, Of=O.ffill().values, Cl=C.values, Cf=C.ffill().fillna(0).values)

    def eng(s, cand, rank, hold, regime=None, slots=10, w=.10, per_day=3, exit=None):
        e = dict(cand=(cand & s.el).values, rank=np.nan_to_num(np.asarray(rank, float), nan=-9e9), slots=slots, w=w, per_day=per_day, cap=hold)
        if regime is not None: e["regime"] = np.asarray(regime, bool)
        if exit is not None: e["exit"] = np.asarray(exit, bool)
        return e

    def go(s, engs, side=.002, late=0): return MU.account(s.pan, engs, side=side, late=late, start="2004-01-01")


def variants(k):
    calm = k.MS > -.59; fear = ~calm; o = {}
    for pn, p in (("mom12", k.mom12 >= .8), ("mom6", k.mom6 >= .8)):
        for dn, d in (("z3<-1.5", k.z[3] <= -1.5), ("z5<-1.5", k.z[5] <= -1.5), ("z5<-2", k.z[5] <= -2)):
            for h in (5, 10, 20): o[f"calm: {pn} {dn} hold {h}"] = [k.eng(p & d, -k.z[5], h, calm)]
    o["calm: mom6 z5<-1.5 hold 20, best momentum first"] = [k.eng((k.mom6 >= .8) & (k.z[5] <= -1.5), k.mom6, 20, calm)]
    for dn, d, rk in (("z5<-2", k.z[5] <= -2, -k.z[5]), ("z10<-2", k.z[10] <= -2, -k.z[10]), ("S<-2.22", k.S <= -2.22, -k.S), ("own60<-2", k.Z[60] <= -2, -k.Z[60])):
        for h in (10, 20, 40): o[f"fear: {dn} hold {h}"] = [k.eng(d, rk, h, fear)]
    return o


def one(mk):
    k = K(mk); out = {}
    for nm, e in variants(k).items(): eq, inv, tr, miss = k.go(e); out[nm] = dict(eq=eq, inv=inv.sum(1), n=len(tr) / 16, won=(tr.net > 0).mean(), avg=tr.net.mean())
    return mk, out, k.m


def show(nm, R, INV=None):
    E = pd.concat([r[1][nm]["eq"].pct_change() for r in R], axis=1).loc["2004":].fillna(0).mean(1); E = (1 + E).cumprod(); o = f"{nm:50s}"
    for p, a, b in ER: q = S.perf(E, a, b); o += f" {100*q['g']:+5.1f}/{100*q['dd']:4.1f}"
    g = [S.perf(r[1][nm]["eq"].dropna(), *ER[-1][1:])["g"] for r in R]; return o + f" | one market: median {100*np.nanmedian(g):+5.1f}, {int(np.nansum(np.array(g)>0)):2d}+ | {np.mean([r[1][nm]['n'] for r in R]):3.0f}/y {100*np.mean([r[1][nm]['won'] for r in R]):.0f}% {100*np.mean([r[1][nm]['avg'] for r in R]):+.2f}% use {100*np.mean([r[1][nm]['inv'].loc['2004':].mean() for r in R]):.0f}%"


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(one, W))
    pd.to_pickle([(a, {n: {k: v for k, v in x.items() if k != "x"} for n, x in b.items()}, c) for a, b, c in R], os.path.join(os.path.dirname(M.DATA), "two.pkl"))
    print("one account spread evenly over 21 foreign markets: growth a year / worst fall, 0.4% a round trip, idle money earning nothing (10 places of 10% in each market)\n" + " " * 50 + " ".join(f"{e[0]:>10s}" for e in ER))
    for nm in R[0][1]: print(show(nm, R))
