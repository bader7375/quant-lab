"""Round 106 (PREREG.md): the Leaders book, a calm-weather engine for the money that waits while Strategy A waits for storms.
Usage: RE_WORK=<work folder> python3 r106.py design      the final rule on the 2001-2019 library (2004-19), neighbours, weekdays, stress, random picks
                             python3 r106.py trunc-lib   truncation test on the library (data cut, features, models, weather and trades rebuilt)
                             python3 r106.py d2          the live panel, 2013-19 only: data check and the one open choice (loss-makers out or not)
                             python3 r106.py confirm     2020-26, once
Needs <work>/r106/{panel.pkl, rank_long.parquet} (data106.py, rank106.py) and, for d2 and confirm, <work>/r100_snapshot.pkl (r100/r100data.py)."""
import os, sys, json, itertools, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("../../fable", "."): sys.path.insert(0, os.path.join(HERE, _p))
import leaders as L, sim106 as S
from engine import Book
WORK = os.environ.get("RE_WORK", ""); OUT = os.path.join(WORK, "r106")
DES = [("2004-08", "2004-01-01", "2008-12-31"), ("2009-12", "2009-01-01", "2012-12-31"), ("2013-16", "2013-01-01", "2016-12-31"), ("2017-19", "2017-01-01", "2019-12-31")]
CON = [("2013-19", "2013-01-01", "2019-12-31"), ("2020-26", "2020-01-01", "2026-12-31"), ("2020-22", "2020-01-01", "2022-12-31"), ("2023-26", "2023-01-01", "2026-12-31")]


def library_book(rank="long", end=None, PN=None, R=None):
    PN = pickle.load(open(f"{OUT}/panel.pkl", "rb")) if PN is None else PN; R = pd.read_parquet(f"{OUT}/rank_{rank}.parquet") if R is None else R
    C = PN["C"] if end is None else PN["C"].loc[:end]; al = lambda x: x.reindex(index=C.index, columns=C.columns)
    s = al(R.pivot(index="date", columns="sym", values="pred")); el = al(PN["elig"]).fillna(False).astype(bool)
    B = Book(C=C, O=al(PN["O"]), elig=el, week="W-THU", pct=s.where(el).rank(axis=1, pct=True)); B._fall = None; return B


def live_book(end=None):
    import importlib; sys.path.insert(0, os.path.join(HERE, "../r104")); D = importlib.import_module("r104data"); B, X = D.live(end=end); B._fall = None; return B, X


def row(eq, tr, per, k=None):
    o = {}
    for lab, a, b in per:
        p = S.perf(eq, a, b); o[lab] = dict(g=round(float(p["g"]), 4), dd=round(float(p["dd"]), 4), ratio=round(float(p["ratio"]), 2), w12=round(float(p["w12"]), 3))
    return o


def show(lab, eq, tr, per, dates, k=1):
    o = row(eq, tr, per); s = f"{lab:52s}" + "".join(f" | {n} {v['g']*100:+5.1f}% / {v['dd']*100:4.1f}% ({v['ratio']:4.2f})" for n, v in o.items())
    if tr is not None:
        t = tr[tr.k == k] if (tr.k == k).any() else tr; y0, y1 = pd.Timestamp(per[0][1]), min(pd.Timestamp(per[-1][2]), dates[-1]); dd = dates[t.d1.values]; m = (dd >= y0) & (dd <= y1); n = m.sum() / ((y1 - y0).days / 365.25)
        s += f" | {n:4.0f} buys/yr, {100*(t.net[m] > 0).mean():.0f}% won, avg {100*t.net[m].mean():+.1f}%"; o["trades"] = dict(per_year=round(float(n), 1), won=round(float((t.net[m] > 0).mean()), 3), avg=round(float(t.net[m].mean()), 4))
    print(s, flush=True); return o


def variants():
    v = {"8 places": dict(slots=8, w=.75 / 8), "12 places": dict(slots=12, w=.75 / 12), "15 places": dict(slots=15, w=.05), "buy line 85%": dict(buy=.85), "buy line 95%": dict(buy=.95), "sell line 40%": dict(sell=.4), "sell line 60%": dict(sell=.6), "sell line 30%": dict(sell=.3),
         "calm line -0.3": dict(calm=-.3), "calm line -0.9": dict(calm=-.9), "storm line -1.18": dict(calm=-1.18), "brake -1.25": dict(fast=-1.25), "brake -2.0": dict(fast=-2.), "no brake": dict(fast=None)}
    for k, n in enumerate(("1st", "2nd", "3rd", "4th")): v[f"decide at the week's {n} close"] = dict(day=k)
    return v


def suite(B, A, per, start, loss=None, res=None, st=True):
    """the rule, each engine alone, shares, neighbours, weekdays, stress."""
    d = B.dates; res = {} if res is None else res; go = lambda e, **k: L.run(B, e, start=start, **k)
    e, _, t, _ = go([A]); res["A alone"] = show("Strategy A alone (25%)", e, None, per, d)
    e, _, t, _ = go([L.engine(B, loss=loss)]); res["Leaders alone"] = show("Leaders alone (75%)", e, t, per, d, 0)
    e, inv, t, miss = go([A, L.engine(B, loss=loss)]); res["RULE"] = show("RULE: A + Leaders 10 x 7.5%", e, t, per, d); rule = (e, inv, t)
    for sh in (.25, .50): e, _, t, _ = go([A, L.engine(B, loss=loss, w=sh / 10)]); res[f"A + Leaders {sh:.0%}"] = show(f"A + Leaders at {sh:.0%} (10 x {sh*10:.1f}%)", e, t, per, d)
    e, _, t, _ = go([A, L.engine(B, loss=loss, when=np.ones(B.T, bool))]); res["daily"] = show("decide every day", e, t, per, d)
    print("-- neighbours")
    for nm, kw in variants().items():
        e, _, t, _ = go([A, L.engine(B, loss=loss, **kw)]); res[nm] = show(nm, e, t, per, d)
    print("-- stress"); e, _, t, _ = go([A, L.engine(B, loss=loss)], side=.004); res["costs 0.8%"] = show("costs 0.8% a round trip", e, t, per, d); e, _, t, _ = go([A, L.engine(B, loss=loss)], late=1); res["a day late"] = show("every trade a day late", e, t, per, d)
    return res, rule


def random_books(B, per, start, n=200, seed=106, loss=None):
    """the same Leaders book choosing by a random score instead of the ranker (scores drift slowly, so names stay for weeks as the ranker's do)."""
    rng = np.random.default_rng(seed); a = .97; out = {p[0]: [] for p in per}; T, N = B.T, B.N; real = row(L.run(B, [L.engine(B, loss=loss)], start=start)[0], None, per)
    for _ in range(n):
        e = rng.standard_normal((T, N)); x = np.empty((T, N)); x[0] = e[0]
        for t in range(1, T): x[t] = a * x[t - 1] + np.sqrt(1 - a * a) * e[t]
        q = row(L.run(B, [L.engine(B, score=x, loss=loss)], start=start)[0], None, per)
        for p in out: out[p].append((q[p]["g"], q[p]["dd"]))
    o = {}
    for p, v in out.items():
        v = np.array(v); o[p] = dict(beats=round(float((v[:, 0] < real[p]["g"]).mean()), 3), median=round(float(np.median(v[:, 0])), 4), p10=round(float(np.quantile(v[:, 0], .1)), 4), p90=round(float(np.quantile(v[:, 0], .9)), 4), fall=round(float(np.median(v[:, 1])), 4), ours=real[p]["g"])
        print(f"   {p}: ours {real[p]['g']*100:+.1f}% a year, random picks {o[p]['median']*100:+.1f}% ({o[p]['p10']*100:+.1f} to {o[p]['p90']*100:+.1f}), beats {o[p]['beats']*100:.0f}% of {n}", flush=True)
    return o


def rechoice(B, A, per, start, first, loss=None):
    """every year the setting with the best growth / worst fall in all earlier years is used for the next year (54 settings)."""
    G = {}
    for n, (a, b), (c, f) in itertools.product((8, 10, 15), ((.9, .5), (.9, .3), (.85, .5)), ((-.59, -1.5), (-.59, None), (-.9, -1.5), (-1.18, None), (-1.18, -1.5), (-.3, -1.5))): G[(n, a, b, c, f)] = L.run(B, [A, L.engine(B, loss=loss, slots=n, w=.75 / n, buy=a, sell=b, calm=c, fast=f)], start=start)[0]
    R = pd.DataFrame({i: g.pct_change() for i, g in enumerate(G.values())}); parts, picks = [], {}
    for y in range(first, B.dates[-1].year + 1):
        sc = {i: S.perf(g, start, f"{y-1}-12-31")["ratio"] for i, g in enumerate(G.values())}; b = max(sc, key=lambda i: (sc[i] if np.isfinite(sc[i]) else -9)); picks[y] = str(list(G)[b]); parts.append(R[b].loc[str(y)])
    w = (1 + pd.concat(parts).fillna(0)).cumprod(); o = row(w, None, per); al = {p[0]: sorted(S.perf(g, p[1], p[2])["g"] for g in G.values()) for p in per}
    for p in o: print(f"   {p}: yearly re-choice {o[p]['g']*100:+.1f}% / {o[p]['dd']*100:.1f}% | all {len(G)} settings: worst {al[p][0]*100:+.1f}%, middle {al[p][len(G)//2]*100:+.1f}%, best {al[p][-1]*100:+.1f}%")
    return dict(perf=o, picks=picks, worst={p: round(float(v[0]), 4) for p, v in al.items()}, middle={p: round(float(v[len(v) // 2]), 4) for p, v in al.items()})


def key(B, t):
    """trades as (stock, signal date, buy date, sale date or None, engine) - comparable between a cut and a full run."""
    d = B.dates; return {(str(B.cols[r.j]), str(d[r.i].date()), str(d[r.d1].date()), str(d[r.xo].date()) if r.xo >= 0 else None, int(r.k)) for r in t.itertuples()}


def same_until(B, full, cut, part):
    """every trade bought by the cut must be identical; a trade sold after the cut (or at the first open after it) is still open in the cut run."""
    c = str(pd.Timestamp(cut).date()); a = {(s, i, b, x if x is not None and x <= c else None, k) for s, i, b, x, k in key(B, full) if b <= c}; b = {(s, i, b_, x, k) for s, i, b_, x, k in part}
    return a == b, len(a), len(a ^ b)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "design":
        B = library_book(); A = L.strategy_a(B, gated=False); print("== the library, 2004-19 (price only; ranker trained on everything since 2002)")
        res, (e, inv, t) = suite(B, A, DES, "2004-01-01"); print("-- random picks (Leaders alone)"); res["random"] = random_books(B, DES, "2004-01-01", n=200); print("-- yearly re-choice from 2007"); res["rechoice"] = rechoice(B, A, [("2007-12", "2007-01-01", "2012-12-31"), ("2013-19", "2013-01-01", "2019-12-31")], "2004-01-01", 2007)
        o = L.out_days(B); m = B.dates >= "2004-01-01"; o = o[m]; print(f"-- IN on {100*(~o).mean():.0f}% of days; told to go to cash {((o[1:]) & (~o[:-1])).sum()/16:.1f} times a year; invested on average {100*inv.loc['2004':].sum(axis=1).mean():.0f}%")
        q = t[(t.k == 1)]; gap = B.Of[q.d1.values, q.j.values] / B.Cf[q.i.values, q.j.values] - 1; print(f"-- buys that would open at or near the daily limit (+9% or more above the signal close): {100*(gap >= .09).mean():.1f}%; more than +3%: {100*(gap >= .03).mean():.1f}%")
        json.dump(res, open(f"{OUT}/r106_design.json", "w"), indent=1)
    if mode in ("d2", "confirm"):
        B, X = live_book(end="2019-12-31" if mode == "d2" else None); A = L.strategy_a(B, gated=True); per = [("2013-16", "2013-01-01", "2016-12-31"), ("2017-19", "2017-01-01", "2019-12-31"), ("2013-19", "2013-01-01", "2019-12-31")]
    if mode == "d2":
        print("== the live panel, 2013-19 only"); res = {}
        for nm, ls in (("all liquid stocks", None), ("loss-makers left out", B.LOSS)): e, inv, t, _ = L.run(B, [A, L.engine(B, loss=ls)]); res[nm] = show("A + Leaders 75%, " + nm, e, t, per, B.dates)
        e, _, _, _ = L.run(B, [A]); res["A alone"] = show("Strategy A alone", e, None, per, B.dates)
        a, b = res["all liquid stocks"], res["loss-makers left out"]; res["leave_out_losses"] = all(b[p]["ratio"] > a[p]["ratio"] for p in ("2013-16", "2017-19")); c = b if res["leave_out_losses"] else a
        res["data_check"] = c["2013-19"]["g"] >= .05 and c["2013-19"]["dd"] <= .25; print("leave loss-makers out:", res["leave_out_losses"], "| data check:", "passed" if res["data_check"] else "FAILED: stop"); json.dump(res, open(f"{OUT}/r106_d2.json", "w"), indent=1)
    if mode == "confirm":
        D2 = json.load(open(f"{OUT}/r106_d2.json")); assert D2["data_check"], "the data check failed: 2020-26 stays closed"
        ls = B.LOSS if D2["leave_out_losses"] else None; print("== the live panel, 2020-26 opened; loss-makers left out:", D2["leave_out_losses"])
        res, (e, inv, t) = suite(B, A, CON, "2013-01-01", loss=ls); print("-- random picks (Leaders alone)"); res["random"] = random_books(B, CON, "2013-01-01", n=200, loss=ls); print("-- yearly re-choice from 2016"); res["rechoice"] = rechoice(B, A, CON[1:], "2013-01-01", 2016, loss=ls)
        res["trunc"] = {}
        for cut in ("2021-06-30", "2025-06-30"):
            Bc, _ = live_book(end=cut); ec, _, tc, _ = L.run(Bc, [L.strategy_a(Bc, gated=True), L.engine(Bc, loss=Bc.LOSS if ls is not None else None)]); ok, n, bad = same_until(B, t, str(Bc.dates[-1].date()), key(Bc, tc)); res["trunc"][cut] = dict(trades=n, different=bad, identical=ok); print("-- truncation", cut, res["trunc"][cut])
        a, r = res["A alone"], res["RULE"]; nb = list(variants()); C1, C2 = "2020-26", "2023-26"; up = lambda x, p: x[p]["g"] - a[p]["g"]
        T = {"1 2020-26 growth and fall": up(r, C1) >= .05 and r[C1]["dd"] <= .20, "2 2023-26 growth and fall": up(r, C2) >= .03 and r[C2]["dd"] <= .20,
             "3 costs and late": all(up(res[k], C1) >= .03 and res[k][C2]["g"] > 0 for k in ("costs 0.8%", "a day late")), "4 neighbours": all(up(res[k], C1) >= .03 for k in nb) and sum(res[k][C1]["dd"] <= .22 for k in nb) >= 14,
             "5 random picks": res["random"][C1]["beats"] >= .90 and res["random"][C2]["beats"] >= .75, "6 truncation": all(v["identical"] for v in res["trunc"].values()), "7 yearly re-choice": res["rechoice"]["perf"][C1]["g"] > a[C1]["g"]}
        res["tests"] = {k: bool(v) for k, v in T.items()}; res["PASS"] = bool(all(T.values())); print("\n".join(f"  {k}: {'holds' if v else 'FAILS'}" for k, v in T.items())); print("PASS" if res["PASS"] else "FAIL")
        ix = (1 + pd.Series(e).pct_change().fillna(0)); res["by_year"] = {int(y): round(float(v.prod() - 1), 4) for y, v in ix.groupby(ix.index.year)}; print("by year:", res["by_year"]); json.dump(res, open(f"{OUT}/r106_confirm.json", "w"), indent=1)
        e.rename("eq").to_csv(f"{OUT}/r106_equity.csv"); q = t.copy(); d = B.dates; json.dump(dict(asof=str(d[-1].date()), trades=[(str(d[x.i].date()), str(B.cols[x.j]), str(d[x.d1].date()), round(float(x.entry), 6), str(d[x.xo].date()) if x.xo >= 0 else None, round(float(x.net), 6), int(x.k)) for x in q.itertuples()]), open(f"{OUT}/r106_trades.json", "w"))
