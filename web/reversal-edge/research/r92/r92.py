"""Round 92 (PREREG.md): the price parts of the live plan (Bader strategy's shape, Strategy A's shape) and the Fable swing on
2004-2012 (the Tadawul library) and, the same way, on 2013-2026 (the live Saudi panel).
Usage: RE_WORK=<work folder> python3 r92.py main | trunc
main   every rule, period, benchmark, stress test and neighbouring setting in the plan -> r92.json (and the printed r92.out)
trunc  the truncation test: six cut dates, the panel rebuilt from data up to the cut only -> r92_trunc.json (r92_trunc.out)"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("../../fable", "../tadawul"): sys.path.insert(0, os.path.join(HERE, _p))
import library as LB, swingbook as SBk
from engine import Book, first_touch
MODE = sys.argv[1] if len(sys.argv) > 1 else "main"; T0 = time.time()
say = lambda *a: print(*a, flush=True)

RULES = {"Bader shape": dict(kind="plan", zl=-2.62, wl=-2.08, gate=-1.18, hold=40, slots=5, w=.05, per_day=None),
         "Strategy A shape": dict(kind="plan", zl=-2.22, wl=-1.87, gate=-1.18, hold=40, slots=10, w=.025, per_day=2),
         "Fable swing": dict(kind="swing", line=-2.5, target=0.0, cap=40, slots=12, per_day=1, base=1 / 48)}
NEIGH = {"Bader shape": [("daily line -2.37", dict(zl=-2.37)), ("daily line -2.87", dict(zl=-2.87)), ("weekly line -1.83", dict(wl=-1.83)),
                         ("weekly line -2.33", dict(wl=-2.33)), ("market gate -0.93", dict(gate=-.93)), ("market gate -1.43", dict(gate=-1.43)),
                         ("hold 30", dict(hold=30)), ("hold 50", dict(hold=50))],
         "Strategy A shape": [("daily line -1.97", dict(zl=-1.97)), ("daily line -2.47", dict(zl=-2.47)), ("weekly line -1.62", dict(wl=-1.62)),
                              ("weekly line -2.12", dict(wl=-2.12)), ("market gate -0.93", dict(gate=-.93)), ("market gate -1.43", dict(gate=-1.43)),
                              ("hold 30", dict(hold=30)), ("hold 50", dict(hold=50))],
         "Fable swing": [("line -2.25", dict(line=-2.25)), ("line -2.75", dict(line=-2.75)), ("sell at -0.5", dict(target=-.5)), ("sell at +0.5", dict(target=.5)),
                         ("at most 30 sessions", dict(cap=30)), ("at most 60 sessions", dict(cap=60)), ("2 buys a day", dict(per_day=2)),
                         ("8 slots of 3.1%", dict(slots=8, base=1 / 32)), ("16 slots of 1.6%", dict(slots=16, base=1 / 64))]}
LIB_ERAS = {"2004-12": ("2004-01-01", "2012-12-31"), "2004-06": ("2004-01-01", "2006-12-31"), "2007-09": ("2007-01-01", "2009-12-31"), "2010-12": ("2010-01-01", "2012-12-31")}
YAH_ERAS = {"2013-19": ("2013-01-01", "2019-12-31"), "2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31"), "2013-26": ("2013-01-01", "2026-12-31")}
CUTS = ["2005-06-30", "2006-03-31", "2008-06-30", "2008-11-30", "2011-08-31", "2012-06-30"]


def perf(eq, a, b):
    """growth a year (calendar years: before 2006 Tadawul traded 6 days a week, so a fixed 250 sessions a year would be wrong),
    worst drawdown, return per drawdown, worst calendar year."""
    x = eq.loc[a:b].dropna()
    if len(x) < 20: return dict(cagr=np.nan, dd=np.nan, ratio=np.nan, worst_year=np.nan)
    yrs = (x.index[-1] - x.index[0]).days / 365.25; cagr = (x.iloc[-1] / x.iloc[0]) ** (1 / yrs) - 1; dd = float(-(x / x.cummax() - 1).min())
    r = x.pct_change().dropna(); yr = (1 + r).groupby(r.index.year).prod() - 1
    return dict(cagr=float(cagr), dd=dd, ratio=float(cagr / dd) if dd > 0 else np.nan, worst_year=float(yr.min()))


def sig(B, zl, wl, gate):
    """price-only signals: first daily close at or below zl, or first weekly close at or below wl, market momentum at or below gate, liquid."""
    ZF = first_touch(B.ZC, zl).values
    wf = first_touch(B.ZW, wl); ix = np.searchsorted(B.dates.values, wf.index.values)
    W = np.zeros((B.T, B.N), bool); W[ix] = wf.reindex(columns=B.cols).fillna(False).values
    return (ZF | W) & (np.nan_to_num(B.MS, nan=9.) <= gate)[:, None] & B.EL


def run(B, r, start, side=.002, late=0):
    """-> (account curve, trades table with i, j, d1, xo, w, orders for the open after the last close: ({(signal i, j)} buys, {j} sales)).
    A position still held at the end has xo >= T; for the plan rules a buy ordered at the last close is in the table with d1 = T."""
    i0 = int(np.searchsorted(B.dates.values, np.datetime64(start)))
    if r["kind"] == "plan":
        SH = B.shadow(sig(B, r["zl"], r["wl"], r["gate"]), hold=r["hold"]); SH = SH[SH.i >= i0].reset_index(drop=True)
        PL = B.plan(SH, slots=r["slots"], per_day=r["per_day"]); PL["w"] = r["w"]
        eq = B.account(PL, w=r["w"], side=side, cash=False, late=late); tk = PL[PL.taken][["i", "j", "d1", "xo", "w"]].reset_index(drop=True)
        return eq, tk, ({(int(i), int(j)) for i, j, d1 in zip(tk.i, tk.j, tk.d1) if d1 == B.T}, {int(j) for j, xo in zip(tk.j, tk.xo) if xo == B.T})
    wp = {2: (r["line"], r["target"], r["cap"], 1.0), 3: (r["line"], r["target"], r["cap"], 2.0)}
    eq, TR, OR = SBk.simulate(B, wplan=wp, slots=r["slots"], per_day=r["per_day"], base=r["base"], start=start, side=side, cash=False, late=late, want_orders=True)
    tk = TR.rename(columns={"ex": "xo"})[["i", "j", "d1", "xo", "w"]]
    op = pd.DataFrame([(h["i"], h["j"], h["d1"], B.T + 10 ** 6, h["w"]) for h in OR["held"]], columns=["i", "j", "d1", "xo", "w"])
    tk = pd.concat([tk, op], ignore_index=True).astype({"i": "int64", "j": "int64", "d1": "int64", "xo": "int64", "w": float}).sort_values(["d1", "i"]).reset_index(drop=True)
    return eq, tk, ({(int(OR["i"]), int(b["j"])) for b in OR["buys"]}, {int(j) for j, _ in OR["sells"]})


def tstats(B, tk, a, b, side=.002):
    d = B.dates; done = tk[tk.xo < B.T]; y = d[np.minimum(done.d1.values, B.T - 1)]; m = (y >= pd.Timestamp(a)) & (y <= pd.Timestamp(b)) & (done.d1.values < B.T)
    x = done[m]; yrs = (min(pd.Timestamp(b), d[-1]) - pd.Timestamp(a)).days / 365.25
    if not len(x): return dict(n=0, per_year=0.0, win=None, avg=None, worst=None, held=None)
    net = np.array([B.Of[o, j] / B.Of[e, j] - 1 - 2 * side for e, o, j in zip(x.d1, x.xo, x.j)])
    return dict(n=int(len(x)), per_year=len(x) / yrs, win=float((net > 0).mean()), avg=float(net.mean()), worst=float(net.min()), held=float((x.xo - x.d1).mean()))


def random_curves(B, tk, n=200, seed=92, side=.002):
    """the rule's own buy days, sizes and holding times; a random liquid stock not already held instead of the signalled one."""
    rng = np.random.default_rng(seed); out = []; T = B.T; Of = B.Of; EL = B.EL; tk = tk.sort_values(["d1", "i"]).reset_index(drop=True)
    for _ in range(n):
        held = []; rows = []
        for i, d1, xo, w in zip(tk.i.values, tk.d1.values, tk.xo.values, tk.w.values):
            held = [(j, x) for j, x in held if x > d1]; hj = {j for j, _ in held}
            c = [j for j in np.where(EL[i])[0] if j not in hj and (d1 >= T or (np.isfinite(Of[d1, j]) and Of[d1, j] > 0))]
            if not c: continue
            j = int(c[rng.integers(len(c))]); held.append((j, xo)); rows.append((i, j, d1, xo, w))
        PL = pd.DataFrame(rows, columns=["i", "j", "d1", "xo", "w"]); PL["taken"] = True
        out.append(B.account(PL, side=side, cash=False))
    return out


def basket(B):
    el = pd.DataFrame(B.EL, index=B.dates, columns=B.cols).shift(1, fill_value=False)
    return (1 + np.expm1(B.r).where(el).mean(1).fillna(0)).cumprod()


def library_book(end="2012-12-31"):
    P = LB.panel(start="2001-01-01", end=end); return Book(C=P["C"], O=P["O"], elig=P["elig"], week="W-THU"), P


if MODE == "main":
    import saudi
    BL, PLB = library_book(); say(f"library panel: {BL.N} stocks (4180 in 3 pieces), {BL.dates[0].date()} to {BL.dates[-1].date()}, {BL.T} sessions; "
                                  f"liquid stocks a day, median by year: " + ", ".join(f"{y} {int(v)}" for y, v in pd.Series(BL.EL.sum(1), index=BL.dates).groupby(BL.dates.year).median().items() if y >= 2004))
    BY, _PB = saudi.load(); say(f"Saudi live panel: {BY.N} stocks, {BY.dates[0].date()} to {BY.dates[-1].date()} | loaded in {time.time() - T0:.0f}s")
    for B in (BL, BY):                                               # code check: the price-only signal builder equals the engine's own at the live lines
        assert (sig(B, -2.62, -2.08, -1.18) == B.signals(use_pm=False, use_ml=False, use_loss=False)).all()
    SETS = {"2004-2012 (library)": (BL, LIB_ERAS, "2004-01-01"), "2013-2026 (Yahoo)": (BY, YAH_ERAS, "2013-01-01")}
    OUT = dict(meta=dict(library_stocks=int(BL.N), library_sessions=int(BL.T), yahoo_stocks=int(BY.N), yahoo_last=str(BY.dates[-1].date())), sets={})
    fmt = lambda o: f"{100 * o['cagr']:+5.1f}% / {100 * o['dd']:4.1f}% ({o['ratio']:5.2f})" if np.isfinite(o["cagr"]) else "n/a"
    for sname, (B, ERAS, start) in SETS.items():
        S = OUT["sets"][sname] = dict(rules={}, basket={}); bk = basket(B); S["basket"] = {e: perf(bk, a, b) for e, (a, b) in ERAS.items()}
        say(f"\n=== {sname}: growth a year / worst drawdown (return per drawdown); 0.4% round trip; idle money earning nothing")
        say(f"{'equal-weight basket (owning the market)':44s} " + " | ".join(f"{e} {fmt(S['basket'][e])}" for e in ERAS))
        for rn, r in RULES.items():
            eq, tk, _ = run(B, r, start); R = S["rules"][rn] = dict(main={e: perf(eq, a, b) for e, (a, b) in ERAS.items()}, trades={e: tstats(B, tk, a, b) for e, (a, b) in ERAS.items()},
                                                               open_at_end=int((tk.xo >= B.T).sum()))
            chk = B.account(tk.assign(taken=True), side=.002, cash=False); R["replay_gap"] = float((chk - eq).abs().max())   # the trades table rebuilds the curve
            say(f"{rn:44s} " + " | ".join(f"{e} {fmt(R['main'][e])}" for e in ERAS) + f"   [curve rebuilt from trades: max gap {R['replay_gap']:.1e}]")
            say(" " * 45 + " | ".join(f"{e}: {t['n']} trades ({t['per_year']:.1f}/yr), {100 * (t['win'] or 0):.0f}% win, {100 * (t['avg'] or 0):+.1f}%, worst {100 * (t['worst'] or 0):+.1f}%, held {t['held'] or 0:.0f}"
                                         for e, t in R["trades"].items()))
            if B is BL:                                                   # trades that used a stand-in price (library only)
                no_o = PLB["no_open"].reindex(columns=B.cols).values; trd = PLB["traded"].reindex(columns=B.cols).values; u = {"buy_no_open": 0, "sell_no_open": 0, "buy_no_trade": 0, "sell_no_trade": 0}
                for d1, xo, j in zip(tk.d1, tk.xo, tk.j):
                    if d1 < B.T: u["buy_no_open"] += int(no_o[d1, j]); u["buy_no_trade"] += int(not trd[d1, j])
                    if xo < B.T: u["sell_no_open"] += int(no_o[xo, j]); u["sell_no_trade"] += int(not trd[xo, j])
                R["stand_in_prices"] = u; say(" " * 45 + f"stand-in prices: {u['buy_no_open']} buys and {u['sell_no_open']} sales with no open in the file (the close used); "
                                                       f"{u['buy_no_trade']} buys and {u['sell_no_trade']} sales on a day the stock did not trade (last price used)")
            t1 = time.time(); rc = random_curves(B, tk); R["random"] = {}
            for e, (a, b) in ERAS.items():
                g = np.array([perf(c, a, b)["cagr"] for c in rc]); R["random"][e] = dict(median=float(np.nanmedian(g)), p10=float(np.nanpercentile(g, 10)), p90=float(np.nanpercentile(g, 90)),
                                                                                          beaten=float(np.mean(g < R["main"][e]["cagr"])))
            say(" " * 45 + "random picks (200 draws): " + " | ".join(f"{e} median {100 * v['median']:+.1f}% (10-90%: {100 * v['p10']:+.1f} to {100 * v['p90']:+.1f}), rule beats {100 * v['beaten']:.0f}%"
                                                                   for e, v in R["random"].items()) + f"  [{time.time() - t1:.0f}s]")
            R["stress"] = {}
            for nm, kw in (("0.8% round trip", dict(side=.004)), ("one session late", dict(late=1))):
                e2, _, _ = run(B, r, start, **kw); R["stress"][nm] = {e: perf(e2, a, b) for e, (a, b) in ERAS.items()}
                say(f"   {nm:41s} " + " | ".join(f"{e} {fmt(R['stress'][nm][e])}" for e in ERAS))
            R["neighbours"] = {}
            for nm, kw in NEIGH[rn]:
                e2, _, _ = run(B, {**r, **kw}, start); R["neighbours"][nm] = {e: perf(e2, a, b) for e, (a, b) in ERAS.items()}
                say(f"   {nm:41s} " + " | ".join(f"{e} {fmt(R['neighbours'][nm][e])}" for e in ERAS))
            if B is BL:                                                   # every sell-off in 2004-12
                E, eid = B.episodes(ms_gate=-1.18); i0 = int(np.searchsorted(B.dates.values, np.datetime64("2004-01-01"))); rows = []
                for k, (s, l, dp, n) in enumerate(zip(E.start, E["last"], E.depth, E.n)):
                    if s < i0: continue
                    e_ = (E.start.values[k + 1] - 1) if k + 1 < len(E) else B.T - 1
                    rows.append(dict(start=str(B.dates[s].date()), last=str(B.dates[l].date()), until=str(B.dates[e_].date()), depth=float(dp), sessions=int(n),
                                     account=float(eq.iloc[e_] / eq.iloc[s - 1] - 1), basket=float(bk.iloc[e_] / bk.iloc[s - 1] - 1),
                                     buys=int(((tk.d1 >= s) & (tk.d1 <= e_)).sum())))
                R["selloffs"] = rows
            say(f"   [{rn} done, {time.time() - T0:.0f}s]")
    # the plan's pass rules
    V = OUT["verdicts"] = {}; L_, Y_ = OUT["sets"]["2004-2012 (library)"]["rules"], OUT["sets"]["2013-2026 (Yahoo)"]["rules"]
    say("\n=== verdicts (pass rules fixed in PREREG.md)")
    for rn in RULES:
        m = L_[rn]["main"]; c1 = m["2004-12"]["cagr"] > 0; c2 = L_[rn]["random"]["2004-12"]["beaten"] >= .9
        c3 = sum(m[e]["cagr"] > 0 for e in ("2004-06", "2007-09", "2010-12")) >= 2
        nb = [v["2004-12"]["cagr"] > 0 for v in L_[rn]["neighbours"].values()]
        c4 = L_[rn]["stress"]["0.8% round trip"]["2004-12"]["cagr"] > 0 and L_[rn]["stress"]["one session late"]["2004-12"]["cagr"] > 0 and np.mean(nb) >= .75
        ry = Y_[rn]["main"]["2013-26"]["ratio"]; rl = m["2004-12"]["ratio"]; c5 = (rl >= .5 * ry) if ry > 0 else (rl > ry)
        weak = [not c2, not c3, not c5]
        v = "HOLDS" if all((c1, c2, c3, c4, c5)) else "HOLDS WITH A WEAKNESS" if (c1 and c4 and sum(weak) == 1) else "DOES NOT HOLD"
        V[rn] = dict(makes_money=bool(c1), beats_chance=bool(c2), holds_in_parts=bool(c3), survives_stress=bool(c4), neighbours_positive=f"{sum(nb)} of {len(nb)}",
                     not_far_worse=bool(c5), ratio_2004_12=rl, ratio_2013_26=ry, verdict=v)
        say(f"{rn:18s} {v:22s} | makes money {c1} | picks beat chance {c2} ({100 * L_[rn]['random']['2004-12']['beaten']:.0f}% of draws) | parts {c3} | stress {c4} "
            f"(neighbours {sum(nb)} of {len(nb)} positive) | ratio {rl:.2f} vs 2013-26 {ry:.2f}: {c5}")
    json.dump(OUT, open(os.path.join(HERE, "r92.json"), "w"), indent=1, default=float); say(f"\nsaved r92.json ({time.time() - T0:.0f}s)")

def canon(B, tk, orders, k):
    """the book as known after the close of session k: every buy at an open up to k with its sale open (or 'held'), and the orders
    for the open after k (buys as (signal date, stock), sales as stock)."""
    x = tk[tk.d1 <= k]
    book = set(zip(B.dates[x.i.values].date, B.cols[x.j.values], B.dates[x.d1.values].date, [str(B.dates[o].date()) if o <= k else "held" for o in x.xo.values]))
    return book, {(B.dates[i].date(), B.cols[j]) for i, j in orders[0]}, {B.cols[j] for j in orders[1]}


if MODE == "trunc":
    BF, _ = library_book(); full = {rn: run(BF, r, "2004-01-01") for rn, r in RULES.items()}
    wk = BF.dates.to_period("W-THU"); last_of_week = pd.Series(BF.dates, index=BF.dates).groupby(wk).transform("max").values == BF.dates.values
    swp = lambda r: {2: (r["line"], r["target"], r["cap"], 1.0), 3: (r["line"], r["target"], r["cap"], 2.0)}
    OUT = []; allok = True
    for c in CUTS:
        k = int(np.where(last_of_week & (BF.dates <= pd.Timestamp(c)))[0][-1]); cut = BF.dates[k]
        BT, _ = library_book(end=str(cut.date())); Tt = BT.T; ok_dates = bool(Tt == k + 1 and (BT.dates == BF.dates[:Tt]).all()); jf = [BF.cols.get_loc(s) for s in BT.cols]
        res = dict(cut=str(cut.date()), sessions=int(Tt), same_dates=ok_dates, rules={})
        for rn, r in RULES.items():
            eq_t, tk_t, or_t = run(BT, r, "2004-01-01"); eq_f, tk_f, _ = full[rn]
            or_f = ({(int(i), int(j)) for i, j, d1 in zip(tk_f.i, tk_f.j, tk_f.d1) if d1 == k + 1}, {int(j) for j, xo in zip(tk_f.j, tk_f.xo) if xo == k + 1})
            a_book, a_buy, a_sell = canon(BF, tk_f, or_f, k); b_book, b_buy, b_sell = canon(BT, tk_t, or_t, k)
            gap = float(np.abs(eq_t.values - eq_f.values[:Tt]).max())
            if r["kind"] == "plan": St = sig(BT, r["zl"], r["wl"], r["gate"]); Sf = sig(BF, r["zl"], r["wl"], r["gate"])[:Tt]
            else: St = SBk.candidates(BT, swp(r)); Sf = SBk.candidates(BF, swp(r))[:Tt]
            sig_ok = bool((St == Sf[:, jf]).all() and not np.delete(Sf, jf, axis=1).any())
            same = (a_book == b_book, a_buy == b_buy, a_sell == b_sell); ok = all(same) and gap < 1e-9 and sig_ok and ok_dates; allok &= ok
            res["rules"][rn] = dict(book_full=len(a_book), book_cut=len(b_book), buy_orders=len(b_buy), sale_orders=len(b_sell), same_book=same[0], same_buy_orders=same[1],
                                    same_sale_orders=same[2], only_full=sorted(map(str, a_book - b_book))[:5], only_cut=sorted(map(str, b_book - a_book))[:5], curve_gap=gap,
                                    signals_same=sig_ok, ok=bool(ok))
            say(f"cut {cut.date()} | {rn:16s} | buys so far {len(a_book)} (cut run {len(b_book)}), same {same[0]} | orders for the next open: {len(b_buy)} buys, {len(b_sell)} sales, "
                f"same {same[1] and same[2]} | account curve gap {gap:.1e} | signals same {sig_ok} -> {'PASS' if ok else 'FAIL'}")
            if not all(same): say("   only in full:", sorted(map(str, a_book - b_book))[:5], "| only in cut:", sorted(map(str, b_book - a_book))[:5], "| orders:", a_buy ^ b_buy, a_sell ^ b_sell)
        OUT.append(res)
    say("truncation test:", "PASS at every cut" if allok else "FAIL (see above)")
    json.dump(dict(cuts=OUT, all_pass=bool(allok)), open(os.path.join(HERE, "r92_trunc.json"), "w"), indent=1, default=str)
