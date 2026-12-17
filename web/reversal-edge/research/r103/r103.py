"""Round 103 (PREREG.md): W2 = W1 (the 10-session relief day) with the 25% depth limit, at the largest position size that keeps it
at most 50% invested. Reuses round 102's rule and engine helpers (r102.py, r100.py; their run blocks do not run).
Usage: RE_WORK=<work folder> python3 r103.py design | trunc | info"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r100")); sys.path.insert(0, os.path.join(HERE, "../r102"))
_argv = sys.argv; sys.argv = [_argv[0], "none"]; import r102 as R2; sys.argv = _argv
import r100data as RD
from r100 import sim, perf, tstats, exposure, combined, swing3_kwargs, fmt, ft, say
MODE = sys.argv[1] if len(sys.argv) > 1 else "none"; T0 = time.time()
D1, D2 = R2.D1, R2.D2; W1 = R2.rule(); SIZES = [.025, .03, .04, .05]


def w2(w): return dict(W1, depth=.25, w=w)


if MODE == "design":
    BL, XL = RD.panel("old"); BY, XY = RD.panel("live", end=D2[1]); E = {"2004-12": (BL, XL, D1), "2013-19": (BY, XY, D2)}
    def one(r, side=.002):
        out = {}
        for e, (B, X, (a, b)) in E.items():
            eq, tk, _ = sim(B, R2.kwargs(B, X, r), a, end=b, side=side); out[e] = dict(perf=perf(eq, a, b), trades=tstats(B, tk, a, b), most=float(exposure(B, tk).max()))
        return out
    base = one(W1); say("W1: " + " | ".join(f"{e} {fmt(v['perf'])} most in {100 * v['most']:.0f}%" for e, v in base.items()))
    OUT = dict(W1=base, sizes={}); wbest = None
    for w in SIZES:
        R = one(w2(w)); most = max(v["most"] for v in R.values()); OUT["sizes"][str(w)] = dict(R=R, most=most)
        say(f"W1 + D25 at {100 * w:.1f}%: " + " | ".join(f"{e} {fmt(v['perf'])} most in {100 * v['most']:.0f}%" for e, v in R.items()) + f" -> {'fits' if most <= .5 + 1e-9 else 'over 50%'}")
        if most <= .5 + 1e-9: wbest = w
    if wbest is None: say("no size fits: no W2"); OUT["W2"] = None
    else:
        r = w2(wbest); R = OUT["sizes"][str(wbest)]["R"]; R8 = one(r, side=.004)
        parts = {p: R2.day_parts(E["2004-12" if era == "D1" else "2013-19"][0], E["2004-12" if era == "D1" else "2013-19"][1], r, pa, pb) for p, (pa, pb, era) in R2.PARTS.items()}
        rel = {e: R[e]["perf"]["ratio"] / base[e]["perf"]["ratio"] for e in E}
        chk = {"1 growth per fall at least 1.05 x W1's, both eras": bool(all(v >= 1.05 for v in rel.values())),
               "2 every part above 0 per relief day": bool(all(v["avg"] is not None and v["avg"] > 0 for v in parts.values())),
               "3 growth above 0 at 0.8%, both eras": bool(all(R8[e]["perf"]["g"] > 0 for e in E)), "4 at most 50% invested": True}
        say(f"W2 candidate: W1 + D25 at {100 * wbest:.1f}% | rel {rel['2004-12']:.2f} {rel['2013-19']:.2f} | parts " + " ".join(f"{p} {100 * v['avg']:+.1f}%" for p, v in parts.items())
            + " | 0.8% " + " / ".join(fmt(R8[e]["perf"]) for e in E))
        for k_, v in chk.items(): say(f"  {k_}: {'yes' if v else 'NO'}")
        ok = all(chk.values()); OUT["W2"] = dict(rule=r, w=wbest, rel=rel, parts=parts, at08={e: R8[e]["perf"] for e in E}, checks=chk) if ok else None
        say("W2: " + ("checks 1-4 met (check 5: r103.py trunc)" if ok else "a check failed: no W2"))
    json.dump(OUT, open(os.path.join(HERE, "r103_design.json"), "w"), indent=1, default=float); say(f"saved r103_design.json [{time.time() - T0:.0f}s]")

if MODE in ("trunc", "info"):
    DES = json.load(open(os.path.join(HERE, "r103_design.json"))); RULES = {"W1": W1}
    if DES.get("W2"): RULES["W2"] = DES["W2"]["rule"]
if MODE == "trunc":
    BF, XF = RD.panel("live"); d = BF.dates; fri = pd.Series(d, index=d).groupby(d.to_period("W-THU")).transform("max").values == d.values; OUT = []; allok = True
    for nm, r in RULES.items():
        kwF = R2.kwargs(BF, XF, r); eF, tF, _ = sim(BF, kwF, "2013-01-01")
        for c in ["2014-12-25", "2016-06-30", "2020-03-26", "2026-06-25"]:
            k = int(np.where(fri & (d <= pd.Timestamp(c)))[0][-1]); n = k + 1; BT, XT = RD.panel("live", n=n); kwT = R2.kwargs(BT, XT, r); eT, tT, OT = sim(BT, kwT, "2013-01-01")
            a_b = sorted((int(x.i), int(x.j), int(x.d1)) for x in tF.itertuples() if x.d1 <= k); b_b = sorted((int(x.i), int(x.j), int(x.d1)) for x in tT.itertuples())
            a_s = sorted((int(x.j), int(x.d1), int(x.xo)) for x in tF.itertuples() if x.xo <= k); b_s = sorted((int(x.j), int(x.d1), int(x.xo)) for x in tT.itertuples() if x.xo < BT.T)
            a_nb = sorted(int(x.j) for x in tF.itertuples() if x.d1 == k + 1); b_nb = sorted(int(x["j"]) for x in OT["buys"]) if OT["i"] == k else []
            a_ns = sorted(int(x.j) for x in tF.itertuples() if x.xo == k + 1); b_ns = sorted(int(j) for j, _ in OT["sells"]) if OT["i"] == k else []
            gap = float(np.abs(eT.values - eF.values[:n]).max()); cand_ok = bool((kwT["cross"] == kwF["cross"][:n]).all())
            ok = a_b == b_b and a_s == b_s and a_nb == b_nb and a_ns == b_ns and gap < 1e-9 and cand_ok; allok &= ok
            OUT.append(dict(rule=nm, cut=str(d[k].date()), buys=len(a_b), sales=len(a_s), gap=gap, ok=bool(ok)))
            say(f"{nm} cut {d[k].date()}: buys {len(a_b)} / {len(b_b)}, sales {len(a_s)} / {len(b_s)}, next-morning orders {len(b_nb)} buys {len(b_ns)} sales (full {len(a_nb)}, {len(a_ns)}), gap {gap:.1e} -> {'PASS' if ok else 'FAIL'}")
    say("truncation test:", "PASS at every cut" if allok else "FAIL"); json.dump(dict(cuts=OUT, all_pass=bool(allok)), open(os.path.join(HERE, "r103_trunc.json"), "w"), indent=1)
if MODE == "info":
    BY, XY = RD.panel("live"); OUT = {}; say("already seen for this family: information, not evidence"); eS, _, _ = sim(BY, swing3_kwargs(BY, XY, True), "2013-01-01")
    for nm, r in RULES.items():
        eq, tk, _ = sim(BY, R2.kwargs(BY, XY, r), "2013-01-01"); eq8, _, _ = sim(BY, R2.kwargs(BY, XY, r), "2013-01-01", side=.004); eC = combined(eS, eq)
        OUT[nm] = {e: dict(c4=perf(eq, a, b), c8=perf(eq8, a, b), trades=tstats(BY, tk, a, b), combined=perf(eC, a, b), swing3=perf(eS, a, b), most=float(exposure(BY, tk).max()))
                   for e, (a, b) in (("2020-26", ("2020-01-01", "2026-12-31")), ("2023-26", ("2023-01-01", "2026-12-31")))}
        for e, v in OUT[nm].items(): say(f"{nm} {e}: 0.4% {fmt(v['c4'])} | 0.8% {fmt(v['c8'])} | {ft(v['trades'])} | most in {100 * v['most']:.0f}% | beside Swing 3 a day {fmt(v['combined'])} (alone {fmt(v['swing3'])})")
    json.dump(OUT, open(os.path.join(HERE, "r103_info.json"), "w"), indent=1, default=float)
