"""Round 111, THE TEST (PREREG.md): the frozen Rebound 100 rule on the complete US list. Eight lines; nothing is chosen from this.
python3 exam111.py            needs long111_all.pkl or builds it (world111.long)"""
import world111 as W1, sys, os; H = W1.H
import lab108 as L, luck107 as LK, walk107 as WK, exam107 as X7, risk109 as RK, crash109 as C9, together108 as T, data107 as D, numpy as np, pandas as pd, json, pickle, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
import sim106 as S
END = W1.END; E = [("80-89", "1980-01-01", "1989-12-31"), ("90-99", "1990-01-01", "1999-12-31"), ("00-03", "2000-01-01", "2003-05-31"), ("04-12", "2004-01-01", "2012-12-31"), ("13-19", "2013-01-01", "2019-12-31"), ("20-26", "2020-01-01", END), ("23-26", "2023-01-01", END), ("04-26", "2004-01-01", END), ("80-26", "1980-01-01", END)]
E7 = [("72-79", "1972-01-01", "1979-12-31")]; SZ = {"1": dict(slots=8), "1.5": dict(slots=8, w=.075, w2=.0375), "2": dict(slots=8, w=.10, w2=.05)}; DRAWS = 200; FK = mp.get_context("fork")


def go(a):
    k, side, late, old = a; w = W7_ if old else W_; o = dict(start="1972-01-01", end="1979-12-31") if old else dict(start="1980-01-01", end=END); return w.go(L.book(w, W1.pearl(len(w.dates)), **(SZ[k] if isinstance(k, str) else {**SZ["1"], **k})), side=side, late=late, **o)
def luck(a): k, z = a; return k, LK.swap(W_, TR_, POOL_[k], z)
def named(W, t): t = t.copy(); t["buy"] = W.dates[t.d1.values]; t["out"] = [W.dates[x] if x > 0 else pd.NaT for x in t.xo]; t["stock"] = [W.names[j] for j in t.j]; return t


if __name__ == "__main__":
    W_, W7_ = W1.long("all"); el = pd.DataFrame(W_["el"], W_.dates).sum(1); mine, more = W1.files(); print(f"complete list: {len(W_.names)} shares that were ever near the 100; allowed on a middle day: " + ", ".join(f"{y}: {el[el.index.year == y].median():.0f}" for y in range(1980, 2027, 5)))
    J = [("1", .002, 0, 0), ("1", .004, 0, 0), ("1", .002, 1, 0), ("1", .0075, 0, 0), ("1.5", .002, 0, 0), ("2", .002, 0, 0), ("1", .002, 0, 1), ("1.5", .002, 0, 1), ("2", .002, 0, 1)]
    with ProcessPoolExecutor(3, mp_context=FK) as ex: R = dict(zip(J, ex.map(go, J)))
    old = pickle.load(open(RK.F, "rb")); O = {}; nm = {("1", .002, 0, 0): "THE RULE, normal size", ("1", .004, 0, 0): "costs 0.8%", ("1", .002, 1, 0): "a day late", ("1", .0075, 0, 0): "costs 1.5%", ("1.5", .002, 0, 0): "1.5 times the size", ("2", .002, 0, 0): "twice the size"}
    print("growth a year / worst fall".ljust(34) + " ".join(f"{e[0]:>10s}" for e in E))
    f = lambda e, EE=E: " ".join(f"{100*S.perf(e, a, b)['g']:+5.1f}/{100*S.perf(e, a, b)['dd']:4.1f}" for _, a, b in EE)
    for j, n in nm.items(): print(f"{n:34s}" + f(R[j][0])); O[n] = X7.num(R[j][0], E)
    for k, v in (("1", "8 x 5% + 20 x 2.5%"), ("1.5", "8 x 7.5% + 20 x 3.75%"), ("2", "8 x 10% + 20 x 5%")): print(f"{'my list from memory, ' + k + 'x':34s}" + f(old[(v, .002, 0)][0])); O["memory " + k] = X7.num(old[(v, .002, 0)][0], E)
    print("1972-79 (complete list): " + ", ".join(f"{k}x {f(R[(k, .002, 0, 1)][0], E7)}" for k in SZ))
    eq, inv, tr = R[J[0]]; TR = named(W_, tr); tn = X7.tnum(W_, tr, E); print("trades a year, won, mean: " + "; ".join(f"{k}: {v['per_year']:.0f}, {100*v['won']:.0f}%, {100*v['mean']:+.2f}%" for k, v in tn.items()) + f" | money in use 2004-26 {100*float(inv.loc['2004':].mean()):.0f}%, most {100*float(inv.max()):.0f}%")
    TR["new"] = [s[3:] in more for s in TR.stock]; X = TR[TR.buy >= "2004"]; seen = {}
    for a, b in (("1980", "2003-05-31"), ("2004", "2012"), ("2013", "2019"), ("2020", "2026"), ("2004", "2026")):
        q = TR[(TR.buy >= a) & (TR.buy <= (b if "-" in b else b + "-12-31"))]; m = [(len(x), 100 * x.net.mean(), 100 * (x.net > 0).mean()) if len(x) else (0, np.nan, np.nan) for x in (q[~q.new], q[q.new])]; seen[f"{a}-{b[:4]}"] = m[1]; print(f"  bought {a} to {b[:4]}: companies I knew {m[0][0]} trades, mean {m[0][1]:+.2f}%, {m[0][2]:.0f}% won | companies no test had seen {m[1][0]} trades, mean {m[1][1]:+.2f}%, {m[1][2]:.0f}% won")
    TR_ = tr[W_.dates[tr.d1.values] >= "2004-01-01"].copy(); TR_["xe"] = np.where(TR_.xo > 0, TR_.xo, len(W_.dates) - 1); POOL_ = {"any share of the 100": W_["el"], "any strong share of the 100": W_["el"] & (W_["mom6"] >= .8)}; me = float((TR_.net * TR_.w).sum()); beat = {}
    with ProcessPoolExecutor(4, mp_context=FK) as ex: Q = list(ex.map(luck, [(k, z) for k in POOL_ for z in range(DRAWS)], chunksize=10))
    for k in POOL_: x = np.array([np.nansum(v * TR_.w.values) for kk, v in Q if kk == k]); beat[k] = float((x < me).mean()); print(f"against luck, {k}: money made, rule {100*me:+.0f} points | middle draw {100*np.median(x):+.0f} | best of {DRAWS} {100*x.max():+.0f} | the rule beats {100*beat[k]:.1f}%")
    with ProcessPoolExecutor(4, mp_context=FK) as ex: NB = [X7.num(r[0], E) for r in ex.map(go, [({k: g[k] for k in ("entry", "line", "sell", "cap")}, .002, 0, 0) for g in WK.GRID], chunksize=2)]
    nb = {e[0]: [float(np.mean([x[e[0]]["g"] > 0 for x in NB])), *(float(f_([x[e[0]]["g"] for x in NB])) for f_ in (min, np.median, max)), float(np.median([x[e[0]]["dd"] for x in NB]))] for e in E}; print("54 neighbours: " + "; ".join(f"{k}: {100*v[0]:.0f}% above 0 ({100*v[1]:+.1f} to {100*v[3]:+.1f}, middle {100*v[2]:+.1f}/{100*v[4]:.1f})" for k, v in nb.items()))
    SA = C9.saudi(); us = {k: R[(k, .002, 0, 0)][0].dropna() for k in SZ}; PL = {"half A + Leaders 50%, half US 1.5x (careful)": ("L50", "1.5"), "half A + Leaders 75%, half US 2x (bold)": ("L75", "2"), "half A, half US 1.5x (no Leaders)": ("A", "1.5")}; pl = {}; o9 = {k: old[(v, .002, 0)][0] for k, v in C9.US.items()}
    for n, (s, k) in PL.items():
        for lab, u in (("complete list", us), ("list from memory", o9)): e = T.mix([(.5, SA[s]), (.5, u[k].loc["2003-12-31":])]); pl[n, lab] = X7.num(e, E[3:8]); print(f"{n:46s}{lab:18s}" + f(e, E[3:8]))
    g = lambda n, k: O[n][k]["g"]; r0 = O["THE RULE, normal size"]; P5 = ["80-89", "90-99", "00-03", "04-12", "13-19", "20-26", "23-26"]
    ok = [all(r0[k]["g"] > 0 for k in P5), r0["80-26"]["dd"] <= .20, tn["04-26"]["won"] >= .60 and tn["04-26"]["per_year"] >= 90, all(g(n, k) > 0 for n in ("costs 0.8%", "a day late") for k in ("04-26", "20-26")), min(beat.values()) >= .95, all(nb[k][0] >= .8 for k in ("04-12", "13-19", "20-26")), seen["2004-2026"][1] > 0, pl["half A + Leaders 50%, half US 1.5x (careful)", "complete list"]["04-26"]["dd"] <= .15 and pl["half A + Leaders 75%, half US 2x (bold)", "complete list"]["04-26"]["dd"] <= .20]
    print("\npass lines: " + ", ".join(f"{i+1}: {'yes' if x else 'NO'}" for i, x in enumerate(ok)) + f" -> {'ALL HOLD' if all(ok) else 'NOT ALL HOLD'}")
    t = TR.assign(m=TR.net * TR.w); print("best trades: " + "; ".join(f"{a.stock[3:]} {a.buy.date()} {100*a.net:+.0f}%" for a in t.nlargest(6, "net").itertuples()) + "\nworst trades: " + "; ".join(f"{a.stock[3:]} {a.buy.date()} {100*a.net:+.0f}%" for a in t.nsmallest(8, "net").itertuples())); d = eq.dropna(); dd = d / d.cummax() - 1; z = []
    for _ in range(6): lo = dd.idxmin(); pk = d.loc[:lo].idxmax(); r = d.loc[lo:][d.loc[lo:] >= d[pk]]; z.append(f"{pk.date()} to {lo.date()} {100*dd[lo]:.1f}%"); dd.loc[pk:r.index[0] if len(r) else d.index[-1]] = 0
    print("worst falls: " + "; ".join(z)); y = d.resample("YE").last(); y = y / y.shift(1).fillna(1.) - 1; print("by year: " + " ".join(f"{a.year}:{100*v:+.0f}" for a, v in y.items()))
    pickle.dump(dict(R={j: (e, i, named(W7_ if j[3] else W_, t)[["stock", "buy", "out", "net", "w", "k"]].reset_index(drop=True)) for j, (e, i, t) in R.items()}, ok=ok, beat=beat, nb=nb, seen=seen), open(os.path.join(D.ROOT, "exam111.pkl"), "wb")); json.dump(dict(ok=[bool(x) for x in ok], lines=O, trades=tn, beat=beat, neighbours=nb, unseen={k: list(map(float, v)) for k, v in seen.items()}), open(os.path.join(H, "exam111.json"), "w"), indent=1)
