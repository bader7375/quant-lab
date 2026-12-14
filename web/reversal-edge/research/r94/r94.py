"""Round 94 (PREREG.md): more signals inside the paper swing's own gates. Reuses round 93's functions (r93.py).
Usage: RE_WORK=<work folder> python3 r94.py design | confirm | trunc   -> r94_design.json, r94_confirm.json, r94_trunc.json"""
import os, sys, json, time, itertools, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); _argv = sys.argv; sys.argv = [_argv[0], "none"]
exec(compile(open(os.path.join(HERE, "../r93/r93.py")).read(), "r93.py", "exec"))        # round 93's functions (its run blocks do not run)
sys.argv = _argv; MODE = sys.argv[1] if len(sys.argv) > 1 else "design"; T0 = time.time()

GBASE = dict(BASE, ml=.5)
GCH = {"g1 2 buys a day, 24 positions of half size": dict(per_day=2, slots=24, base=1 / 96), "g2 3 buys a day, 36 positions of a third": dict(per_day=3, slots=36, base=1 / 144),
       "g3 weekly crosses too (-2.08)": dict(weekly=-2.08), "g4 ML rank bar 40%": dict(ml=.4), "g5 price-only calm-dip layer": dict(calm=True), "g6 storm line -2.25": dict(sline=-2.25),
       "g7 no double size in deep weather": dict(deep_mult=1.0), "g8 no buy after a 10-session market fall of 10%": dict(fall=.10)}
GGROUP = {k: ("spread" if k[:2] in ("g1", "g2") else "brakes" if k[:2] in ("g7", "g8") else "signals") for k in GCH}


def grule(names, k=1.0):
    r = dict(GBASE)
    for n in names: r.update(GCH[n])
    r["k"] = k; return r


def gkwargs(B, X, rule):
    kw = kwargs(B, X, rule); G = (np.nan_to_num(B.PCT, nan=-1.0) >= rule["ml"]) & (B.PM > 0)[:, None] & ~B.LOSS; sto = np.isin(X["wx"], (2, 3))[:, None]
    kw["gate"] = kw["gate"] & ((G | ~sto) if rule["calm"] else G); return kw          # calm-layer buys skip the gates; storm and deep buys keep them


def grun(B, X, rule, start, end=None, side=.002, late=0, cash=False):
    eq, TR, OR = SBk.simulate(B, start=start, end=end, side=side, cash=cash, late=late, want_orders=True, **gkwargs(B, X, rule))
    return eq, book_of(B, TR, OR), OR


def gneighbours(rule):
    out = neighbours(rule)
    if rule["ml"] != .5: out += [("ML bar 30%", dict(ml=.3)), ("ML bar 50%", dict(ml=.5))]
    return out


if MODE == "design":
    BL, XL, BY, XY, P, PB = books(); say(f"books ready ({time.time() - T0:.0f}s); design reads 2013-01-01 to 2019-12-31 only")
    eB, tB, _ = run_B(BY, D2[0], end=D2[1]); eG, tG, _ = grun(BY, XY, grule([]), D2[0], end=D2[1])
    assert float((eB - eG).abs().max()) < 1e-12, "the gated base differs from the paper swing"                     # code check
    Bd = dict(perf=perf(eB, *D2), trades=stats(BY, tB, *D2)); OUT = dict(B=Bd, singles={}, combos={}, sizes={})
    say(f"B, the paper swing, 2013-19: {fmt(Bd['perf'])} {fs(Bd['trades'])}")
    one = lambda rule: (lambda e, t: dict(perf=perf(e, *D2), trades=stats(BY, t, *D2)))(*grun(BY, XY, rule, D2[0], end=D2[1])[:2])
    rel = lambda R: R["perf"]["ratio"] / Bd["perf"]["ratio"]; more = lambda R: R["trades"]["per_year"] / Bd["trades"]["per_year"]
    say("\n== step 1: single changes (rel = return per drawdown against B's)"); keep = []
    for nm in GCH:
        R = one(grule([nm])); r_, m_ = rel(R), more(R); kept = bool((r_ >= 1 and m_ >= .9) or (m_ >= 1.2 and r_ >= .9))
        if kept: keep.append(nm)
        OUT["singles"][nm] = dict(R=R, rel=r_, more=m_, kept=kept)
        say(f"{nm:50s} {fmt(R['perf'])} {fs(R['trades'])} | rel {r_:.2f} | trades x{m_:.2f} | {'KEPT' if kept else 'dropped'}")
    say(f"kept: {keep if keep else 'none'}")
    say("\n== step 2: combinations (eligible: trades at least 1.3 x B's)"); best = None
    for c in [c for n in (1, 2, 3) for c in itertools.combinations(keep, n) if len({GGROUP[x] for x in c}) == len(c)]:
        R = OUT["singles"][c[0]]["R"] if len(c) == 1 else one(grule(c)); r_, m_ = rel(R), more(R); ok = m_ >= 1.3
        OUT["combos"][" + ".join(c)] = dict(changes=list(c), R=R, rel=r_, more=m_, eligible=bool(ok))
        if ok and (best is None or r_ > best[1] + 1e-12): best = (c, r_)
        say(f"{' + '.join(c)[:100]:100s} {fmt(R['perf'])} {R['trades']['per_year']:.1f}/yr | rel {r_:.2f} | trades x{m_:.2f} | {'eligible' if ok else 'not eligible'}")
    OUT["chosen"] = list(best[0]) if best else None
    if best is None: say("no eligible combination: nothing found, the round ends here")
    else:
        say(f"chosen: {' + '.join(best[0])} (rel {best[1]:.2f})\n\n== step 3: size (largest k with the 2013-19 drawdown at most B's, at most 100% invested)"); kbest = None
        for k in KS:
            R = one(grule(best[0], k)); ok = R["perf"]["dd"] <= Bd["perf"]["dd"] + 1e-12 and R["trades"]["most"] <= 1.0 + 1e-9; OUT["sizes"][str(k)] = dict(R=R, ok=bool(ok))
            if ok: kbest = k
            say(f"k {k:4.2f}: {fmt(R['perf'])} {fs(R['trades'])} | {'meets the risk bar' if ok else 'does not'}")
        OUT["k"] = kbest; say(f"size: k = {kbest}" if kbest else "no size meets the risk bar: the round ends here")
    json.dump(OUT, open(os.path.join(HERE, "r94_design.json"), "w"), indent=1, default=float); say(f"saved r94_design.json ({time.time() - T0:.0f}s)")

if MODE == "confirm":
    DES = json.load(open(os.path.join(HERE, "r94_design.json"))); assert DES.get("chosen") and DES.get("k"), "the design step chose no rule and size"
    BL, XL, BY, XY, P, PB = books(); rule = grule(DES["chosen"], DES["k"]); name = " + ".join(DES["chosen"]); say(f"chosen rule: {name}, sizes x{DES['k']}")
    OUT = dict(rule=rule, name=name, periods={}, stress={}, neighbours={}, random={})
    eC, tC, _ = grun(BY, XY, rule, "2013-01-01"); eB, tB, _ = run_B(BY, "2013-01-01"); eCi, _, _ = grun(BY, XY, rule, "2013-01-01", cash=True); eBi, _, _ = run_B(BY, "2013-01-01", cash=True)
    for nm, (eq, tk) in (("chosen rule", (eC, tC)), ("B, the paper swing", (eB, tB))):
        OUT["periods"][nm] = {e: dict(perf=perf(eq, a, b), trades=stats(BY, tk, a, b)) for e, (a, b) in CONF.items()}
        say(f"{nm:22s} " + " | ".join(f"{e} {fmt(OUT['periods'][nm][e]['perf'])} {OUT['periods'][nm][e]['trades']['per_year']:.1f}/yr" for e in CONF))
        say(" " * 23 + " | ".join(f"{e}: {fs(OUT['periods'][nm][e]['trades'])}" for e in ("2020-26", "2023-26")))
    OUT["with_interest"] = {"chosen rule": {e: perf(eCi, a, b) for e, (a, b) in CONF.items()}, "B, the paper swing": {e: perf(eBi, a, b) for e, (a, b) in CONF.items()}}
    say("with idle money at interest (information): chosen " + " | ".join(f"{e} {fmt(v)}" for e, v in OUT["with_interest"]["chosen rule"].items()))
    c, bb = OUT["periods"]["chosen rule"], OUT["periods"]["B, the paper swing"]
    chk = {e: dict(more_trades=bool(c[e]["trades"]["per_year"] > bb[e]["trades"]["per_year"]), dd_not_higher=bool(c[e]["perf"]["dd"] <= bb[e]["perf"]["dd"] + 1e-12),
                   growth_not_lower=bool(c[e]["perf"]["cagr"] >= bb[e]["perf"]["cagr"] - 1e-12)) for e in ("2020-26", "2023-26")}
    OUT["checks"] = chk; OUT["verdict"] = "PASS" if all(all(v.values()) for v in chk.values()) else "FAIL"; say(f"\n== confirm against B: {chk} -> {OUT['verdict']}")
    say("\n== stress and neighbouring settings (2013-19 | 2020-26 | 2023-26)")
    def three(r, **kw):
        e_, _, _ = grun(BY, XY, r, "2013-01-01", **kw); return {e: perf(e_, *CONF[e]) for e in ("2013-19", "2020-26", "2023-26")}
    for nm, kw in (("as chosen", {}), ("0.8% round trip", dict(side=.004)), ("one session late", dict(late=1))):
        OUT["stress"][nm] = three(rule, **kw); say(f"{nm:34s} " + " | ".join(f"{e} {fmt(v)}" for e, v in OUT["stress"][nm].items()))
    for nm, ch in gneighbours(rule):
        OUT["neighbours"][nm] = three({**rule, **ch}); say(f"{nm:34s} " + " | ".join(f"{e} {fmt(v)}" for e, v in OUT["neighbours"][nm].items()))
    rc = random_curves(BY, tC)
    for e in ("2013-19", "2020-26", "2023-26"):
        g = np.array([perf(x, *CONF[e])["cagr"] for x in rc]); me = perf(eC, *CONF[e])["cagr"]
        OUT["random"][e] = dict(median=float(np.nanmedian(g)), beaten=float(np.mean(g < me))); say(f"random picks {e}: rule {100 * me:+.1f}% | random median {100 * OUT['random'][e]['median']:+.1f}% | rule beats {100 * OUT['random'][e]['beaten']:.0f}%")
    json.dump(OUT, open(os.path.join(HERE, "r94_confirm.json"), "w"), indent=1, default=float); say(f"saved r94_confirm.json ({time.time() - T0:.0f}s)")

if MODE == "trunc":
    DES = json.load(open(os.path.join(HERE, "r94_design.json"))); assert DES.get("chosen") and DES.get("k"), "the design step chose no rule and size"
    rule = grule(DES["chosen"], DES["k"]); BL, XL, BY, XY, P, PB = books(); PY = PB.P; ELY = pd.DataFrame(BY.EL, index=BY.dates, columns=BY.cols); OUT = []; allok = True
    full = grun(BY, XY, rule, "2013-01-01"); kwf = gkwargs(BY, XY, rule); cf_all = SBk.candidates(BY, kwf["wplan"], gate=kwf["gate"], weekly=rule["weekly"], EL=kwf["EL"])
    wk = BY.dates.to_period("W-THU"); lw = pd.Series(BY.dates, index=BY.dates).groupby(wk).transform("max").values == BY.dates.values
    for c in ["2014-12-31", "2016-06-30", "2020-03-31", "2026-06-30"]:
        k = int(np.where(lw & (BY.dates <= pd.Timestamp(c)))[0][-1]); cut = BY.dates[k]; n = k + 1
        Ct = PB.C.iloc[:n]; Ot = PY["O"].iloc[:n]; Et = ELY.iloc[:n]; Mt = PY["elig"].iloc[:n]; Vt = PY["VAL"].iloc[:n]
        BT = Book(C=Ct, O=Ot, elig=Et, week="W-THU", pm=PB.pm, pct=PB.PCT, loss=np.asarray(PB.LOSS)[:n], ms_elig=Mt)
        XT = tables(BT, Ct, Vt, Mt, lambda bar, Ct=Ct, Vt=Vt: (Ct.notna() & (Ct.notna().cumsum() >= 120) & (Vt.rolling(60, min_periods=20).median() >= bar)).values)
        eq_t, tk_t, or_t = grun(BT, XT, rule, "2013-01-01"); eq_f, tk_f, _ = full
        or_f = dict(i=k, buys=[dict(j=int(j)) for j, d1 in zip(tk_f.j, tk_f.d1) if d1 == k + 1], sells=[(int(j), 0) for j, xo in zip(tk_f.j, tk_f.xo) if xo == k + 1])
        a_b, a_buy, a_sell = canon(BY, tk_f, or_f, k); b_b, b_buy, b_sell = canon(BT, tk_t, or_t, k)
        kwt = gkwargs(BT, XT, rule); ct = SBk.candidates(BT, kwt["wplan"], gate=kwt["gate"], weekly=rule["weekly"], EL=kwt["EL"])
        sig_ok = bool((ct == cf_all[:n]).all()); gap = float(np.abs(eq_t.values - eq_f.values[:n]).max()); same = (a_b == b_b, a_buy == b_buy, a_sell == b_sell)
        ok = all(same) and gap < 1e-9 and sig_ok and bool((BT.dates == BY.dates[:n]).all()); allok &= ok
        OUT.append(dict(cut=str(cut.date()), buys_so_far=len(a_b), same=list(same), curve_gap=gap, candidates_same=sig_ok, ok=bool(ok)))
        say(f"cut {cut.date()} | buys so far {len(a_b)} (cut run {len(b_b)}) same {same[0]} | next-morning orders {len(b_buy)} buys, {len(b_sell)} sales, same {same[1] and same[2]} | curve gap {gap:.1e} | candidates same {sig_ok} -> {'PASS' if ok else 'FAIL'}")
    say("truncation test:", "PASS at every cut" if allok else "FAIL (see above)")
    json.dump(dict(cuts=OUT, all_pass=bool(allok)), open(os.path.join(HERE, "r94_trunc.json"), "w"), indent=1, default=str)
