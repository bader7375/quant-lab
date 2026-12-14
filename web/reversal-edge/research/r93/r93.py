"""Round 93 (PREREG.md): more signals, less risk, high reward - a price-only swing designed on 2004-2019.
Usage: RE_WORK=<work folder> python3 r93.py design | confirm | trunc
design   the 15 single changes on D1 (2004-12, library) and D2 (2013-19, live Saudi panel; every account stops at 2019-12-31),
         the keepers, their combinations, the size -> r93_design.json (printed: r93_design.out)
confirm  the chosen rule on 2020-26 and 2023-26 against B (the paper swing) and A (the price-only swing); stress; random picks
         -> r93_confirm.json (r93_confirm.out)
trunc    truncation test of the chosen rule: six cut dates in 2004-12, four in 2013-26 -> r93_trunc.json (r93_trunc.out)"""
import os, sys, json, time, itertools, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("../../fable", "../tadawul", "../r79"): sys.path.insert(0, os.path.join(HERE, _p))
import library as LB, swingbook as SBk, swingrule as SR
from engine import Book
from feat79 import feats
MODE = sys.argv[1] if len(sys.argv) > 1 else "design"; T0 = time.time(); say = lambda *a: print(*a, flush=True)

BASE = dict(line=-2.5, sline=None, target=0.0, cap=40, slots=12, per_day=1, base=1 / 48, deep_mult=2.0, weekly=None, liq=3e6, calm=False,
            turn=None, bounce=.04, fall=None, stop=None, eqrisk=False, resz=None, k=1.0)
CHANGES = {"1a weekly crosses too (-2.08)": dict(weekly=-2.08), "1b liquidity bar SAR 1m": dict(liq=1e6), "1c storm line -2.25": dict(sline=-2.25),
           "1d calm-weather dips in an uptrend": dict(calm=True),
           "2a 2 buys a day, 24 positions of half size": dict(per_day=2, slots=24, base=1 / 96), "2b 3 buys a day, 36 positions of a third": dict(per_day=3, slots=36, base=1 / 144),
           "3a deep-weather buys only after the market turned": dict(turn="deep"), "3b every buy only after the market turned": dict(turn="all"),
           "3c no buy after a 10-session market fall of 10%": dict(fall=.10), "3d no double size in deep weather": dict(deep_mult=1.0),
           "4a sell after a close 25% below the buy": dict(stop=.25), "4b equal risk (less in volatile stocks)": dict(eqrisk=True),
           "5a stock-specific fall 1.5 units or more": dict(resz=-1.5), "6a sell at stretch Z -0.5": dict(target=-.5), "6b sell at stretch Z +0.5": dict(target=.5)}
GROUP = {k: k[0] for k in CHANGES}
KS = [.5, .75, 1.0, 1.25, 1.5, 1.75, 2.0]
D1, D2 = ("2004-01-01", "2012-12-31"), ("2013-01-01", "2019-12-31")
CONF = {"2013-19": ("2013-01-01", "2019-12-31"), "2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31"), "2013-26": ("2013-01-01", "2026-12-31")}


def perf(eq, a, b):
    x = eq.loc[a:b].dropna()
    if len(x) < 20: return dict(cagr=np.nan, dd=np.nan, ratio=np.nan, worst_year=np.nan)
    yrs = (x.index[-1] - x.index[0]).days / 365.25; cagr = (x.iloc[-1] / x.iloc[0]) ** (1 / yrs) - 1; dd = float(-(x / x.cummax() - 1).min())
    r = x.pct_change().dropna(); yr = (1 + r).groupby(r.index.year).prod() - 1
    return dict(cagr=float(cagr), dd=dd, ratio=float(cagr / dd) if dd > 0 else np.nan, worst_year=float(yr.min()))


def turn_window(C, VAL, elig, bounce=.04, dd_req=-.10, look=20):
    """round 47's market-turn window (research/daily/opt7.market_turn), with the bounce as a setting; also the market index."""
    C = C.where(C > 0); r = np.log(C).diff().clip(-.25, .25); el = elig & (VAL.rolling(60, min_periods=20).median() >= 3e6) & C.notna()
    rr = r.where(el); n = el.sum(1).replace(0, np.nan); thin = n < 0.6 * n.rolling(60, min_periods=10).median().shift(1)
    idx = np.exp(rr.mean(1).fillna(0).cumsum()); dd = idx / idx.rolling(250, min_periods=120).max() - 1
    idx, dd = idx.where(~thin), dd.where(~thin); low20 = idx.rolling(20, min_periods=15).min()
    b = idx / low20 - 1; turn = (b >= bounce) & (dd.rolling(20, min_periods=15).min() <= dd_req)
    return (turn.astype(float).fillna(0).rolling(look, min_periods=1).max() > 0).values, idx


def tables(B, C, VAL, elig, EL1):
    """every extra table the changes need, from data up to each close. elig: the 3m eligibility (market measures); EL1: a function
    giving the liquid-stock table for a bar (in SAR)."""
    F = feats(B); X = dict(F); X["turn"] = {}; X["EL"] = {}
    for bnc in (.03, .04, .05): X["turn"][bnc], idx = turn_window(C, VAL, elig, bounce=bnc)
    fi = idx.ffill(); X["fall10"] = (fi / fi.shift(10) - 1).values
    X["ELf"] = EL1; X["wx"] = SBk.prep(B)["wx"]; return X


def EL_for(B, X, bar):
    if bar == 3e6: return B.EL
    if bar not in X["EL"]: X["EL"][bar] = X["ELf"](bar)
    return X["EL"][bar]


def kwargs(B, X, rule):
    T, N = B.T, B.N; wx = X["wx"]; sl = rule["sline"] if rule["sline"] is not None else rule["line"]
    wplan = {2: (sl, rule["target"], rule["cap"], 1.0), 3: (rule["line"], rule["target"], rule["cap"], rule["deep_mult"])}
    gate = np.ones((T, N), bool)
    if rule["calm"]:
        wplan.update({0: (rule["line"], -1.0, 20, .5), 1: (rule["line"], -1.0, 20, .5)})
        gate &= np.isin(wx, (2, 3))[:, None] | (X["up_stock"] & X["up_mkt"][:, None])
    tw = X["turn"][rule["bounce"]]
    if rule["turn"] == "deep": gate &= ((wx != 3) | tw)[:, None]
    if rule["turn"] == "all": gate &= tw[:, None]
    if rule["fall"]: gate &= ~(np.nan_to_num(X["fall10"], nan=0.) <= -rule["fall"])[:, None]
    if rule["resz"] is not None: gate &= np.nan_to_num(X["resZ"], nan=9.) <= rule["resz"]
    kw = dict(wplan=wplan, slots=int(rule["slots"]), per_day=int(rule["per_day"]), base=rule["base"] * rule["k"], gate=gate, maxexp=1.0, EL=EL_for(B, X, rule["liq"]))
    if rule["weekly"] is not None: kw["weekly"] = rule["weekly"]
    if rule["eqrisk"]: kw["wm"] = np.nan_to_num(np.clip(X["medvol"][:, None] / B.VOL, .5, 2), nan=1.0)
    if rule["stop"]:
        Cf, Of, s = B.Cf, B.Of, rule["stop"]; kw["xrule"] = dict(kind="hold", fn=lambda t, j, n: Cf[t, j] / Of[t - n + 1, j] - 1, thr=-s)
    return kw


def run(B, X, rule, start, end=None, side=.002, late=0, cash=False):
    """-> (curve, trades with i, j, d1, xo, w, ret (xo >= T: held at the end), orders) for a price-only rule."""
    eq, TR, OR = SBk.simulate(B, start=start, end=end, side=side, cash=cash, late=late, want_orders=True, **kwargs(B, X, rule))
    return eq, book_of(B, TR, OR), OR


def run_B(B, start, end=None, side=.002, late=0, cash=False):
    """B, the paper swing: the round 78 rule with the live gates (fable/swingrule.py)."""
    eq, TR, OR = SBk.simulate(B, gate=SR.gate(B), wplan=SR.WPLAN, slots=SR.SLOTS, per_day=SR.PER_DAY, base=SR.BASE, start=start, end=end, side=side, cash=cash, late=late, want_orders=True)
    return eq, book_of(B, TR, OR), OR


def book_of(B, TR, OR):
    tk = TR.rename(columns={"ex": "xo"})[["i", "j", "d1", "xo", "w", "ret"]]
    op = pd.DataFrame([(h["i"], h["j"], h["d1"], B.T + 10 ** 6, h["w"], np.nan) for h in OR["held"]], columns=["i", "j", "d1", "xo", "w", "ret"])
    return pd.concat([tk, op], ignore_index=True).astype({"i": "int64", "j": "int64", "d1": "int64", "xo": "int64", "w": float, "ret": float}).sort_values(["d1", "i"]).reset_index(drop=True)


def stats(B, tk, a, b):
    d = B.dates; y = d[np.minimum(tk.d1.values, B.T - 1)]; m = (y >= pd.Timestamp(a)) & (y <= pd.Timestamp(b)) & (tk.d1.values < B.T); x = tk[m]
    yrs = (min(pd.Timestamp(b), d[-1]) - pd.Timestamp(a)).days / 365.25; done = x[x.xo < B.T]; net = done.ret.values - .004
    ex = np.zeros(B.T)                                                       # the share of the account put in, by day (sizes at the buy)
    for d1, xo, w in zip(tk.d1.values, tk.xo.values, tk.w.values):
        if d1 < B.T: ex[d1:min(xo, B.T)] += w
    ia, ib = np.searchsorted(d.values, np.datetime64(a)), np.searchsorted(d.values, np.datetime64(b), side="right")
    return dict(n=int(len(x)), per_year=float(len(x) / yrs), win=float((net > 0).mean()) if len(done) else None, avg=float(net.mean()) if len(done) else None,
                worst=float(net.min()) if len(done) else None, held=float((done.xo - done.d1).mean()) if len(done) else None, most=float(ex[ia:ib].max()) if ib > ia else 0.0,
                avg_in=float(ex[ia:ib].mean()) if ib > ia else 0.0)


def rule_of(names, k=1.0):
    r = dict(BASE)
    for n in names: r.update(CHANGES[n])
    r["k"] = k; return r


fmt = lambda o: f"{100 * o['cagr']:+5.1f}% / {100 * o['dd']:4.1f}% ({o['ratio']:5.2f})" if o and np.isfinite(o["cagr"]) else "n/a"
fs = lambda s: f"{s['per_year']:4.1f}/yr, {100 * (s['win'] or 0):.0f}% win, {100 * (s['avg'] or 0):+.1f}%, worst {100 * (s['worst'] or 0):+.1f}%, most in {100 * s['most']:.0f}%"


def books(end_lib="2012-12-31"):
    import saudi
    P = LB.panel(start="2001-01-01", end=end_lib); BL = Book(C=P["C"], O=P["O"], elig=P["elig"], week="W-THU")
    el1 = lambda bar: LB.panel(start="2001-01-01", end=end_lib, minval=bar)["elig"].reindex(index=BL.dates, columns=BL.cols).fillna(False).values
    XL = tables(BL, P["C"], P["VAL"], P["elig"], el1)
    BY, PB = saudi.load(); PY = PB.P
    def ely(bar):
        C, V = PB.C, PY["VAL"].reindex(index=PB.dates, columns=PB.cols); return (C.notna() & (C.notna().cumsum() >= 120) & (V.rolling(60, min_periods=20).median() >= bar)).values
    XY = tables(BY, PY["C"].reindex(index=PB.dates, columns=PB.cols), PY["VAL"].reindex(index=PB.dates, columns=PB.cols), PY["elig"].reindex(index=PB.dates, columns=PB.cols), ely)
    assert (XY["turn"][.04] == np.asarray(PB.GATE, bool)).all(), "the turn window differs from the live pipeline's"      # code check
    return BL, XL, BY, XY, P, PB


if MODE == "design":
    BL, XL, BY, XY, P, PB = books(); say(f"books ready ({time.time() - T0:.0f}s): library {BL.N} stocks to {BL.dates[-1].date()}, Saudi live panel {BY.N} stocks to {BY.dates[-1].date()} (read to 2019-12-31 here)")
    OUT = dict(baselines={}, singles={}, combos={}, sizes={})
    def both(rule):
        e1, t1, _ = run(BL, XL, rule, D1[0]); e2, t2, _ = run(BY, XY, rule, D2[0], end=D2[1])
        return dict(D1=dict(perf=perf(e1, *D1), trades=stats(BL, t1, *D1)), D2=dict(perf=perf(e2, *D2), trades=stats(BY, t2, *D2)))
    A = both(rule_of([])); eB, tB, _ = run_B(BY, D2[0], end=D2[1]); Bd = dict(perf=perf(eB, *D2), trades=stats(BY, tB, *D2))
    OUT["baselines"] = dict(A=A, B_D2=Bd)
    say(f"\nA, the price-only swing: D1 2004-12 {fmt(A['D1']['perf'])} {fs(A['D1']['trades'])} | D2 2013-19 {fmt(A['D2']['perf'])} {fs(A['D2']['trades'])}")
    say(f"B, the paper swing (live gates): D2 2013-19 {fmt(Bd['perf'])} {fs(Bd['trades'])}   (growth a year / worst drawdown (return per drawdown); idle money earning nothing)")
    rel = lambda R, e: (R[e]["perf"]["ratio"] / A[e]["perf"]["ratio"]) if A[e]["perf"]["ratio"] > 0 else np.nan
    more = lambda R, e: R[e]["trades"]["per_year"] / A[e]["trades"]["per_year"]
    say("\n== step 1: single changes (rel = return per drawdown against A; trades against A)")
    keep = []
    for nm in CHANGES:
        R = both(rule_of([nm])); r1, r2, m1, m2 = rel(R, "D1"), rel(R, "D2"), more(R, "D1"), more(R, "D2")
        risk_k = r1 >= 1 and r2 >= 1 and m1 >= .9 and m2 >= .9; sig_k = m1 >= 1.2 and m2 >= 1.2 and r1 >= .9 and r2 >= .9; kept = bool(risk_k or sig_k)
        if kept: keep.append(nm)
        OUT["singles"][nm] = dict(R=R, rel=[r1, r2], more=[m1, m2], kept=kept, why=("risk" if risk_k else "") + ("+signals" if sig_k else ""))
        say(f"{nm:52s} D1 {fmt(R['D1']['perf'])} {R['D1']['trades']['per_year']:5.1f}/yr | D2 {fmt(R['D2']['perf'])} {R['D2']['trades']['per_year']:5.1f}/yr | rel {r1:.2f} {r2:.2f} | trades x{m1:.2f} x{m2:.2f} | {'KEPT (' + OUT['singles'][nm]['why'].strip('+') + ')' if kept else 'dropped'}")
    say(f"kept: {keep if keep else 'none'}  [{time.time() - T0:.0f}s]")
    say("\n== step 2: combinations of 1-3 kept changes (one a group) and A itself; eligible: trades at least A's in D1 and 1.5 x B's in D2")
    combos = [()] + [c for n in (1, 2, 3) for c in itertools.combinations(keep, n) if len({GROUP[x] for x in c}) == len(c)]
    best = None
    for c in combos:
        R = A if not c else (OUT["singles"][c[0]]["R"] if len(c) == 1 else both(rule_of(c))); r1, r2 = (1.0, 1.0) if not c else (rel(R, "D1"), rel(R, "D2"))
        ok = R["D1"]["trades"]["per_year"] >= A["D1"]["trades"]["per_year"] - 1e-9 and R["D2"]["trades"]["per_year"] >= 1.5 * Bd["trades"]["per_year"]
        score = min(r1, r2); nm = " + ".join(c) if c else "A (no change)"
        OUT["combos"][nm] = dict(changes=list(c), R=R, rel=[r1, r2], eligible=bool(ok), score=score)
        if ok and (best is None or score > best[1] + 1e-12): best = (c, score)
        say(f"{nm[:90]:90s} D1 {fmt(R['D1']['perf'])} {R['D1']['trades']['per_year']:5.1f}/yr | D2 {fmt(R['D2']['perf'])} {R['D2']['trades']['per_year']:5.1f}/yr | smaller rel {score:.2f} | {'eligible' if ok else 'not eligible'}")
    chosen = list(best[0]) if best else None; OUT["chosen"] = chosen
    say(f"chosen: {' + '.join(chosen) if chosen else 'A (no change)'} (smaller rel {best[1]:.2f})  [{time.time() - T0:.0f}s]" if best else "no eligible rule")
    if best is not None:
        say("\n== step 3: size (largest k with drawdown at most A's in D1 and B's in D2, at most 100% invested)")
        kbest = None
        for k in KS:
            R = both(rule_of(chosen, k)); ok = (R["D1"]["perf"]["dd"] <= A["D1"]["perf"]["dd"] + 1e-12 and R["D2"]["perf"]["dd"] <= Bd["perf"]["dd"] + 1e-12 and max(R["D1"]["trades"]["most"], R["D2"]["trades"]["most"]) <= 1.0 + 1e-9)
            OUT["sizes"][str(k)] = dict(R=R, ok=bool(ok))
            if ok: kbest = k
            say(f"k {k:4.2f}: D1 {fmt(R['D1']['perf'])} most in {100 * R['D1']['trades']['most']:.0f}% | D2 {fmt(R['D2']['perf'])} most in {100 * R['D2']['trades']['most']:.0f}% | {'meets the risk bar' if ok else 'does not'}")
        OUT["k"] = kbest; say(f"size: k = {kbest}" if kbest else "no size meets the risk bar in both design eras: the round stops here")
    json.dump(OUT, open(os.path.join(HERE, "r93_design.json"), "w"), indent=1, default=float); say(f"saved r93_design.json ({time.time() - T0:.0f}s)")


def random_curves(B, tk, n=200, seed=93, side=.002):
    rng = np.random.default_rng(seed); out = []; T = B.T; Of = B.Of; EL = B.EL; tk = tk.sort_values(["d1", "i"]).reset_index(drop=True)
    for _ in range(n):
        held = []; rows = []
        for i, d1, xo, w in zip(tk.i.values, tk.d1.values, tk.xo.values, tk.w.values):
            held = [(j, x) for j, x in held if x > d1]; hj = {j for j, _ in held}
            c = [j for j in np.where(EL[i])[0] if j not in hj and (d1 >= T or (np.isfinite(Of[d1, j]) and Of[d1, j] > 0))]
            if not c: continue
            j = int(c[rng.integers(len(c))]); held.append((j, xo)); rows.append((i, j, d1, xo, w))
        PL = pd.DataFrame(rows, columns=["i", "j", "d1", "xo", "w"]); PL["taken"] = True; out.append(B.account(PL, side=side, cash=False))
    return out


def neighbours(rule):
    """each setting the chosen rule uses, one step either way (PREREG.md)."""
    out = [("line -0.25", dict(line=rule["line"] - .25)), ("line +0.25", dict(line=rule["line"] + .25)), ("sell 0.5 lower", dict(target=rule["target"] - .5)),
           ("sell 0.5 higher", dict(target=rule["target"] + .5)), ("at most 30 sessions", dict(cap=30)), ("at most 60 sessions", dict(cap=60)),
           ("one more buy a day", dict(per_day=rule["per_day"] + 1))]
    if rule["per_day"] > 1: out.append(("one buy a day less", dict(per_day=rule["per_day"] - 1)))
    out += [("a quarter more slots", dict(slots=int(round(rule["slots"] * 1.25)))), ("a quarter fewer slots", dict(slots=int(round(rule["slots"] * .75)))),
            ("size k - 0.25", dict(k=rule["k"] - .25)), ("size k + 0.25", dict(k=rule["k"] + .25))]
    if rule["sline"] is not None: out += [("storm line -0.25", dict(sline=rule["sline"] - .25)), ("storm line +0.25", dict(sline=rule["sline"] + .25))]
    if rule["weekly"] is not None: out += [("weekly line -0.25", dict(weekly=rule["weekly"] - .25)), ("weekly line +0.25", dict(weekly=rule["weekly"] + .25))]
    if rule["turn"]: out += [("window bounce 3%", dict(bounce=.03)), ("window bounce 5%", dict(bounce=.05))]
    if rule["stop"]: out += [("stop at 20%", dict(stop=.20)), ("stop at 30%", dict(stop=.30))]
    if rule["fall"]: out += [("fall brake 8%", dict(fall=.08)), ("fall brake 12%", dict(fall=.12))]
    if rule["resz"] is not None: out += [("stock-specific bar 1.0", dict(resz=-1.0)), ("stock-specific bar 2.0", dict(resz=-2.0))]
    if rule["liq"] != 3e6: out += [("liquidity bar 2m", dict(liq=2e6)), ("liquidity bar 4m", dict(liq=4e6))]
    return out


if MODE == "confirm":
    DES = json.load(open(os.path.join(HERE, "r93_design.json"))); assert DES.get("k"), "the design step chose no rule and size"
    BL, XL, BY, XY, P, PB = books(); rule = rule_of(DES["chosen"] or [], DES["k"]); name = " + ".join(DES["chosen"]) if DES["chosen"] else "A (no change)"
    say(f"chosen rule: {name}, sizes x{DES['k']}  [{time.time() - T0:.0f}s]")
    OUT = dict(rule=rule, name=name, periods={}, stress={}, neighbours={}, random={}, live_shapes={})
    eC, tC, _ = run(BY, XY, rule, "2013-01-01"); eA, tA, _ = run(BY, XY, rule_of([]), "2013-01-01"); eB, tB, _ = run_B(BY, "2013-01-01"); eBi, _, _ = run_B(BY, "2013-01-01", cash=True)
    eCi, _, _ = run(BY, XY, rule, "2013-01-01", cash=True); eL, tL, _ = run(BL, XL, rule, D1[0]); eAL, tAL, _ = run(BL, XL, rule_of([]), D1[0])
    rows = {"chosen rule": (eC, tC, BY), "B, the paper swing": (eB, tB, BY), "A, the price-only swing": (eA, tA, BY)}
    say("\n== 2013-2026 (growth a year / worst drawdown (return per drawdown), idle money earning nothing; trades)")
    for nm, (eq, tk, B) in rows.items():
        OUT["periods"][nm] = {e: dict(perf=perf(eq, a, b), trades=stats(B, tk, a, b)) for e, (a, b) in CONF.items()}
        say(f"{nm:26s} " + " | ".join(f"{e} {fmt(OUT['periods'][nm][e]['perf'])} {OUT['periods'][nm][e]['trades']['per_year']:.1f}/yr" for e in CONF))
    OUT["with_interest"] = {"chosen rule": {e: perf(eCi, a, b) for e, (a, b) in CONF.items()}, "B, the paper swing": {e: perf(eBi, a, b) for e, (a, b) in CONF.items()}}
    say("with idle money at interest (information): chosen " + " | ".join(f"{e} {fmt(OUT['with_interest']['chosen rule'][e])}" for e in CONF) + "  ||  B " + " | ".join(f"{e} {fmt(OUT['with_interest']['B, the paper swing'][e])}" for e in CONF))
    OUT["library"] = {"chosen rule": dict(perf=perf(eL, *D1), trades=stats(BL, tL, *D1)), "A": dict(perf=perf(eAL, *D1), trades=stats(BL, tAL, *D1))}
    say(f"2004-12: chosen {fmt(OUT['library']['chosen rule']['perf'])} {fs(OUT['library']['chosen rule']['trades'])} | A {fmt(OUT['library']['A']['perf'])} {fs(OUT['library']['A']['trades'])}")
    for nm in ("chosen rule", "B, the paper swing"):
        say(f"   {nm}: " + " | ".join(f"{e}: {fs(OUT['periods'][nm][e]['trades'])}" for e in ("2020-26", "2023-26")))
    c, bb = OUT["periods"]["chosen rule"], OUT["periods"]["B, the paper swing"]; chk = {}
    for e in ("2020-26", "2023-26"):
        chk[e] = dict(more_trades=bool(c[e]["trades"]["per_year"] > bb[e]["trades"]["per_year"]), dd_not_higher=bool(c[e]["perf"]["dd"] <= bb[e]["perf"]["dd"] + 1e-12),
                      growth_not_lower=bool(c[e]["perf"]["cagr"] >= bb[e]["perf"]["cagr"] - 1e-12))
    OUT["checks"] = chk; OUT["verdict"] = "PASS" if all(all(v.values()) for v in chk.values()) else "FAIL"
    say(f"\n== confirm against B: {chk} -> {OUT['verdict']}")
    # the two live-plan shapes with their gates, for the table (fable engine; idle money earning nothing)
    from engine import first_touch
    def gated_plan(zl, wl, slots, w, per_day):
        ZF = first_touch(BY.ZC, zl).values; wf = first_touch(BY.ZW, wl); ix = np.searchsorted(BY.dates.values, wf.index.values); W = np.zeros((BY.T, BY.N), bool); W[ix] = wf.reindex(columns=BY.cols).fillna(False).values
        S = (ZF | W) & (np.nan_to_num(BY.MS, nan=9.) <= -1.18)[:, None] & BY.EL & (BY.PM > 0)[:, None] & (np.nan_to_num(BY.PCT, nan=-1) >= .5) & ~BY.LOSS
        i0 = int(np.searchsorted(BY.dates.values, np.datetime64("2013-01-01"))); SH = BY.shadow(S); SH = SH[SH.i >= i0].reset_index(drop=True)
        PL = BY.plan(SH, slots=slots, per_day=per_day); PL["w"] = w; eq = BY.account(PL, w=w, cash=False); tk = PL[PL.taken].assign(ret=lambda x: [BY.Of[o, j] / BY.Of[e, j] - 1 if o < BY.T else np.nan for e, o, j in zip(x.d1, x.xo, x.j)])
        return eq, tk[["i", "j", "d1", "xo", "w", "ret"]]
    for nm, args in (("Bader strategy (5 x 5%)", (-2.62, -2.08, 5, .05, None)), ("Strategy A (10 x 2.5%, 2 a day)", (-2.22, -1.87, 10, .025, 2))):
        eq, tk = gated_plan(*args); OUT["live_shapes"][nm] = {e: dict(perf=perf(eq, a, b), trades=stats(BY, tk, a, b)) for e, (a, b) in CONF.items()}
        say(f"{nm:32s} " + " | ".join(f"{e} {fmt(OUT['live_shapes'][nm][e]['perf'])} {OUT['live_shapes'][nm][e]['trades']['per_year']:.1f}/yr" for e in CONF))
    say("\n== stress and neighbouring settings (2004-12 | 2013-19 | 2020-26 | 2023-26)")
    ERA4 = {"2004-12": (BL, XL, D1), "2013-19": (BY, XY, CONF["2013-19"]), "2020-26": (BY, XY, CONF["2020-26"]), "2023-26": (BY, XY, CONF["2023-26"])}
    def four(r, **kw):
        eL_, _, _ = run(BL, XL, r, D1[0], **kw); eY_, _, _ = run(BY, XY, r, "2013-01-01", **kw)
        return {e: perf(eL_ if B is BL else eY_, *ab) for e, (B, X, ab) in ERA4.items()}
    for nm, kw in (("as chosen", {}), ("0.8% round trip", dict(side=.004)), ("one session late", dict(late=1))):
        OUT["stress"][nm] = four(rule, **kw); say(f"{nm:34s} " + " | ".join(f"{e} {fmt(v)}" for e, v in OUT["stress"][nm].items()))
    for nm, ch in neighbours(rule):
        OUT["neighbours"][nm] = four({**rule, **ch}); say(f"{nm:34s} " + " | ".join(f"{e} {fmt(v)}" for e, v in OUT["neighbours"][nm].items()))
    say("\n== random picks (same days, sizes and holding times; 200 draws)")
    for nm, (B, eq, tk, eras) in (("2004-12", (BL, eL, tL, {"2004-12": D1})), ("2013-26", (BY, eC, tC, {e: CONF[e] for e in ("2013-19", "2020-26", "2023-26")}))):
        rc = random_curves(B, tk)
        for e, (a, b) in eras.items():
            g = np.array([perf(x, a, b)["cagr"] for x in rc]); me = perf(eq, a, b)["cagr"]
            OUT["random"][e] = dict(median=float(np.nanmedian(g)), p10=float(np.nanpercentile(g, 10)), p90=float(np.nanpercentile(g, 90)), beaten=float(np.mean(g < me)))
            say(f"{e}: rule {100 * me:+.1f}% | random median {100 * OUT['random'][e]['median']:+.1f}% (10-90%: {100 * OUT['random'][e]['p10']:+.1f} to {100 * OUT['random'][e]['p90']:+.1f}) | rule beats {100 * OUT['random'][e]['beaten']:.0f}%")
    json.dump(OUT, open(os.path.join(HERE, "r93_confirm.json"), "w"), indent=1, default=float); say(f"saved r93_confirm.json ({time.time() - T0:.0f}s)")


def canon(B, tk, OR, k):
    x = tk[tk.d1 <= k]
    book = set(zip(B.dates[x.i.values].date, B.cols[x.j.values], B.dates[x.d1.values].date, [str(B.dates[o].date()) if o <= k else "held" for o in x.xo.values]))
    return book, {(B.dates[int(OR["i"])].date(), B.cols[b["j"]]) for b in OR["buys"]}, {B.cols[j] for j, _ in OR["sells"]}


if MODE == "trunc":
    DES = json.load(open(os.path.join(HERE, "r93_design.json"))); assert DES.get("k"), "the design step chose no rule and size"
    rule = rule_of(DES["chosen"] or [], DES["k"]); BL, XL, BY, XY, P, PB = books(); OUT = []; allok = True
    def last_of_week(B):
        wk = B.dates.to_period("W-THU"); return pd.Series(B.dates, index=B.dates).groupby(wk).transform("max").values == B.dates.values
    full = {"library": run(BL, XL, rule, D1[0]), "saudi": run(BY, XY, rule, "2013-01-01")}
    cand_full = {"library": SBk.candidates(BL, kwargs(BL, XL, rule)["wplan"], gate=kwargs(BL, XL, rule)["gate"], weekly=rule["weekly"], EL=EL_for(BL, XL, rule["liq"])),
                 "saudi": SBk.candidates(BY, kwargs(BY, XY, rule)["wplan"], gate=kwargs(BY, XY, rule)["gate"], weekly=rule["weekly"], EL=EL_for(BY, XY, rule["liq"]))}
    PY = PB.P; ELY = pd.DataFrame(BY.EL, index=BY.dates, columns=BY.cols)
    for where, cuts in (("library", ["2005-06-30", "2006-03-31", "2008-06-30", "2008-11-30", "2011-08-31", "2012-06-30"]), ("saudi", ["2014-12-31", "2016-06-30", "2020-03-31", "2026-06-30"])):
        BF = BL if where == "library" else BY; lw = last_of_week(BF)
        for c in cuts:
            k = int(np.where(lw & (BF.dates <= pd.Timestamp(c)))[0][-1]); cut = BF.dates[k]
            if where == "library":
                Pt = LB.panel(start="2001-01-01", end=str(cut.date())); BT = Book(C=Pt["C"], O=Pt["O"], elig=Pt["elig"], week="W-THU")
                XT = tables(BT, Pt["C"], Pt["VAL"], Pt["elig"], lambda bar, e=str(cut.date()), BT=BT: LB.panel(start="2001-01-01", end=e, minval=bar)["elig"].reindex(index=BT.dates, columns=BT.cols).fillna(False).values)
                start = D1[0]
            else:
                n = k + 1; Ct = PB.C.iloc[:n]; Ot = PY["O"].reindex(index=PB.dates, columns=PB.cols).iloc[:n]; Et = ELY.iloc[:n]; Mt = PY["elig"].reindex(index=PB.dates, columns=PB.cols).iloc[:n]
                Vt = PY["VAL"].reindex(index=PB.dates, columns=PB.cols).iloc[:n]; BT = Book(C=Ct, O=Ot, elig=Et, week="W-THU", ms_elig=Mt)
                XT = tables(BT, Ct, Vt, Mt, lambda bar, Ct=Ct, Vt=Vt: (Ct.notna() & (Ct.notna().cumsum() >= 120) & (Vt.rolling(60, min_periods=20).median() >= bar)).values); start = "2013-01-01"
            Tt = BT.T; ok_dates = bool(Tt == k + 1 and (BT.dates == BF.dates[:Tt]).all()); jf = [BF.cols.get_loc(s) for s in BT.cols]
            eq_t, tk_t, or_t = run(BT, XT, rule, start); eq_f, tk_f, _ = full[where]
            or_f = dict(i=k, buys=[dict(j=int(j)) for i_, j, d1 in zip(tk_f.i, tk_f.j, tk_f.d1) if d1 == k + 1], sells=[(int(j), 0) for j, xo in zip(tk_f.j, tk_f.xo) if xo == k + 1])
            a_b, a_buy, a_sell = canon(BF, tk_f, or_f, k); b_b, b_buy, b_sell = canon(BT, tk_t, or_t, k)
            ct = SBk.candidates(BT, kwargs(BT, XT, rule)["wplan"], gate=kwargs(BT, XT, rule)["gate"], weekly=rule["weekly"], EL=EL_for(BT, XT, rule["liq"])); cf = cand_full[where][:Tt]
            sig_ok = bool((ct == cf[:, jf]).all() and not np.delete(cf, jf, axis=1).any()); gap = float(np.abs(eq_t.values - eq_f.values[:Tt]).max())
            same = (a_b == b_b, a_buy == b_buy, a_sell == b_sell); ok = all(same) and gap < 1e-9 and sig_ok and ok_dates; allok &= ok
            OUT.append(dict(where=where, cut=str(cut.date()), buys_so_far=len(a_b), same=list(same), curve_gap=gap, candidates_same=sig_ok, ok=bool(ok)))
            say(f"{where:8s} cut {cut.date()} | buys so far {len(a_b)} (cut run {len(b_b)}) same {same[0]} | next-morning orders {len(b_buy)} buys, {len(b_sell)} sales, same {same[1] and same[2]} | "
                f"curve gap {gap:.1e} | candidates same {sig_ok} -> {'PASS' if ok else 'FAIL'}")
            if not all(same): say("   only in full:", sorted(map(str, a_b - b_b))[:4], "| only in cut:", sorted(map(str, b_b - a_b))[:4], "| orders:", a_buy ^ b_buy, a_sell ^ b_sell)
    say("truncation test:", "PASS at every cut" if allok else "FAIL (see above)")
    json.dump(dict(cuts=OUT, all_pass=bool(allok)), open(os.path.join(HERE, "r93_trunc.json"), "w"), indent=1, default=str)
