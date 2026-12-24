"""Round 107: no look-ahead, and a book that can be followed. (1) Truncation: every reading recomputed from files cut at random evenings must equal the exam's. (2) The daily form (rebound107), fed one evening at a time,
must make the exam's trades.   python3 replay107.py trunc <set> <days> | python3 replay107.py book <set> <first day> <last day>"""
import data107 as D, lib107 as M, pool107 as P, final107 as F7, strict107 as ST2, rebound107 as RB, exam107 as X, numpy as np, pandas as pd, sys, os, glob, resid107 as R7, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
KEYS = ("el", "z3", "z5", "S", "mom6")


def cutpanel(mk, end):
    """the panel as it would have looked that evening: the files are cut first, everything else follows."""
    if mk == "us": old = D.cut; D.cut = lambda x: x.loc[:end]; q = D.us_panel(); D.cut = old; return q
    d = os.path.join(D.ST, "new", mk) if mk in D.NEW else [d for d in glob.glob(f"{R7.W}/*/{mk}") + glob.glob(f"{R7.W}/{mk}") if os.path.isdir(d)][0]; return ST2.panel(d, drop=D.DROP, end=end)


def trunc(a):
    mk, day = a; q = cutpanel(mk, day)
    if q is None: return mk, day, None
    y = P.readings(*(q[k] for k in ("C", "O", "H", "L", "V", "elig"))); f = D.features(mk); t = y["C"].index[-1]; common = [c for c in y["C"].columns if c in f["C"].columns]; bad = {}; n = 0
    for k in KEYS: u, v = y[k].loc[t, common].astype(float), f[k].loc[t, common].astype(float); n += len(common); d = (u - v).abs() > 1e-4; d |= u.isna() != v.isna(); bad[k] = int(d.sum())
    bad["MS"] = int(abs(y["MS"].loc[t] - f["MS"].loc[t]) > 1e-4); return mk, day, (str(t.date()), n, bad, len(y["C"].columns) - len(common))


def evenings(a):
    lo, hi = a; o = []
    for t in range(lo, hi): o.append(RB.evening(C_.iloc[:t + 1], V_.iloc[:t + 1] if V_ is not None else C_.iloc[:t + 1], g_[t], el=None if V_ is not None else E_[t - 120:t + 1]))
    return lo, o


if __name__ == "__main__":
    what, s = sys.argv[1:3]
    if what == "trunc":
        n = int(sys.argv[3]); rng = np.random.default_rng(107); J = []; ms = D.gauge()
        for mk in X.SETS[s]: idx = D.features(mk)["C"].index; idx = idx[(idx >= "2004-06-01")]; J += [(mk, str(pd.Timestamp(z).date())) for z in rng.choice(idx, n, replace=False)]
        with ProcessPoolExecutor(4) as ex: R = list(ex.map(trunc, J))
        tot = sum(r[2][1] for r in R if r[2]); err = sum(sum(r[2][2].values()) for r in R if r[2]); extra = sum(r[2][3] for r in R if r[2]); print(f"truncation {s}: {len(R)} random evenings, {tot} readings recomputed from files cut that evening, {err} different" + (f" | {extra} shares were on the list that evening and are not in the exam's (history before a one-day move above 60% is dropped)" if extra else "")); print("   " + "; ".join(f"{r[0]} {r[1]} {r[2][2]}" for r in R if r[2] and sum(r[2][2].values()))[:1500])
        days = [pd.Timestamp(z) for z in rng.choice(ms.loc["2004-06-01":].index, 6, replace=False)]; bad = 0
        for d in days: z = M.panel(M.GROUPS, end=str(d.date())); C = z["C"]; e = z["group"].isin(M.EQ).values; m = np.log(C).diff().clip(-.25, .25).where(z["elig"] & e).mean(1); sd = m.rolling(60, min_periods=40).std(); u = (m.rolling(60, min_periods=48).sum() / (sd.shift(60) * np.sqrt(60))).iloc[-1]; bad += abs(u - ms.loc[d]) > 1e-6
        print(f"truncation of the world gauge: 6 random evenings, {bad} different")
    else:
        a, b = sys.argv[3:5]; mk = X.SETS[s][0]; q = D.panel(mk); C_ = q["C"]; W = P.World([mk], {mk: D.features(mk)}); G = F7.gate(W, D.gauge()); i0 = W.dates.searchsorted(pd.Timestamp(a)); i1 = W.dates.searchsorted(pd.Timestamp(b), side="right")
        C_ = C_.loc[:b]; V_ = D.us_value().loc[:b] if mk == "us" else None; E_ = q["elig"].loc[:b].values; g_ = pd.Series(G[:, 0], W.dates).reindex(C_.index).values; t0 = C_.index.get_loc(W.dates[i0]); t1 = len(C_); cuts = np.linspace(t0, t1, 33).astype(int)
        with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex: E = [e for _, o in sorted(ex.map(evenings, list(zip(cuts[:-1], cuts[1:]))), key=lambda z: z[0]) for e in o]
        eq, inv, tr = W.go(F7.book(W, G, **X.RULE), start=a, end=b); desk = RB.Desk(); Of, Cl, Cf = W.pan["Of"], W.pan["Cl"], W.pan["Cf"]
        for q, t in enumerate(range(i0, i1)): desk.morning(t, Of[t], np.isfinite(Cl[t])); desk.night(t, Cf[t], E[q])
        A = {(h, j, d1, xo) for h, j, d1, xo, _ in desk.trades}; Bk = {(int(x.k), int(x.j), int(x.d1), int(x.xo)) for x in tr.itertuples() if x.xo > 0}; h = pd.Series(dict(desk.hist)); print(f"followed day by day, {s} {a} to {b}: {i1-i0} evenings, {len(A)} finished trades; the exam has {len(Bk)}; the same: {len(A & Bk)}; only here {len(A - Bk)}, only there {len(Bk - A)}; biggest difference of the two accounts {np.abs(h.values - eq.values[i0:i1]).max():.2e}")
