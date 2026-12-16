"""Round 100 (PREREG.md): Saudi short, the calm-day shock bounce.
Usage: RE_WORK=<work folder> python3 r100.py design | confirm | trunc
design   the size w and the design requirements on 2004-12 (library, price only) and 2013-19 (the frozen live panel cut at
         2019-12-31) -> r100_design.json
confirm  once, on 2020-26 and 2023-26: the five PASS checks and the reported extras -> r100_confirm.json
trunc    truncation test (part of PASS) -> r100_trunc.json"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import r100data as RD
import swingbook as SBk, swingrule as SR
MODE = sys.argv[1] if len(sys.argv) > 1 else "none"; T0 = time.time(); say = lambda *a: print(*a, flush=True)
D1, D2 = ("2004-01-01", "2012-12-31"), ("2013-01-01", "2019-12-31")
CONF = {"2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31")}
RULE = dict(m=.015, k=3, hold=1, pick="fall", calm=True, minfall=0.0)
WS = [.025, .05, .075, .10]


def short_kwargs(B, X, r, w):
    """the rule as engine switches: candidates = liquid stocks that closed down on a shock day (calm or clouds weather unless
    storms are included); the k first by the pick order are bought at the next open and sold `hold` sessions later."""
    shock = np.nan_to_num(np.expm1(B.mret.values), nan=0.) <= -r["m"]; MS = np.asarray(B.MS, float)
    calm = np.isfinite(MS) & (MS > -1.18) if r["calm"] else np.ones(B.T, bool)
    r1 = X["r1"]; fell = np.nan_to_num(r1, nan=9.) < -r["minfall"] if r["minfall"] > 0 else np.nan_to_num(r1, nan=9.) < 0
    cross = (shock & calm)[:, None] & fell & B.EL
    rank = -np.nan_to_num(r1, nan=9e9) if r["pick"] == "fall" else np.nan_to_num(B.VOL, nan=-9e9)
    wplan = {wx: (0.0, None, int(r["hold"]), 1.0) for wx in (0, 1, 2, 3)}
    return dict(cross=cross, wplan=wplan, slots=int(r["k"]), per_day=int(r["k"]), base=w, rank=rank)


def swing3_kwargs(B, X, gated):
    gate = X["gate"] if gated else np.ones((B.T, B.N), bool)
    return dict(wplan={2: (-2.5, 0.0, 40, 1.0), 3: (-2.5, 0.0, 40, 1.0)}, gate=gate, slots=36, per_day=3, base=1 / 72)


def sim(B, kw, start, end=None, side=.002, late=0, cash=False):
    eq, TR, OR = SBk.simulate(B, start=start, end=end, side=side, late=late, cash=cash, want_orders=True, **kw)
    tk = TR.rename(columns={"ex": "xo"})[["i", "j", "d1", "xo", "w", "ret"]]
    op = pd.DataFrame([(h["i"], h["j"], h["d1"], B.T + 10 ** 6, h["w"], np.nan) for h in OR["held"]], columns=["i", "j", "d1", "xo", "w", "ret"])
    tk = pd.concat([tk, op], ignore_index=True).astype({"i": "int64", "j": "int64", "d1": "int64", "xo": "int64"}).sort_values(["d1", "i"]).reset_index(drop=True)
    return eq, tk, OR


def perf(eq, a, b):
    x = eq.loc[a:b].dropna()
    if len(x) < 20: return dict(g=np.nan, dd=np.nan, ratio=np.nan)
    yrs = (x.index[-1] - x.index[0]).days / 365.25; g = (x.iloc[-1] / x.iloc[0]) ** (1 / yrs) - 1; dd = float(-(x / x.cummax() - 1).min())
    return dict(g=float(g), dd=dd, ratio=float(g / dd) if dd > 0 else np.nan, worst_day=float(x.pct_change().min()))


def tstats(B, tk, a, b):
    d = B.dates; m = (tk.d1.values < B.T); y = d[np.minimum(tk.d1.values, B.T - 1)]; m &= (y >= pd.Timestamp(a)) & (y <= pd.Timestamp(b)); x = tk[m]
    yrs = (min(pd.Timestamp(b), d[-1]) - pd.Timestamp(a)).days / 365.25; done = x[x.xo < B.T]; net = done.ret.values - .004
    return dict(n=int(len(x)), py=float(len(x) / yrs), win=float((net > 0).mean()) if len(done) else None, avg=float(net.mean()) if len(done) else None,
                worst=float(net.min()) if len(done) else None, days=int(len(np.unique(x.d1))) if len(x) else 0)


def exposure(B, tk):
    ex = np.zeros(B.T)
    for d1, xo, w in zip(tk.d1.values, tk.xo.values, tk.w.values):
        if d1 < B.T: ex[d1:min(xo, B.T)] += w
    return ex


def combined(eqa, eqb):
    r = eqa.pct_change().fillna(0) + eqb.pct_change().fillna(0); return (1 + r).cumprod()


def random_draws(B, X, tk, n=200, seed=100, side=.002, hold=1):
    """same buy days, same number of buys a day, same hold: stocks drawn among the liquid stocks that closed down at the signal close."""
    rng = np.random.default_rng(seed); out = []; r1 = X["r1"]; T = B.T; days = tk.groupby("d1").size()
    for _ in range(n):
        rows = []
        for d1, cnt in days.items():
            i = d1 - 1; c = np.where(B.EL[i] & (np.nan_to_num(r1[i], nan=9.) < 0))[0]
            if not len(c): continue
            for j in rng.choice(c, size=min(cnt, len(c)), replace=False): rows.append((i, int(j), int(d1), int(d1 + hold), float(tk.w.iloc[0])))
        PL = pd.DataFrame(rows, columns=["i", "j", "d1", "xo", "w"]); PL["taken"] = True; out.append(B.account(PL, side=side, cash=False))
    return out


fmt = lambda o: f"{100 * o['g']:+5.1f}% / {100 * o['dd']:4.1f}% ({o['ratio']:5.2f})" if o and np.isfinite(o["g"]) else "n/a"
ft = lambda s: f"{s['py']:5.1f} trades/yr on {s['days']} days, {100 * (s['win'] or 0):3.0f}% won, {100 * (s['avg'] or 0):+5.2f}% a trade, worst {100 * (s['worst'] or 0):+5.1f}%"

if MODE == "design":
    BL, XL = RD.panel("old"); BY, XY = RD.panel("live", end=D2[1])
    say(f"library {BL.N} stocks to {BL.dates[-1].date()} | live panel cut at {BY.dates[-1].date()} ({BY.N} stocks) [{time.time() - T0:.0f}s]")
    E = {"2004-12": (BL, XL, D1, False), "2013-19": (BY, XY, D2, True)}; OUT = dict(rule=RULE, eras={}, sizes={})
    for e, (B, X, (a, b), gated) in E.items():
        eS, tS, _ = sim(B, swing3_kwargs(B, X, gated), a, end=b); OUT["eras"][e] = dict(swing3=perf(eS, a, b), swing3_most=float(exposure(B, tS).max()))
        say(f"{e} Swing 3 a day{' (price only)' if not gated else ''}: {fmt(OUT['eras'][e]['swing3'])}, most invested {100 * OUT['eras'][e]['swing3_most']:.0f}%")
    say("== size: the largest w with the worst fall no bigger than Swing 3 a day's in each era, at most 100% invested beside it")
    wbest = None
    for w in WS:
        row = {}; ok = True
        for e, (B, X, (a, b), gated) in E.items():
            eq, tk, _ = sim(B, short_kwargs(B, X, RULE, w), a, end=b); p = perf(eq, a, b); most = float(exposure(B, tk).max())
            okk = p["dd"] <= OUT["eras"][e]["swing3"]["dd"] + 1e-12 and most + OUT["eras"][e]["swing3_most"] <= 1.0 + 1e-9; ok &= okk
            row[e] = dict(perf=p, trades=tstats(B, tk, a, b), most=most, ok=bool(okk))
        OUT["sizes"][str(w)] = dict(row, ok=bool(ok))
        if ok: wbest = w
        say(f"w {100 * w:4.1f}%: " + " | ".join(f"{e} {fmt(v['perf'])} most in {100 * v['most']:.0f}%" for e, v in row.items()) + f" -> {'meets the bound' if ok else 'does not'}")
    OUT["w"] = wbest
    if wbest is None: say("no size meets the bound: no strategy")
    else:
        say(f"size: w = {100 * wbest:.1f}%\n== design requirements at w (growth > 0 at 0.4% and 0.8%, at least 20 trades a year, both eras)"); req = {}
        for e, (B, X, (a, b), gated) in E.items():
            eq4, tk, _ = sim(B, short_kwargs(B, X, RULE, wbest), a, end=b); eq8, _, _ = sim(B, short_kwargs(B, X, RULE, wbest), a, end=b, side=.004)
            p4, p8, st = perf(eq4, a, b), perf(eq8, a, b), tstats(B, tk, a, b); eS, _, _ = sim(B, swing3_kwargs(B, X, gated), a, end=b); pc = perf(combined(eS, eq4), a, b)
            req[e] = dict(c4=p4, c8=p8, trades=st, combined=pc, ok=bool(p4["g"] > 0 and p8["g"] > 0 and st["py"] >= 20))
            say(f"{e}: 0.4% {fmt(p4)} | 0.8% {fmt(p8)} | {ft(st)} | worst day {100 * p4['worst_day']:+.1f}% | beside Swing 3 a day {fmt(pc)} (alone {fmt(OUT['eras'][e]['swing3'])}) -> {'met' if req[e]['ok'] else 'NOT met'}")
        OUT["requirements"] = req; OUT["go"] = bool(all(v["ok"] for v in req.values()))
        say("design: " + ("requirements met; the confirm step may run once" if OUT["go"] else "requirements not met: no strategy, the confirm years stay closed"))
    json.dump(OUT, open(os.path.join(HERE, "r100_design.json"), "w"), indent=1, default=float); say(f"saved r100_design.json [{time.time() - T0:.0f}s]")

if MODE == "confirm":
    DES = json.load(open(os.path.join(HERE, "r100_design.json"))); assert DES.get("go") and DES.get("w"), "the design step did not allow a confirm run"
    w = DES["w"]; BY, XY = RD.panel("live"); say(f"confirm, once: the calm-day shock bounce at w = {100 * w:.1f}% | live panel to {BY.dates[-1].date()}")
    S0 = "2013-01-01"; K = lambda r=RULE: short_kwargs(BY, XY, r, w)
    eq4, tk, _ = sim(BY, K(), S0); eq8, _, _ = sim(BY, K(), S0, side=.004); eS, tS, _ = sim(BY, swing3_kwargs(BY, XY, True), S0); eC = combined(eS, eq4)
    OUT = dict(w=w, periods={}, random={}, checks={})
    for e, (a, b) in CONF.items():
        OUT["periods"][e] = dict(c4=perf(eq4, a, b), c8=perf(eq8, a, b), trades=tstats(BY, tk, a, b), swing3=perf(eS, a, b), combined=perf(eC, a, b))
        P = OUT["periods"][e]
        say(f"{e}: 0.4% {fmt(P['c4'])} | 0.8% {fmt(P['c8'])} | {ft(P['trades'])} | worst day {100 * P['c4']['worst_day']:+.1f}%")
        say(f"         beside Swing 3 a day {fmt(P['combined'])} against Swing 3 a day alone {fmt(P['swing3'])}")
    rc = random_draws(BY, XY, tk, hold=RULE["hold"])
    for e, (a, b) in CONF.items():
        g = np.array([perf(x, a, b)["g"] for x in rc]); me = OUT["periods"][e]["c4"]["g"]; OUT["random"][e] = dict(median=float(np.median(g)), beaten=float(np.mean(g < me)))
        say(f"random picks {e}: rule {100 * me:+.1f}% a year | random median {100 * OUT['random'][e]['median']:+.1f}% | rule beats {100 * OUT['random'][e]['beaten']:.0f}% of 200 draws")
    P = OUT["periods"]
    OUT["checks"] = {"1 growth > 0 at 0.4% (2020-26, 2023-26)": bool(P["2020-26"]["c4"]["g"] > 0 and P["2023-26"]["c4"]["g"] > 0),
                     "2 growth > 0 at 0.8% (2020-26, 2023-26)": bool(P["2020-26"]["c8"]["g"] > 0 and P["2023-26"]["c8"]["g"] > 0),
                     "3 beats 80% of random draws (2020-26)": bool(OUT["random"]["2020-26"]["beaten"] >= .8),
                     "4 beside Swing 3 a day, growth per fall at least its own (2020-26, 2023-26)": bool(all(P[e]["combined"]["ratio"] >= P[e]["swing3"]["ratio"] - 1e-12 for e in CONF))}
    for k_, v in OUT["checks"].items(): say(f"  {k_}: {'yes' if v else 'NO'}")
    OUT["verdict_before_trunc"] = "PASS" if all(OUT["checks"].values()) else "FAIL"; say(f"confirm checks 1-4: {OUT['verdict_before_trunc']} (check 5, the truncation test: r100.py trunc)")
    say("\n== reported, not judged")
    def per(eq): return " | ".join(f"{e} {fmt(perf(eq, a, b))}" for e, (a, b) in CONF.items())
    eL, _, _ = sim(BY, K(), S0, late=1); OUT["late"] = {e: perf(eL, a, b) for e, (a, b) in CONF.items()}; say(f"{'one session late':34s} {per(eL)}")
    eI, _, _ = sim(BY, K(), S0, cash=True); OUT["interest"] = {e: perf(eI, a, b) for e, (a, b) in CONF.items()}; say(f"{'idle money at interest':34s} {per(eI)}")
    NB = [("market fall 1.0%", dict(m=.01)), ("market fall 2.0%", dict(m=.02)), ("hold 2 sessions", dict(hold=2)), ("2 stocks", dict(k=2)), ("4 stocks", dict(k=4)),
          ("most volatile of 3%+ fallers", dict(pick="vol", minfall=.03)), ("storms included", dict(calm=False))]
    OUT["neighbours"] = {}
    for nm, ch in NB:
        r = dict(RULE, **ch); e_, t_, _ = sim(BY, short_kwargs(BY, XY, r, w), S0); OUT["neighbours"][nm] = {e: dict(perf=perf(e_, a, b), trades=tstats(BY, t_, a, b)) for e, (a, b) in CONF.items()}
        say(f"{nm:34s} " + " | ".join(f"{e} {fmt(v['perf'])} {v['trades']['py']:.0f}/yr" for e, v in OUT["neighbours"][nm].items()))
    yr = lambda eq: {int(y): float(v) for y, v in (eq.groupby(eq.index.year).last() / eq.groupby(eq.index.year).last().shift(1) - 1).dropna().items() if y >= 2014}
    OUT["years"] = dict(short=yr(eq4), swing3=yr(eS), combined=yr(eC))
    say("calendar years (short | Swing 3 a day | both): " + " ".join(f"{y}: {100 * OUT['years']['short'][y]:+.1f}/{100 * OUT['years']['swing3'][y]:+.1f}/{100 * OUT['years']['combined'][y]:+.1f}" for y in sorted(OUT["years"]["short"])))
    json.dump(OUT, open(os.path.join(HERE, "r100_confirm.json"), "w"), indent=1, default=float); say(f"saved r100_confirm.json [{time.time() - T0:.0f}s]")

if MODE == "trunc":
    DES = json.load(open(os.path.join(HERE, "r100_design.json"))); w = DES["w"]; BF, XF = RD.panel("live"); kwF = short_kwargs(BF, XF, RULE, w)
    eF, tF, _ = sim(BF, kwF, "2013-01-01"); d = BF.dates; fri = pd.Series(d, index=d).groupby(d.to_period("W-THU")).transform("max").values == d.values; OUT = []; allok = True
    for c in ["2014-12-25", "2016-06-30", "2020-03-26", "2026-06-25"]:
        k = int(np.where(fri & (d <= pd.Timestamp(c)))[0][-1]); n = k + 1; BT, XT = RD.panel("live", n=n); assert (BT.dates == d[:n]).all()
        kwT = short_kwargs(BT, XT, RULE, w); eT, tT, OT = sim(BT, kwT, "2013-01-01")
        cand_ok = bool((kwT["cross"] == kwF["cross"][:n]).all())
        a_b = sorted((int(r.i), int(r.j), int(r.d1)) for r in tF.itertuples() if r.d1 <= k); b_b = sorted((int(r.i), int(r.j), int(r.d1)) for r in tT.itertuples())
        a_s = sorted((int(r.j), int(r.d1), int(r.xo)) for r in tF.itertuples() if r.xo <= k); b_s = sorted((int(r.j), int(r.d1), int(r.xo)) for r in tT.itertuples() if r.xo < BT.T)
        a_nb = sorted(int(r.j) for r in tF.itertuples() if r.d1 == k + 1); b_nb = sorted(int(x["j"]) for x in OT["buys"]) if OT["i"] == k else []
        a_ns = sorted(int(r.j) for r in tF.itertuples() if r.xo == k + 1); b_ns = sorted(int(j) for j, _ in OT["sells"]) if OT["i"] == k else []
        gap = float(np.abs(eT.values - eF.values[:n]).max()); ok = a_b == b_b and a_s == b_s and a_nb == b_nb and a_ns == b_ns and gap < 1e-9 and cand_ok; allok &= ok
        OUT.append(dict(cut=str(d[k].date()), buys=len(a_b), sales=len(a_s), next_buys=len(b_nb), next_sales=len(b_ns), gap=gap, candidates_same=cand_ok, ok=bool(ok)))
        say(f"cut {d[k].date()}: buys so far {len(a_b)} / {len(b_b)}, sales {len(a_s)} / {len(b_s)}, next-morning orders {len(b_nb)} buys {len(b_ns)} sales (full history: {len(a_nb)}, {len(a_ns)}), "
            f"curve gap {gap:.1e}, candidates same {cand_ok} -> {'PASS' if ok else 'FAIL'}")
    say("truncation test:", "PASS at every cut" if allok else "FAIL"); json.dump(dict(cuts=OUT, all_pass=bool(allok)), open(os.path.join(HERE, "r100_trunc.json"), "w"), indent=1)
