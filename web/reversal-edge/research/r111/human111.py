"""Round 111, information only: what if a person does not follow every order? Nothing in the rule is changed or chosen from this.
The by-hand desk of round 109 (the one that reproduces the test trade by trade) on the complete list, 2004-26, at the three sizes:
missed evenings (no order at all that day; a sale waits until the next evening that is seen and still says sell, or the 20 sessions are over), single buys missed, a yearly holiday, fewer days a week.
python3 human111.py"""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import json, world111 as W1, rebound109 as RB, pool107 as P, numpy as np, pandas as pd, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
SIZE = {"1x": (.05, .025), "1.5x": (.075, .0375), "2x": (.10, .05)}; PER = [("04-12", "2004-01-01", "2012-12-31"), ("13-19", "2013-01-01", "2019-12-31"), ("20-26", "2020-01-01", "2026-12-31"), ("04-26", "2004-01-01", "2026-12-31")]


class Person(RB.Desk):
    def __init__(s, *a, rng=None, miss=0., skip=0., **k): super().__init__(*a, **k); s.rng, s.miss, s.skip, s.orders = rng, miss, skip, []
    def night(s, day, Cl, e, away=False):
        if away or (s.miss and s.rng.random() < s.miss):                                                       # not looked tonight: the book is valued, the clock runs, no order is written
            s.eq = s.cash + sum(p["sh"] * Cl[j] for h in (0, 1) for j, p in s.pos[h].items()); s.hist.append((day, s.eq)); s.orders.append((0, 0))
            for h in (0, 1):
                for p in s.pos[h].values(): p["n"] += 1
            return
        super().night(day, Cl, e)
        if s.skip: s.buys = tuple([j for j in b if s.rng.random() >= s.skip] for b in s.buys)
        s.orders.append((sum(map(len, s.buys)), sum(map(len, s.sells))))


def run(a):
    nm, size, seed, kw = a; kw = dict(kw); days, hol = kw.pop("days", None), kw.pop("holiday", False); d = Person((8, 20), SIZE[size], rng=np.random.default_rng(seed), **kw)
    for q, t in enumerate(range(I0, I1)): D = W.dates[t]; d.morning(t, Of[t], np.isfinite(Cl[t])); d.night(t, Cf[t], E[q], away=(days is not None and D.dayofweek not in days) or (hol and D.month == 7 and D.day <= 21))
    h = pd.Series(dict(d.hist)); h.index = W.dates[h.index]; o = {}
    for p, x, y in PER: z = h.loc[x:y]; z = z / h.loc[:x].iloc[-1] if len(h.loc[:x]) else z; o[p] = (float((z.iloc[-1] / (z.iloc[0] if p in ("04-12", "04-26") else 1)) ** (365.25 / (z.index[-1] - z.index[0]).days) - 1), float((1 - z / z.cummax()).max()))
    tr = [x[4] for x in d.trades]; return nm, size, seed, o, len(tr) / 22.98, float(np.mean([x > 0 for x in tr])), float(np.mean(tr)), d.orders


if __name__ == "__main__":
    F_ = W1.panel(20e6, "2002-01-01", W1.END); W = P.World(["us"], {"us": F_}); I0, I1 = W.dates.searchsorted(pd.Timestamp("2004-01-02")), len(W.dates); Of, Cl, Cf = W.pan["Of"], W.pan["Cl"], W.pan["Cf"]; col = [n[3:] for n in W.names]; g = lambda k: F_[k].reindex(index=W.dates, columns=col).values
    el, z3, S, mom, MS = g("el").astype(bool), g("z3").astype("float32"), g("S").astype("float32"), g("mom6"), F_["MS"].reindex(W.dates).values; E = [dict(weather=MS[t], world=9., el=el[t], z3=z3[t], S=S[t], up=pd.Series(np.where(el[t], mom[t], np.nan)).rank(pct=True).values.astype("float32")) for t in range(I0, I1)]
    J = [("every order", {})] + [(f"{int(100*p)} of 100 evenings missed", dict(miss=p)) for p in (.1, .2, .33, .5)] + [(f"{int(100*p)} of 100 buys missed", dict(skip=p)) for p in (.25, .5)] + [("holiday: 1-21 July of every year, no order", dict(holiday=True)), ("orders only after the closes of Mon, Wed, Fri", dict(days={0, 2, 4})), ("orders only after the closes of Sun-Thu, Riyadh office days (Mon-Thu closes)", dict(days={0, 1, 2, 3})), ("orders once a week, after Friday's close", dict(days={4}))]
    jobs = [(nm, z, s, kw) for nm, kw in J for z in SIZE for s in (range(40) if ("miss" in kw or "skip" in kw) else [0])]
    with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex: R = list(ex.map(run, jobs, chunksize=4))
    print(f"{'growth a year / worst fall; 40 draws: middle (lowest to highest growth; deepest fall)':84s}" + "".join(f"{p[0]:>36s}" for p in PER) + " | trades a year, won, mean")
    out = {}
    for z, nm in sorted(dict.fromkeys((r[1], r[0]) for r in R), key=lambda k: list(SIZE).index(k[0])):
        q = [r for r in R if r[0] == nm and r[1] == z]; s = ""
        for p, *_ in PER: gr, dd = [100 * r[3][p][0] for r in q], [100 * r[3][p][1] for r in q]; s += f"{np.median(gr):+7.1f}/{np.median(dd):4.1f}" + (f" ({min(gr):+5.1f} to {max(gr):+5.1f}; {max(dd):4.1f})" if len(q) > 1 else " " * 24)
        out.setdefault(z, {})[nm] = [round(float(np.median([r[3]["04-26"][0] for r in q])), 5), round(float(np.median([r[3]["04-26"][1] for r in q])), 5), round(max(r[3]["04-26"][1] for r in q), 5)]
        print(f"{nm + ', ' + z:84s}" + s + f" | {np.median([r[4] for r in q]):4.0f} {100*np.median([r[5] for r in q]):3.0f}% {100*np.median([r[6] for r in q]):+.2f}%")
    o = np.array([r for r in R if r[0] == "every order" and r[1] == "1.5x"][0][7]); n = o.sum(1); wk = pd.Series(n, W.dates[I0:I1]).resample("W-FRI").sum()
    print(f"\nthe work, 2004-26: evenings {len(n)}; with no order {100*np.mean(n == 0):.0f}%, one {100*np.mean(n == 1):.0f}%, two or three {100*np.mean((n >= 2) & (n <= 3)):.0f}%, four or more {100*np.mean(n >= 4):.0f}%; most in one evening {n.max()}; orders a week {n.mean()*5:.1f}; weeks without any order {100*np.mean(wk == 0):.0f}%"); json.dump(dict(since="2004-01-02", sizes=out, none=round(float(np.mean(n == 0)), 3), week=round(float(n.mean() * 5), 2), most=int(n.max()), emptyweeks=round(float(np.mean(wk == 0)), 3)), open(os.path.join(H, "human111.json"), "w"), indent=0)
