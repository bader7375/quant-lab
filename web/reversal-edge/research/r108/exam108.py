"""Round 108, THE EXAM (PREREG.md of this round): the rebound rule on the 100 most traded US shares, in years that no test of this project has touched (1980 to May 2003), and in 36 other countries from 2001 to May 2003.
python3 exam108.py usold | wold | mock     (mock = US 2004-12, opened data, the same code path; the first two need R108_OPEN=1)"""
import lab108 as L, stress108 as ST, data107 as D, strict107 as ST2, clean107 as CL, pool107 as P, luck107 as LK, walk107 as WK, exam107 as X7, lib107 as M, numpy as np, pandas as pd, sys, os, json, pickle, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
import sim106 as S
sys.path.insert(0, os.path.join(L.HERE, "../edge26"))
ERAS = dict(usold=[("80-89", "1980-01-01", "1989-12-31"), ("90-99", "1990-01-01", "1999-12-31"), ("00-03", "2000-01-01", "2003-05-31"), ("80-03", "1980-01-01", "2003-05-31")], wold=[("2001", "2001-01-01", "2001-12-31"), ("02-03", "2002-01-01", "2003-05-31"), ("01-03", "2001-01-01", "2003-05-31")], mock=[("04-06", "2004-01-01", "2006-12-31"), ("07-09", "2007-01-01", "2009-12-31"), ("10-12", "2010-01-01", "2012-12-31"), ("04-12", "2004-01-01", "2012-12-31")])
RANGE = dict(usold=("1970-01-01", "2003-05-31", "1978-01-01"), wold=("1995-01-01", "2003-05-31", "2000-01-01"), mock=("2001-06-01", "2012-12-31", "2003-01-01")); DRAWS = 200
V = {"THE RULE": {}, "calm half alone": dict(halves="calm"), "bad-weather half alone": dict(halves="bad"), "10 places of 10% and 10 of 5%": dict(slots=10, w=.10, slots2=10, w2=.05), "leaders by 12-1 months": "mom12", "longest hold 40": dict(cap=40)}


def wold(m):
    d = os.path.join(D.ST, "new", m) if m in D.NEW else [d for d in D.glob.glob(f"{L.D.R7.W}/*/{m}") + D.glob.glob(f"{L.D.R7.W}/{m}") if os.path.isdir(d)][0]
    q = ST2.panel(d, drop=D.DROP, end="2003-05-31"); return m, None if q is None or q["elig"].loc["2001":].sum(1).max() < 10 else P.readings(*(q[k] for k in ("C", "O", "H", "L", "V", "elig")))
def world(s, top=100):
    a, b, st = RANGE[s]
    if s == "wold":
        with ProcessPoolExecutor(3) as ex: X = {m: x for m, x in ex.map(wold, D.NEW + P.OLD) if x is not None}
    else: X = {"us": ST.panel((), 1e6 if s == "usold" else 20e6, top, start=a, end=b)}
    W = P.World(list(X), X, start=st); W.pan["Of"] = W.pan["Cf"]; return W          # every trade is made at the CLOSE of the next session
def run(a):
    k, side, late = a; w = W_; o = dict(side=side, late=late, start=E[-1][1], end=E[-1][2]); kw = k if isinstance(k, dict) else V[k]
    if kw == "mom12": w.A["mom6"], keep = w.A["mom12"], w.A["mom6"]; r = w.go(L.book(w, FREE), **o); w.A["mom6"] = keep; return r
    return w.go(L.book(w, FREE, **kw), **o)
def luck(a): k, z = a; return k, LK.swap(W_, TR_, POOL_[k], z)
def other(a): s, n = a; W = world(s, n); F = np.full((len(W.dates), 1), 9.); return n, W.go(L.book(W, F), start=ERAS[s][-1][1], end=ERAS[s][-1][2]), W


if __name__ == "__main__":
    s = sys.argv[1]; E = ERAS[s]
    if s != "mock" and os.environ.get("R108_OPEN") != "1": raise SystemExit("the exam is closed: R108_OPEN is not set")
    W_ = world(s); FREE = np.full((len(W_.dates), 1), 9.); O = dict(set=s, shares=len(W_.names)); el = pd.DataFrame(W_["el"], W_.dates); FK = mp.get_context("fork"); n1 = el.sum(1)
    print(f"== {s}: {len(W_.names)} shares in the files, {len(W_.mks)} market(s) {'' if s != 'wold' else ' '.join(W_.mks)}; allowed on a middle day: " + ", ".join(f"{y}: {n1[n1.index.year == y].median():.0f}" for y in sorted(set(n1.loc[E[0][1]:].index.year))[::4 if s != 'wold' else 1]) + " | trades at the next close, own weather gauge, 0.4% a round trip, idle money earns nothing | growth a year / worst fall\n" + " " * 36 + " ".join(f"{e[0]:>10s}" for e in E))
    J = [(k, .002, 0) for k in V] + [("THE RULE", .004, 0), ("THE RULE", .002, 1), ("THE RULE", .0075, 0)]; nm = list(V) + ["THE RULE at 0.8% costs", "THE RULE one more day late", "THE RULE at 1.5% costs"]
    with ProcessPoolExecutor(4, mp_context=FK) as ex: R = dict(zip(nm, ex.map(run, J)))
    O["lines"] = {}
    for n in nm: q, t = X7.num(R[n][0], E), X7.tnum(W_, R[n][2], E); O["lines"][n] = dict(acc=q, trades=t); print(X7.show(n, q, t) + f" | in use {100*float(R[n][1].loc[E[0][1]:].mean()):.0f}%")
    if s != "wold":
        with ProcessPoolExecutor(2, max_tasks_per_child=1) as ex:
            for n, r, w in ex.map(other, [(s, 75), (s, 150), (s, 200), (s, None)]): q, t = X7.num(r[0], E), X7.tnum(w, r[2], E); O["lines"][f"list {n}"] = dict(acc=q, trades=t); print(X7.show(f"the {n} most traded" if n else "every allowed share", q, t))
    H = X7.held(W_); H = H.loc[E[-1][1]:E[-1][2]]; O["held"] = X7.num(H, E); print(X7.show("the list's average, always held", O["held"]))
    if s != "wold":
        import yf; f = os.path.join(D.ROOT, "bench"); os.makedirs(f, exist_ok=True)
        if not os.path.exists(f + "/VFINX.csv"): yf.daily("VFINX", f)
        d = CL.read(f + "/VFINX.csv"); k, _ = CL.fix(d); x = (d.close * k).loc[E[-1][1]:E[-1][2]]; O["fund"] = X7.num(x, E); print(X7.show("S&P 500 fund, always held", O["fund"]))
    eq, inv, TR_ = R["THE RULE"]; TR_ = TR_.copy(); TR_["xe"] = np.where(TR_.xo > 0, TR_.xo, int(np.searchsorted(W_.dates.values, np.datetime64(E[-1][2]), side="right")) - 1); POOL_ = {"any share": W_["el"], "any strong share": W_["el"] & (W_["mom6"] >= .8)}; yr = W_.dates[TR_.d1.values]
    f = lambda x: np.array([np.nansum((x * TR_.w.values)[(yr >= a) & (yr <= b)]) for _, a, b in E]); me = f(TR_.net.values)
    with ProcessPoolExecutor(4, mp_context=FK) as ex: Q = list(ex.map(luck, [(k, z) for k in POOL_ for z in range(DRAWS)], chunksize=10))
    O["luck"] = {}
    for k in POOL_: x = np.array([f(v) for kk, v in Q if kk == k]); O["luck"][k] = {e[0]: float((x[:, i] < me[i]).mean()) for i, e in enumerate(E)}; print(f"against luck, {k:16s} (same days, same holding time): money made, rule | middle draw | best of {DRAWS}  " + "  ".join(f"{e[0]}: {100*me[i]:+.0f} | {100*np.median(x[:, i]):+.0f} | {100*x[:, i].max():+.0f} beats {100*(x[:, i] < me[i]).mean():.1f}%" for i, e in enumerate(E)))
    with ProcessPoolExecutor(4, mp_context=FK) as ex: NB = [X7.num(r[0], E) for r in ex.map(run, [({k: g[k] for k in ("entry", "line", "sell", "cap")}, c, 0) for c in (.002, .004) for g in WK.GRID], chunksize=3)]
    n = len(WK.GRID); O["neighbours"] = {}
    for ci, c in enumerate((.002, .004)): p = NB[ci * n:(ci + 1) * n]; O["neighbours"][f"{2*c:.3f}"] = {e[0]: dict(up=float(np.mean([x[e[0]]["g"] > 0 for x in p])), lo=float(min(x[e[0]]["g"] for x in p)), mid=float(np.median([x[e[0]]["g"] for x in p])), hi=float(max(x[e[0]]["g"] for x in p)), fall=float(np.median([x[e[0]]["dd"] for x in p]))) for e in E}; print(f"54 neighbours at {200*c:.1f}%: " + "  ".join(f"{k}: {100*v['up']:.0f}% above 0, {100*v['lo']:+.1f} to {100*v['hi']:+.1f}, middle {100*v['mid']:+.1f}/{100*v['fall']:.1f}" for k, v in O["neighbours"][f"{2*c:.3f}"].items()))
    TR_["stock"] = [W_.names[j] for j in TR_.j]; TR_["buy"] = yr; x = TR_.net; g = lambda q: "; ".join(f"{a.stock} {a.buy.date()} {100*a.net:+.0f}%" for a in q.itertuples()); print("best trades: " + g(TR_.nlargest(8, "net")) + "\nworst trades: " + g(TR_.nsmallest(8, "net")) + f"\nmean trade {100*x.mean():+.2f}%, without the best 1%: {100*x[x < x.quantile(.99)].mean():+.2f}%, middle {100*x.median():+.2f}%")
    y = eq.dropna().resample("YE").last(); y = y / y.shift(1).fillna(1.) - 1; O["years"] = {str(t.year): float(v) for t, v in y.items()}; print("by year: " + " ".join(f"{k}:{100*v:+.0f}" for k, v in O["years"].items())); d = eq.dropna(); dd = d / d.cummax() - 1; k = []
    for _ in range(5): lo = dd.idxmin(); pk = d.loc[:lo].idxmax(); r = d.loc[lo:][d.loc[lo:] >= d[pk]]; k.append(f"{pk.date()} to {lo.date()} {100*dd[lo]:.1f}%, back {r.index[0].date() if len(r) else 'not yet'}"); dd.loc[pk:r.index[0] if len(r) else d.index[-1]] = 0
    print("worst falls: " + "; ".join(k))
    if s == "wold": mk = [x.split(":")[0] for x in TR_.stock]; q = TR_.groupby(mk).net.agg(["size", "mean"]).sort_values("mean", ascending=False); O["markets"] = {i: [int(a), float(b)] for i, a, b in q.itertuples()}; print("country by country, mean trade (number): " + ", ".join(f"{i} {100*b:+.2f}% ({a})" for i, a, b in q.itertuples()) + f" | above 0: {(q['mean'] > 0).sum()} of {len(q)}")
    pickle.dump(dict(O=O, eq={n: R[n][0] for n in nm}, inv=inv, trades=TR_, held=H), open(os.path.join(D.ROOT, f"exam108_{s}.pkl"), "wb")); json.dump(O, open(os.path.join(D.ROOT, f"exam108_{s}.json"), "w"), indent=1)
