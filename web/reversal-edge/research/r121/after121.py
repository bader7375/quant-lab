"""Round 121, AFTER the exam (information only, cannot rescue it): Dubai has four sessions a week in the files since 2022 (no Fridays), so "the week's fifth session" never came and the book could not trade there. What the same rule does when it decides
on the fourth session in Dubai from 2022 on, and whether that beats random books that do the same.   R121_OPEN=1 python3 after121.py"""
import exam121 as X, judge121 as J, lib121 as L, os, pickle, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
_real = L.fifth
def fifth(dates, k=4):
    a = _real(dates, k)
    if k != 4: return a
    n = pd.Series(1, index=dates).groupby(pd.PeriodIndex(dates, freq="W-SAT")).transform("size"); four = (n.rolling(60).median().shift(5) == 4).values; return np.where(four, _real(dates, 3), a)
L.fifth = fifth


def rnd(s): return X.rand(s)


if __name__ == "__main__":
    Q = pickle.load(open(os.path.join(L.ROOT, "scores_open.pkl"), "rb")); d = {mk: (Q["P"][mk], X.book(Q["P"][mk]), X.score(Q["P"][mk], Q["D"][Q["D"].mk == mk])) for mk in L.MK}; P2 = X.PER[1:]
    for mk in L.MK: c = Q["P"][mk]["C"].index; n = pd.Series(1, c).groupby(pd.PeriodIndex(c, freq="W-SAT")).size(); y = n.groupby(n.index.year).median(); print(mk, "sessions in a middle week:", {int(k): int(v) for k, v in y.items() if k >= 2018}, "| decision evenings a year under the exam rule:", {int(k): int(v) for k, v in pd.Series(_real(c), c).groupby(c.year).sum().items() if k >= 2019})
    def show(nm, r): e, inv, tr, _ = r; print(f"  {nm:60s}" + "".join((lambda p: f"{100*p['g']:+7.1f}/{100*p['dd']:5.1f} ")(J.perf(e, a, b)) for _, a, b in P2)); return e
    e = show("the rule, Dubai decides on its last session of the week", X.go(d)); [show("  only " + mk, X.go({mk: d[mk]})) for mk in L.MK]; show("  costs 1.2% and a day late", X.go(d, side=.006, late=1)); show("  buy from 85%", X.go(d, buy=.85)); show("  buy from 95%", X.go(d, buy=.95)); show("  sell below 50%", X.go(d, sell=.5))
    X._S.update(d=d)
    with ProcessPoolExecutor(4) as ex: Z = np.array(list(ex.map(rnd, range(200), chunksize=5)))
    for i, (p, a, b) in enumerate(P2): print(f"  {p}: random books, middle one {100*np.median(Z[:, i]):+.1f}%, best twentieth {100*np.quantile(Z[:, i], .95):+.1f}%; the rule beats {100*(Z[:, i] < J.perf(e, a, b)['g']).mean():.0f}%")
