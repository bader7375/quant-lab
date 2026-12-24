"""Round 108: the lab. Everything here uses data that round 107 already opened (US, 18 new and 21 old countries, 2004-26). Nothing here is proof; it only helps to choose ONE safer version,
which is then tested once on US shares before 2003 (closed until PREREG.md of this round is written).
Quality of a version = its growth after shrinking (or stretching) it until its worst fall of 2004-26 is 15%: 'g@15'. The same for the middle one of its three worst falls by period: 'g@avg'."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r107")); os.environ["R107_OPEN"] = "1"
import data107 as D, pool107 as P, final107 as F7, exam107 as X7, lib107 as M, clean107 as CL, numpy as np, pandas as pd, pickle, multiprocessing as mp
import sim106 as S
from concurrent.futures import ProcessPoolExecutor
SETS = dict(us=["us"], new=D.NEW, old=P.OLD); ERAS = [("04-12", "2004-01-01", "2012-12-31"), ("13-19", "2013-01-01", "2019-12-31"), ("20-26", "2020-01-01", "2026-12-23"), ("04-26", "2004-01-01", "2026-12-23")]


def world(s):
    W = P.World(SETS[s], {m: D.features(m) for m in SETS[s]}); G = F7.gate(W, D.gauge()); mk = np.array([n.split(":")[0] for n in W.names]); al = {}
    C = pd.DataFrame(W["C"], W.dates).ffill(); r = C.pct_change(fill_method=None).clip(-.9, 3).values; el = np.roll(W["el"], 1, 0); el[0] = False; W.r = np.nan_to_num(r).astype("float32")
    for i, m in enumerate(W.mks): j = W.mk == i; x = np.where(el[:, j], r[:, j], np.nan); al[m] = pd.Series(np.nan_to_num(np.nanmean(np.where(np.isfinite(x).any(1)[:, None], x, 0.), 1)), W.dates)
    W.avg = pd.DataFrame(al); sp = lambda q: q[W.mks].values[:, W.mk].astype("float32")
    for k in (10, 20): v = W.avg.replace(0, np.nan).rolling(k, min_periods=k // 2).std(); W.A[f"mv{k}"] = sp(v.ffill()); W.A[f"mr{k}"] = sp((v / v.rolling(750, min_periods=250).median()).ffill())
    lr = pd.DataFrame(np.log1p(np.where(np.abs(r) > .25, np.sign(r) * .25, r)), W.dates); W.A["v10"] = lr.rolling(10, min_periods=7).std().values.astype("float32"); W.A["v20"] = lr.rolling(20, min_periods=14).std().values.astype("float32"); return W, G


def measure(eq):
    e = eq.dropna(); o = {n: S.perf(eq, a, b) for n, a, b in ERAS}; r = e.pct_change().dropna(); d = np.log(e).resample("ME").last().diff().dropna(); f = lambda lim: scaled(r, lim); w = [o[n]["dd"] for n in ("04-12", "13-19", "20-26")]
    return o, d.mean() / d.std() * 12 ** .5, f(.15), np.mean(w)


def scaled(r, lim):
    lo, hi = .05, 6.
    for _ in range(30):
        k = (lo + hi) / 2; e = (1 + k * r).cumprod(); dd = (1 - e / e.cummax()).max(); lo, hi = (k, hi) if dd < lim else (lo, k)
    e = (1 + k * r).cumprod(); return e.iloc[-1] ** (365.25 / (e.index[-1] - e.index[0]).days) - 1


def line(nm, eq, tr=None, inv=None, wide=58):
    o, sh, g, w = measure(eq); y = 22.97; return f"{nm:{wide}s}" + " ".join(f"{100*v['g']:+5.1f}/{100*v['dd']:4.1f}" for v in o.values()) + f" | Sharpe {sh:4.2f} g@15 {100*g:+5.1f} fall avg {100*w:4.1f}" + ("" if tr is None else f" | {len(tr)/y:3.0f}/y {100*(tr.net>0).mean():2.0f}% {100*tr.net.mean():+5.2f}%") + ("" if inv is None else f" use {100*float(inv.loc['2004':].mean()):2.0f}%")


def book(W, G, entry=-1.5, line=.8, sell=1., cap=20, slots=20, w=.05, per_day=3, storm=-2.22, w2=.025, slots2=20, per_day2=2, calm=-.59, halves="both", c_and=None, b_and=None, size=None, size2=None, sell_turn=None, rank=None, storm_ms=None, cap2=None, sellb=None):
    """round 107's book with places to change one thing at a time."""
    z3 = W["z3"]; ok = W["MS"] > calm; x = z3 > sell; e = []
    if halves in ("both", "calm"):
        c = ok & (G > calm) & (W["mom6"] >= line) & (z3 <= entry); c = c if c_and is None else c & c_and(W, G); xx = x if sell_turn is None else x | (~ok & (z3 > sell_turn)); e.append(W.eng(c, W["mom6"] if rank is None else rank(W), cap, slots=slots, w=w, per_day=per_day, exit=xx, **({} if size is None else dict(size=np.nan_to_num(w * size(W), nan=0.)))))
    if halves in ("both", "bad"):
        c = np.isfinite(W["MS"]) & ~ok & (W["S"] <= storm); c = c if b_and is None else c & b_and(W, G); c = c if storm_ms is None else c & (W["MS"] <= storm_ms); e.append(W.eng(c, -W["S"], cap2 or cap, slots=slots2, w=w2, per_day=per_day2, exit=x if sellb is None else z3 > sellb, **({} if size2 is None else dict(size=np.nan_to_num(w2 * size2(W), nan=0.)))))
    return e


def job(a): nm, k, side, late = a; r = _W.go(book(_W, _G, **V_[k]), side=side, late=late); return nm, line(nm, *([r[0], r[2], r[1]]))
def table(s, V, side=.002, late=0, workers=2, raw=False):
    global _W, _G, V_
    _W, _G = world(s); V_ = V
    with ProcessPoolExecutor(workers, mp_context=mp.get_context("fork")) as ex: R = list(ex.map(job, [(k, k, side, late) for k in V]))
    print(f"== {s}: {len(_W.names)} shares\n" + " " * 58 + " ".join(f"{e[0]:>10s}" for e in ERAS) + "\n" + "\n".join(x for _, x in R), flush=True)
