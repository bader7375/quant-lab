"""Round 107, step 4 (design years only): books that buy fallen stocks when the market is afraid. Saudi library and 21 foreign markets, the same rule everywhere."""
import lib107 as M, resid107 as R7, numpy as np, pandas as pd, sys, os, json
from concurrent.futures import ProcessPoolExecutor
import leaders as L, sim106 as S
from engine import Book
W = "australia brazil canada china egypt france germany hongkong india indonesia japan korea malaysia mexico qatar southafrica switzerland taiwan thailand turkey uk".split()
ER = [("04-08", "2004-01-01", "2008-12-31"), ("09-12", "2009-01-01", "2012-12-31"), ("13-16", "2013-01-01", "2016-12-31"), ("17-19", "2017-01-01", "2019-12-31")]


def book(mk):
    C, O, el = R7.load(mk); B = Book(C=C, O=O, elig=el, week="W-THU" if mk == "saudi" else "W-FRI"); B._fall = None; r, m, MS, Z = R7.readings(C, el); B.R = {k: Z[k].values for k in Z}; B.S = B.ZC.values if hasattr(B.ZC, "values") else B.ZC
    B.m10 = m.rolling(10).sum().values; B.m5 = m.rolling(5).sum().values; B.ms = np.nan_to_num(np.asarray(B.MS, float), nan=9.); return B


def engine(B, sel="r60", line=-2., fear=-1.18, rising=None, slots=20, w=.05, per_day=3, cap=40, order="low", volscale=None, exit_calm=False):
    x = {"r60": B.R[60], "r20": B.R[20], "S": B.S, "z60": B.S}[sel]; x = np.nan_to_num(x, nan=9.); c = (x <= line) & B.EL; reg = B.ms <= fear
    if rising is not None: reg = reg & (np.nan_to_num(B.m10 if rising == 10 else B.m5) > 0)
    rank = -x if order == "low" else np.nan_to_num(B.VOL, nan=-9e9); size = np.full(x.shape, w)
    if volscale: size = w * np.clip(volscale / np.where(B.VOL > 0, B.VOL, np.nan), .25, 1.5); size = np.nan_to_num(size, nan=0.)
    e = dict(cand=c & reg[:, None], rank=rank, regime=reg, slots=slots, w=w, per_day=per_day)
    if volscale: e["size"] = size
    if cap: e["cap"] = cap
    if exit_calm: e["exit"] = np.repeat((B.ms > -.59)[:, None], x.shape[1], 1)
    return e


V = {"A: S cross-type -2.22, vol first, 10 x 2.5%": dict(sel="S", line=-2.22, slots=10, w=.025, per_day=2, order="vol"),
     "S -2.22, 20 x 5%, 3 a day": dict(sel="S", line=-2.22),
     "own fall r60 -2, 20 x 5%": dict(),
     "own fall r60 -2, vol first": dict(order="vol"),
     "own fall r60 -2, only market rising 10d": dict(rising=10),
     "own fall r60 -1.5, only market rising 10d": dict(rising=10, line=-1.5),
     "own fall r60 -2, hold 20": dict(cap=20),
     "own fall r60 -2, rising, hold 20": dict(cap=20, rising=10),
     "own fall r60 -2, clouds too (-0.59)": dict(fear=-.59),
     "own fall r60 -2, deep only (-2.53)": dict(fear=-2.53),
     "own fall r60 -2, sizes by volatility": dict(volscale=.02),
     "own fall r60 -2, 10 x 10%": dict(slots=10, w=.10),
     "own fall r20 -2, 20 x 5%": dict(sel="r20"),
     "own fall r60 -2, sold when calm returns": dict(exit_calm=True, cap=80)}


def one(mk):
    B = book(mk); out = []
    for nm, kw in V.items():
        eq, inv, tr, miss = L.run(B, [engine(B, **kw)], start="2004-01-01"); d = B.dates[tr.d1.values]; o = dict(market=mk, rule=nm, trades=len(tr) / 16, won=(tr.net > 0).mean(), avg=tr.net.mean(), eq=eq)
        for p, a, b in ER + [("04-19", "2004-01-01", "2019-12-31")]: q = S.perf(eq, a, b); o[p] = (q["g"], q["dd"])
        out.append(o)
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: R = [x for y in ex.map(one, ["saudi"] + W) for x in y]
    pd.to_pickle(R, os.path.join(os.path.dirname(M.DATA), "fear.pkl")); P = [e[0] for e in ER] + ["04-19"]
    print("SAUDI library, growth a year / worst fall, 0.4% a round trip, idle money earning nothing"); f = lambda x: f"{100*x[0]:+6.1f}/{100*x[1]:4.1f}"
    for o in R:
        if o["market"] == "saudi": print(f"{o['rule']:45s} " + " | ".join(f(o[p]) for p in P) + f" | {o['trades']:4.0f}/y won {100*o['won']:.0f}% avg {100*o['avg']:+.1f}%")
    print("21 FOREIGN markets: median growth / median fall in one market [markets that made money]; then one account spread evenly over all of them")
    for nm in V:
        q = [o for o in R if o["rule"] == nm and o["market"] != "saudi"]; E = pd.concat([o["eq"].pct_change() for o in q], axis=1).loc["2004":].fillna(0).mean(1); E = (1 + E).cumprod(); wp = []
        for p, a, b in ER + [("04-19", "2004-01-01", "2019-12-31")]: z = S.perf(E, a, b); wp.append((z["g"], z["dd"]))
        print(f"{nm:45s} " + " | ".join(f"{100*np.median([o[p][0] for o in q]):+5.1f}/{100*np.median([o[p][1] for o in q]):4.1f}[{sum(o[p][0]>0 for o in q):2d}]" for p in P) + f" | {np.mean([o['trades'] for o in q]):3.0f}/y {100*np.mean([o['won'] for o in q]):.0f}% {100*np.mean([o['avg'] for o in q]):+.1f}% || " + " | ".join(f(x) for x in wp))
