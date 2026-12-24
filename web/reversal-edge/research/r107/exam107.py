"""Round 107, THE EXAM (PREREG.md). One rule, fixed before any of this data was looked at.
python3 exam107.py <set>   sets: us | new | old | gulf | saudi | funds | mock (design years only: tests this file).   Everything but mock needs R107_OPEN=1."""
import data107 as D, lib107 as M, pool107 as P, final107 as F7, luck107 as LK, walk107 as WK, clean107 as CL, numpy as np, pandas as pd, sys, os, json, pickle, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
import sim106 as S
RULE = dict(per_day=3, per_day2=2); DRAWS = 200
ERAS = [("04-12", "2004-01-01", "2012-12-31"), ("13-19", "2013-01-01", "2019-12-31"), ("20-26", "2020-01-01", "2026-12-23"), ("23-26", "2023-01-01", "2026-12-23"), ("04-26", "2004-01-01", "2026-12-23")]
MOCK = [("04-08", "2004-01-01", "2008-12-31"), ("09-12", "2009-01-01", "2012-12-31"), ("13-19", "2013-01-01", "2019-12-31"), ("17-19", "2017-01-01", "2019-12-31"), ("04-19", "2004-01-01", "2019-12-31")]
SETS = dict(us=["us"], new=D.NEW, old=P.OLD, gulf=D.GULF, saudi=["saudi"], funds=["funds"], mock=["uk", "germany", "france", "switzerland"])
VAR = {"THE RULE": RULE, "calm half alone": dict(RULE, halves="calm"), "bad-weather half alone": dict(RULE, halves="bad"), "10 places of 10% and 10 of 5%": dict(RULE, slots=10, w=.10, slots2=10, w2=.05), "half the size (2.5% and 1.25%)": dict(RULE, w=.025, w2=.0125), "leaders by 12-1 months": dict(RULE, rk="mom12"), "longest hold 40": dict(RULE, cap=40)}


def num(eq, E): return {n: {k: float(v) for k, v in S.perf(eq, a, b).items()} for n, a, b in E}
def tnum(W, tr, E):
    d = W.dates[tr.d1.values]; o = {}
    for n, a, b in E: x = tr.net[(d >= a) & (d <= b)]; y = (pd.Timestamp(b) - max(pd.Timestamp(a), W.dates[0])).days / 365.25; o[n] = dict(n=len(x), per_year=len(x) / y, won=float((x > 0).mean()) if len(x) else np.nan, mean=float(x.mean()) if len(x) else np.nan)
    return o
def show(nm, q, t=None, inv=None, wide=36): return f"{nm:{wide}s}" + " ".join(f"{100*v['g']:+5.1f}/{100*v['dd']:4.1f}" for v in q.values()) + ("" if t is None else " | buys a year " + " ".join(f"{v['per_year']:4.0f}" for v in t.values()) + " | won " + " ".join(f"{100*v['won']:3.0f}" for v in t.values()) + " | mean trade " + " ".join(f"{100*v['mean']:+5.2f}" for v in t.values()))


def run(a):
    k, side, late = a; r = W_.go(F7.book(W_, G_, **k), side=side, late=late); return r


def held(W):
    """the list's own average, held all the time: every eligible share the same amount, evened out every day, no costs (known at yesterday's close)."""
    C = pd.DataFrame(W["C"], W.dates).ffill(); r = C.pct_change(fill_method=None).clip(-.9, 3); e = pd.DataFrame(W["el"], W.dates).shift(1, fill_value=False); return (1 + r.where(e).mean(1).fillna(0)).cumprod()


def fund(s, dates):
    f = os.path.join(M.DATA, "us_broad", s + ".csv"); d = CL.read(f); k, _ = CL.fix(d); return (d.close * k).reindex(dates).ffill().loc["2004":]


def luck(a): kind, seed = a; return kind, LK.swap(W_, TR_, POOL_[kind], seed)


if __name__ == "__main__":
    s = sys.argv[1]; E = MOCK if s == "mock" else ERAS
    if s != "mock" and not D.OPEN: raise SystemExit("the exam is closed: R107_OPEN is not set")
    if s == "mock" and D.OPEN: raise SystemExit("mock runs on the design years only")
    mks = SETS[s]
    with ProcessPoolExecutor(4) as ex: list(ex.map(D.features, mks))
    W_ = P.World(mks, {m: D.features(m) for m in mks}); G_ = F7.gate(W_, D.gauge()); O = dict(set=s, shares=len(W_.names), days=len(W_.dates), last=str(W_.dates[-1].date()))
    print(f"== {s}: {len(W_.names)} shares, {len(mks)} market(s), {W_.dates[0].date()} to {W_.dates[-1].date()} | one account, 20 places of 5% (calm) and 20 of 2.5% (bad weather), idle money earns nothing | growth a year / worst fall\n" + " " * 36 + " ".join(f"{e[0]:>10s}" for e in E)); FK = mp.get_context("fork")
    J = [(v, .002, 0) for v in VAR.values()] + [(RULE, .004, 0), (RULE, .002, 1)]; names = list(VAR) + ["THE RULE at 0.8% costs", "THE RULE a day late"]
    with ProcessPoolExecutor(4, mp_context=FK) as ex: R = dict(zip(names, ex.map(run, J)))
    O["lines"] = {}
    for n in names: q, t = num(R[n][0], E), tnum(W_, R[n][2], E); O["lines"][n] = dict(acc=q, trades=t, use=float(R[n][1].loc[E[0][1]:].mean())); print(show(n, q, t) + f" | in use {100*O['lines'][n]['use']:.0f}%")
    H = held(W_); O["held"] = num(H, E); print(show("the list's average, always held", O["held"]))
    if s in ("us", "mock"):
        for f in ("SPY", "RSP"):
            x = fund(f, W_.dates); O[f] = num(x if D.OPEN else x.loc[:M.CUT], E); print(show(f"{f} (index fund), always held", O[f]))
    eq, inv, TR_ = R["THE RULE"]; TR_ = TR_.copy(); TR_["xe"] = np.where(TR_.xo > 0, TR_.xo, len(W_.dates) - 1); el = W_["el"]; POOL_ = {"any share": el, "any leader": el & (W_["mom6"] >= .8)}; yr = W_.dates[TR_.d1.values]
    f = lambda x: np.array([np.nansum((x * TR_.w.values)[(yr >= a) & (yr <= b)]) for _, a, b in E]); me = f(TR_.net.values)
    with ProcessPoolExecutor(4, mp_context=FK) as ex: Q = list(ex.map(luck, [(k, z) for k in POOL_ for z in range(DRAWS)], chunksize=10))
    O["luck"] = {}
    for k in POOL_: x = np.array([f(v) for kk, v in Q if kk == k]); O["luck"][k] = dict(beats={e[0]: float((x[:, i] < me[i]).mean()) for i, e in enumerate(E)}, mean={e[0]: float(x[:, i].mean()) for i, e in enumerate(E)}, best={e[0]: float(x[:, i].max()) for i, e in enumerate(E)}); print(f"against luck, {k:12s} same days, same holding time: money made (rule | middle draw | best of {DRAWS}) " + "  ".join(f"{e[0]}: {100*me[i]:+.0f} | {100*np.median(x[:, i]):+.0f} | {100*x[:, i].max():+.0f} beats {100*(x[:, i] < me[i]).mean():.1f}%" for i, e in enumerate(E)))
    O["made"] = {e[0]: float(me[i]) for i, e in enumerate(E)}
    with ProcessPoolExecutor(4, mp_context=FK) as ex: NB = list(ex.map(run, [(g, c, 0) for c in (.002, .004) for g in WK.GRID], chunksize=3))
    n = len(WK.GRID); O["neighbours"] = {}; first = str(max(2008, int(R["THE RULE"][0].dropna().index[0].year) + 4))
    for ci, c in enumerate((.002, .004)):
        eqs = [NB[ci * n + i][0] for i in range(n)]; pf = [num(e, E) for e in eqs]; O["neighbours"][f"{2*c:.3f}"] = {e[0]: dict(up=float(np.mean([p[e[0]]["g"] > 0 for p in pf])), mid=float(np.nanmedian([p[e[0]]["g"] for p in pf])), lo=float(np.nanmin([p[e[0]]["g"] for p in pf])), hi=float(np.nanmax([p[e[0]]["g"] for p in pf])), fall_mid=float(np.nanmedian([p[e[0]]["dd"] for p in pf])), fall_max=float(np.nanmax([p[e[0]]["dd"] for p in pf]))) for e in E}
        print(f"54 neighbours at {200*c:.1f}%: " + "  ".join(f"{k}: {100*v['up']:.0f}% above 0, {100*v['lo']:+.1f} to {100*v['hi']:+.1f}, middle {100*v['mid']:+.1f}/{100*v['fall_mid']:.1f}" for k, v in O["neighbours"][f"{2*c:.3f}"].items()))
        X = pd.DataFrame(dict(enumerate(eqs))).dropna(); r = X.pct_change().fillna(0); w = pd.Series(0., X.index); ch = {}
        for Y in range(int(first), X.index[-1].year + 1): past = X.loc[:f"{Y-1}-12-31"]; q = [S.perf(past[k], str(X.index[0].date()), f"{Y-1}-12-31")["ratio"] for k in X]; k = int(np.nanargmax(q)); ch[Y] = "/".join(str(WK.GRID[k][z]) for z in ("entry", "line", "sell", "cap")); m = X.index.year == Y; w[m] = r.loc[m, k]
        wf = (1 + w.loc[first:]).cumprod(); O.setdefault("rechoice", {})[f"{2*c:.3f}"] = dict(acc=num(wf, E), chosen=ch); print(show(f"settings re-chosen every January ({200*c:.1f}%)", O["rechoice"][f"{2*c:.3f}"]["acc"]) + (" | " + " ".join(f"{a}:{b}" for a, b in ch.items()) if c == .002 else ""))
    TR_["stock"] = [W_.names[j] for j in TR_.j]; TR_["buy"] = yr; TR_["sell"] = [W_.dates[x] if x > 0 else pd.NaT for x in TR_.xo]; TR_["market"] = [x.split(":")[0] for x in TR_.stock]; x = TR_.net; O["tails"] = dict(q={str(p): float(x.quantile(p)) for p in (.01, .05, .25, .5, .75, .95, .99)}, without_best=float(x[x < x.quantile(.99)].mean()))
    print("best trades: " + "; ".join(f"{a.stock} {a.buy.date()} {100*a.net:+.0f}%" for a in TR_.nlargest(10, "net").itertuples()) + "\nworst trades: " + "; ".join(f"{a.stock} {a.buy.date()} {100*a.net:+.0f}%" for a in TR_.nsmallest(10, "net").itertuples()) + f"\nmean trade {100*x.mean():+.2f}%, without the best 1%: {100*O['tails']['without_best']:+.2f}%, middle {100*x.median():+.2f}%")
    y = eq.dropna().resample("YE").last().pct_change(); y.iloc[0] = eq.dropna().resample("YE").last().iloc[0] - 1; O["years"] = {str(t.year): float(v) for t, v in y.items()}; print("by year: " + " ".join(f"{k}:{100*v:+.0f}" for k, v in O["years"].items()))
    if len(mks) > 1:
        O["markets"] = {m: {e[0]: dict(n=int(((TR_.market == m) & (yr >= e[1]) & (yr <= e[2])).sum()), mean=float(TR_.net[(TR_.market == m) & (yr >= e[1]) & (yr <= e[2])].mean())) for e in E} for m in mks}
    out = os.path.join(D.ROOT, "exam_" + s + ".pkl"); pickle.dump(dict(O=O, eq={n: R[n][0] for n in names}, inv=inv, trades=TR_, held=H), open(out, "wb")); json.dump(O, open(out.replace(".pkl", ".json"), "w"), indent=1)
