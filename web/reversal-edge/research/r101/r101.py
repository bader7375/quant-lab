"""Round 101 (PREREG.md): Saudi short, the relief day. Reuses round 100's engine helpers (r100.py; its run blocks do not run).
Usage: RE_WORK=<work folder> python3 r101.py design | confirm | trunc   -> r101_design.json, r101_confirm.json, r101_trunc.json"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r100"))
_argv = sys.argv; sys.argv = [_argv[0], "none"]; import r100 as R0; sys.argv = _argv
import r100data as RD
from r100 import sim, perf, tstats, exposure, combined, swing3_kwargs, fmt, ft, say
MODE = sys.argv[1] if len(sys.argv) > 1 else "none"; T0 = time.time()
D1, D2 = ("2004-01-01", "2012-12-31"), ("2013-01-01", "2019-12-31")
PARTS = {"2004-08": ("2004-01-01", "2008-12-31", "D1"), "2009-12": ("2009-01-01", "2012-12-31", "D1"), "2013-16": ("2013-01-01", "2016-12-31", "D2"), "2017-19": ("2017-01-01", "2019-12-31", "D2")}
CONF = {"2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31")}
RULE = dict(x=.015, look=5, depth=.30, hold=5, k=3, slots=9)
WS = [.025, .05]


def relief_kwargs(B, X, r, w):
    """relief days: the market up at least x at the close, a storm close within the last `look` sessions, the market less than
    `depth` below its 250-session high; the k most stretched liquid stocks bought at the next open, sold `hold` sessions later."""
    mr = np.nan_to_num(np.expm1(B.mret.values), nan=0.); MS = np.asarray(B.MS, float); storm = np.isfinite(MS) & (MS <= -1.18)
    rec = pd.Series(storm.astype(float)).rolling(r["look"], min_periods=1).max().values > 0; day = (mr >= r["x"]) & rec
    if r["depth"] is not None:
        idx = pd.Series(X["idx"]).ffill(); fall = (idx / idx.rolling(250, min_periods=120).max() - 1).values; day &= np.nan_to_num(fall, nan=0.) > -r["depth"]
    rank = -np.nan_to_num(B.ZC.values, nan=9e9)
    return dict(cross=day[:, None] & B.EL, wplan={wx: (0.0, None, int(r["hold"]), 1.0) for wx in (0, 1, 2, 3)}, slots=int(r["slots"]), per_day=int(r["k"]), base=w, rank=rank)


def random_draws(B, tk, n=200, seed=101, side=.002, hold=5):
    """same buy days, same number of buys a day, same hold; stocks drawn among the liquid stocks at the signal close."""
    rng = np.random.default_rng(seed); out = []; days = tk.groupby("d1").size(); w = float(tk.w.iloc[0])
    for _ in range(n):
        rows = []
        for d1, cnt in days.items():
            i = d1 - 1; c = np.where(B.EL[i])[0]
            for j in rng.choice(c, size=min(cnt, len(c)), replace=False): rows.append((i, int(j), int(d1), int(d1 + hold), w))
        PL = pd.DataFrame(rows, columns=["i", "j", "d1", "xo", "w"]); PL["taken"] = True; out.append(B.account(PL, side=side, cash=False))
    return out


if MODE == "design":
    BL, XL = RD.panel("old"); BY, XY = RD.panel("live", end=D2[1]); say(f"library to {BL.dates[-1].date()} | live panel cut at {BY.dates[-1].date()} [{time.time() - T0:.0f}s]")
    E = {"D1": (BL, XL, D1, False, "2004-12"), "D2": (BY, XY, D2, True, "2013-19")}; OUT = dict(rule=RULE, eras={}, sizes={})
    for e, (B, X, (a, b), gated, lab) in E.items():
        eS, tS, _ = sim(B, swing3_kwargs(B, X, gated), a, end=b); OUT["eras"][lab] = dict(swing3=perf(eS, a, b), swing3_most=float(exposure(B, tS).max()))
        say(f"{lab} Swing 3 a day{' (price only)' if not gated else ''}: {fmt(OUT['eras'][lab]['swing3'])}, most invested {100 * OUT['eras'][lab]['swing3_most']:.0f}%")
    wbest = None
    for w in WS:
        row = {}; ok = True
        for e, (B, X, (a, b), gated, lab) in E.items():
            eq, tk, _ = sim(B, relief_kwargs(B, X, RULE, w), a, end=b); p = perf(eq, a, b); most = float(exposure(B, tk).max())
            okk = p["dd"] <= OUT["eras"][lab]["swing3"]["dd"] + 1e-12 and most + OUT["eras"][lab]["swing3_most"] <= 1.0 + 1e-9; ok &= okk; row[lab] = dict(perf=p, trades=tstats(B, tk, a, b), most=most, ok=bool(okk))
        OUT["sizes"][str(w)] = dict(row, ok=bool(ok))
        if ok: wbest = w
        say(f"w {100 * w:3.1f}%: " + " | ".join(f"{e} {fmt(v['perf'])} most in {100 * v['most']:.0f}%" for e, v in row.items()) + f" -> {'meets the bound' if ok else 'does not'}")
    OUT["w"] = wbest
    if wbest is None: say("no size meets the bound: no strategy")
    else:
        say(f"size: w = {100 * wbest:.1f}%"); req = {}; parts = {}
        for e, (B, X, (a, b), gated, lab) in E.items():
            eq4, tk, _ = sim(B, relief_kwargs(B, X, RULE, wbest), a, end=b); eq8, _, _ = sim(B, relief_kwargs(B, X, RULE, wbest), a, end=b, side=.004)
            p4, p8, st = perf(eq4, a, b), perf(eq8, a, b), tstats(B, tk, a, b); eS, _, _ = sim(B, swing3_kwargs(B, X, gated), a, end=b); pc = perf(combined(eS, eq4), a, b)
            for pn, (pa, pb, pe) in PARTS.items():
                if pe == e: parts[pn] = dict(perf=perf(eq4, pa, pb), trades=tstats(B, tk, pa, pb))
            req[lab] = dict(c4=p4, c8=p8, trades=st, combined=pc)
            say(f"{lab}: 0.4% {fmt(p4)} | 0.8% {fmt(p8)} | {ft(st)} | worst day {100 * p4['worst_day']:+.1f}% | beside Swing 3 a day {fmt(pc)} (alone {fmt(OUT['eras'][lab]['swing3'])})")
        for pn, v in parts.items(): say(f"   part {pn}: {fmt(v['perf'])} {v['trades']['py']:.1f} trades a year")
        ok = all(req[l]["c4"]["g"] > 0 and req[l]["c8"]["g"] > 0 for l in req) and all(v["perf"]["g"] > 0 for v in parts.values()) and req["2013-19"]["trades"]["py"] >= 10
        OUT.update(requirements=req, parts=parts, go=bool(ok)); say("design: " + ("requirements met; the confirm step may run once" if ok else "requirements NOT met: no strategy, the confirm years stay closed"))
    json.dump(OUT, open(os.path.join(HERE, "r101_design.json"), "w"), indent=1, default=float); say(f"saved r101_design.json [{time.time() - T0:.0f}s]")

if MODE == "confirm":
    DES = json.load(open(os.path.join(HERE, "r101_design.json"))); assert DES.get("go") and DES.get("w"), "the design step did not allow a confirm run"
    w = DES["w"]; BY, XY = RD.panel("live"); say(f"confirm, once: the relief day at w = {100 * w:.1f}% | live panel to {BY.dates[-1].date()}")
    S0 = "2013-01-01"; eq4, tk, _ = sim(BY, relief_kwargs(BY, XY, RULE, w), S0); eq8, _, _ = sim(BY, relief_kwargs(BY, XY, RULE, w), S0, side=.004)
    eS, _, _ = sim(BY, swing3_kwargs(BY, XY, True), S0); eC = combined(eS, eq4); OUT = dict(w=w, periods={}, random={})
    for e, (a, b) in CONF.items():
        OUT["periods"][e] = dict(c4=perf(eq4, a, b), c8=perf(eq8, a, b), trades=tstats(BY, tk, a, b), swing3=perf(eS, a, b), combined=perf(eC, a, b)); P = OUT["periods"][e]
        say(f"{e}: 0.4% {fmt(P['c4'])} | 0.8% {fmt(P['c8'])} | {ft(P['trades'])} | worst day {100 * P['c4']['worst_day']:+.1f}%")
        say(f"         beside Swing 3 a day {fmt(P['combined'])} against Swing 3 a day alone {fmt(P['swing3'])}")
    rc = random_draws(BY, tk, hold=RULE["hold"])
    for e, (a, b) in CONF.items():
        g = np.array([perf(x, a, b)["g"] for x in rc]); me = OUT["periods"][e]["c4"]["g"]; OUT["random"][e] = dict(median=float(np.median(g)), beaten=float(np.mean(g < me)))
        say(f"random picks {e}: rule {100 * me:+.1f}% a year | random median {100 * OUT['random'][e]['median']:+.1f}% | rule beats {100 * OUT['random'][e]['beaten']:.0f}% of 200 draws")
    P = OUT["periods"]
    OUT["checks"] = {"1 growth > 0 at 0.4% (2020-26, 2023-26)": bool(all(P[e]["c4"]["g"] > 0 for e in CONF)), "2 growth > 0 at 0.8% (2020-26, 2023-26)": bool(all(P[e]["c8"]["g"] > 0 for e in CONF)),
                     "3 beats 80% of random draws (2020-26)": bool(OUT["random"]["2020-26"]["beaten"] >= .8),
                     "4 beside Swing 3 a day, growth per fall at least its own (2020-26, 2023-26)": bool(all(P[e]["combined"]["ratio"] >= P[e]["swing3"]["ratio"] - 1e-12 for e in CONF))}
    for k_, v in OUT["checks"].items(): say(f"  {k_}: {'yes' if v else 'NO'}")
    OUT["verdict_before_trunc"] = "PASS" if all(OUT["checks"].values()) else "FAIL"; say(f"confirm checks 1-4: {OUT['verdict_before_trunc']} (check 5: r101.py trunc)")
    say("\n== reported, not judged"); per = lambda eq: " | ".join(f"{e} {fmt(perf(eq, a, b))}" for e, (a, b) in CONF.items())
    eL, _, _ = sim(BY, relief_kwargs(BY, XY, RULE, w), S0, late=1); OUT["late"] = {e: perf(eL, a, b) for e, (a, b) in CONF.items()}; say(f"{'one session late':30s} {per(eL)}")
    eI, _, _ = sim(BY, relief_kwargs(BY, XY, RULE, w), S0, cash=True); OUT["interest"] = {e: perf(eI, a, b) for e, (a, b) in CONF.items()}; say(f"{'idle money at interest':30s} {per(eI)}")
    NB = [("depth limit 25%", dict(depth=.25)), ("depth limit 35%", dict(depth=.35)), ("no depth limit", dict(depth=None)), ("market rise 1.0%", dict(x=.01)), ("market rise 2.0%", dict(x=.02)),
          ("hold 3 sessions", dict(hold=3)), ("hold 10 sessions", dict(hold=10, slots=18)), ("2 stocks", dict(k=2, slots=6)), ("4 stocks", dict(k=4, slots=12))]
    OUT["neighbours"] = {}
    for nm, ch in NB:
        e_, t_, _ = sim(BY, relief_kwargs(BY, XY, dict(RULE, **ch), w), S0); OUT["neighbours"][nm] = {e: dict(perf=perf(e_, a, b), trades=tstats(BY, t_, a, b)) for e, (a, b) in CONF.items()}
        say(f"{nm:30s} " + " | ".join(f"{e} {fmt(v['perf'])} {v['trades']['py']:.0f}/yr" for e, v in OUT["neighbours"][nm].items()))
    yr = lambda eq: {int(y): float(v) for y, v in (eq.groupby(eq.index.year).last() / eq.groupby(eq.index.year).last().shift(1) - 1).dropna().items() if y >= 2014}
    OUT["years"] = dict(short=yr(eq4), swing3=yr(eS), combined=yr(eC))
    say("calendar years (short | Swing 3 a day | both): " + " ".join(f"{y}: {100 * OUT['years']['short'][y]:+.1f}/{100 * OUT['years']['swing3'][y]:+.1f}/{100 * OUT['years']['combined'][y]:+.1f}" for y in sorted(OUT["years"]["short"])))
    json.dump(OUT, open(os.path.join(HERE, "r101_confirm.json"), "w"), indent=1, default=float); say(f"saved r101_confirm.json [{time.time() - T0:.0f}s]")

if MODE == "trunc":
    w = json.load(open(os.path.join(HERE, "r101_design.json")))["w"]; BF, XF = RD.panel("live"); kwF = relief_kwargs(BF, XF, RULE, w); eF, tF, _ = sim(BF, kwF, "2013-01-01")
    d = BF.dates; fri = pd.Series(d, index=d).groupby(d.to_period("W-THU")).transform("max").values == d.values; OUT = []; allok = True
    for c in ["2014-12-25", "2016-06-30", "2020-03-26", "2026-06-25"]:
        k = int(np.where(fri & (d <= pd.Timestamp(c)))[0][-1]); n = k + 1; BT, XT = RD.panel("live", n=n); kwT = relief_kwargs(BT, XT, RULE, w); eT, tT, OT = sim(BT, kwT, "2013-01-01")
        cand_ok = bool((kwT["cross"] == kwF["cross"][:n]).all())
        a_b = sorted((int(r.i), int(r.j), int(r.d1)) for r in tF.itertuples() if r.d1 <= k); b_b = sorted((int(r.i), int(r.j), int(r.d1)) for r in tT.itertuples())
        a_s = sorted((int(r.j), int(r.d1), int(r.xo)) for r in tF.itertuples() if r.xo <= k); b_s = sorted((int(r.j), int(r.d1), int(r.xo)) for r in tT.itertuples() if r.xo < BT.T)
        a_nb = sorted(int(r.j) for r in tF.itertuples() if r.d1 == k + 1); b_nb = sorted(int(x["j"]) for x in OT["buys"]) if OT["i"] == k else []
        a_ns = sorted(int(r.j) for r in tF.itertuples() if r.xo == k + 1); b_ns = sorted(int(j) for j, _ in OT["sells"]) if OT["i"] == k else []
        gap = float(np.abs(eT.values - eF.values[:n]).max()); ok = a_b == b_b and a_s == b_s and a_nb == b_nb and a_ns == b_ns and gap < 1e-9 and cand_ok; allok &= ok
        OUT.append(dict(cut=str(d[k].date()), buys=len(a_b), sales=len(a_s), next_buys=len(b_nb), next_sales=len(b_ns), gap=gap, candidates_same=cand_ok, ok=bool(ok)))
        say(f"cut {d[k].date()}: buys {len(a_b)} / {len(b_b)}, sales {len(a_s)} / {len(b_s)}, next-morning orders {len(b_nb)} buys {len(b_ns)} sales (full: {len(a_nb)}, {len(a_ns)}), gap {gap:.1e}, candidates same {cand_ok} -> {'PASS' if ok else 'FAIL'}")
    say("truncation test:", "PASS at every cut" if allok else "FAIL"); json.dump(dict(cuts=OUT, all_pass=bool(allok)), open(os.path.join(HERE, "r101_trunc.json"), "w"), indent=1)
