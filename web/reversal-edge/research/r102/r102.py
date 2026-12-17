"""Round 102 (PREREG.md): the relief day, watch-only (W1), and improvements judged on the design years only (W2).
Usage: RE_WORK=<work folder> python3 r102.py design | trunc | info
design  single changes and combinations on 2004-12 (library) and 2013-19 (frozen live panel cut at 2019-12-31) -> r102_design.json
trunc   truncation test of W1 (and W2 if any) on the frozen live panel -> r102_trunc.json
info    2020-26 and 2023-26 for W1 and W2: already seen for this family, information and not evidence -> r102_info.json"""
import os, sys, json, time, itertools, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r100"))
_argv = sys.argv; sys.argv = [_argv[0], "none"]; import r100 as R0; sys.argv = _argv
import r100data as RD
from r100 import sim, perf, tstats, exposure, combined, swing3_kwargs, fmt, ft, say
MODE = sys.argv[1] if len(sys.argv) > 1 else "none"; T0 = time.time()
D1, D2 = ("2004-01-01", "2012-12-31"), ("2013-01-01", "2019-12-31")
PARTS = {"2004-08": ("2004-01-01", "2008-12-31", "D1"), "2009-12": ("2009-01-01", "2012-12-31", "D1"), "2013-16": ("2013-01-01", "2016-12-31", "D2"), "2017-19": ("2017-01-01", "2019-12-31", "D2")}
W1 = dict(x=.015, look=5, depth=.30, hold=10, exit="fixed", pick="stretch", k=3, slots=18, w=.05, storm_now=False)
CH = {"X15 hold 15 sessions": ("exit", dict(hold=15)), "X20 hold 20 sessions": ("exit", dict(hold=20)),
      "Z0 sell when the stretch is gone (20 sessions at most)": ("exit", dict(exit="z0", hold=20)),
      "P1 most volatile of the stretched (-2 or lower)": ("pick", dict(pick="volstretch")), "P2 only stocks up on the relief day": ("pick", dict(pick="upday")),
      "K2 2 stocks a day": ("count", dict(k=2, slots=12)), "K4 4 stocks a day": ("count", dict(k=4, slots=24)),
      "B9 at most 9 positions": ("book", dict(slots=9)), "D25 market less than 25% down": ("depth", dict(depth=.25)), "S0 storm still on that day": ("storm", dict(storm_now=True))}


def rule(names=()):
    r = dict(W1)
    for n in names: r.update(CH[n][1])
    return r


def kwargs(B, X, r):
    mr = np.nan_to_num(np.expm1(B.mret.values), nan=0.); MS = np.asarray(B.MS, float); storm = np.isfinite(MS) & (MS <= -1.18)
    rec = pd.Series(storm.astype(float)).rolling(r["look"], min_periods=1).max().values > 0; day = (mr >= r["x"]) & rec
    if r["storm_now"]: day &= storm
    idx = pd.Series(X["idx"]).ffill(); fall = (idx / idx.rolling(250, min_periods=120).max() - 1).values; day &= np.nan_to_num(fall, nan=0.) > -r["depth"]
    ZC = B.ZC.values; cand = day[:, None] & B.EL; rank = -np.nan_to_num(ZC, nan=9e9)
    if r["pick"] == "volstretch": cand &= np.nan_to_num(ZC, nan=9.) <= -2.0; rank = np.nan_to_num(B.VOL, nan=-9e9)
    if r["pick"] == "upday": cand &= np.nan_to_num(X["r1"], nan=-1.) > 0
    tgt = 0.0 if r["exit"] == "z0" else None
    return dict(cross=cand, wplan={wx: (0.0, tgt, int(r["hold"]), 1.0) for wx in (0, 1, 2, 3)}, slots=int(r["slots"]), per_day=int(r["k"]), base=r["w"], rank=rank, maxexp=1.0)


def day_parts(B, X, r, a, b, cost=.004):
    """the result per relief day (the day's picks under the rule's own exit, averaged), for the persistence check."""
    kw = kwargs(B, X, r); cand, rk = kw["cross"], kw["rank"]; d = B.dates; Of, T, Z = B.Of, B.T, B.ZC.values; side = cost / 2
    ia, ib = np.searchsorted(d.values, np.datetime64(a)), np.searchsorted(d.values, np.datetime64(b), side="right"); out = []
    for t in np.where(cand[ia:ib].any(1))[0] + ia:
        if t + 2 >= T: continue
        c = np.where(cand[t])[0]; js = c[np.argsort(-rk[t, c], kind="stable")[:r["k"]]]; d1 = t + 1; res = []
        for j in js:
            xo = d1 + r["hold"]
            if r["exit"] == "z0":
                for q in range(r["hold"]):
                    if d1 + q < T and np.isfinite(Z[d1 + q, j]) and Z[d1 + q, j] >= 0: xo = d1 + q + 1; break
            if xo < T and Of[d1, j] > 0: res.append(Of[xo, j] * (1 - side) / (Of[d1, j] * (1 + side)) - 1)
        if res: out.append(float(np.mean(res)))
    return dict(days=len(out), avg=float(np.mean(out)) if out else None)


if MODE == "design":
    BL, XL = RD.panel("old"); BY, XY = RD.panel("live", end=D2[1]); say(f"library to {BL.dates[-1].date()} | live panel cut at {BY.dates[-1].date()} [{time.time() - T0:.0f}s]")
    E = {"D1": (BL, XL, D1, "2004-12"), "D2": (BY, XY, D2, "2013-19")}
    def both(r, side=.002):
        out = {}
        for e, (B, X, (a, b), lab) in E.items():
            eq, tk, _ = sim(B, kwargs(B, X, r), a, end=b, side=side); out[lab] = dict(perf=perf(eq, a, b), trades=tstats(B, tk, a, b), most=float(exposure(B, tk).max()))
        out["parts"] = {p: day_parts(E[era][0], E[era][1], r, pa, pb) for p, (pa, pb, era) in PARTS.items()}; return out
    base = both(rule()); OUT = dict(W1=base, singles={}, combos={})
    show = lambda R: (f"2004-12 {fmt(R['2004-12']['perf'])} {R['2004-12']['trades']['py']:4.1f}/yr | 2013-19 {fmt(R['2013-19']['perf'])} {R['2013-19']['trades']['py']:4.1f}/yr, most in {100 * R['2013-19']['most']:.0f}% | parts "
                      + " ".join(f"{100 * v['avg']:+.1f}%" if v["avg"] is not None else "n/a" for v in R["parts"].values()))
    say(f"W1 (watch, as reported): {show(base)}")
    rel = lambda R, e: R[e]["perf"]["ratio"] / base[e]["perf"]["ratio"]
    say("== single changes (rel = growth per fall against W1; kept: rel 1.05+ in both eras and every part above 0 per relief day)"); keep = []
    for nm in CH:
        R = both(rule([nm])); r1, r2 = rel(R, "2004-12"), rel(R, "2013-19"); okp = all(v["avg"] is not None and v["avg"] > 0 for v in R["parts"].values()); kept = bool(r1 >= 1.05 and r2 >= 1.05 and okp)
        OUT["singles"][nm] = dict(R=R, rel=[r1, r2], parts_ok=okp, kept=kept)
        if kept: keep.append(nm)
        say(f"{nm:54s} {show(R)} | rel {r1:.2f} {r2:.2f} | {'KEPT' if kept else '-'}")
    say(f"kept: {keep if keep else 'none'}")
    combos = [c for n in range(1, len(keep) + 1) for c in itertools.combinations(keep, n) if len({CH[x][0] for x in c}) == len(c)]
    say(f"== {len(combos)} combinations (W2: the highest smaller rel, at least 1.05; growth above 0 at 0.8% in both eras; most invested 50% or less)"); best = None
    for c in combos:
        R = OUT["singles"][c[0]]["R"] if len(c) == 1 else both(rule(c)); r1, r2 = rel(R, "2004-12"), rel(R, "2013-19"); okp = all(v["avg"] is not None and v["avg"] > 0 for v in R["parts"].values())
        R8 = both(rule(c), side=.004); ok8 = all(R8[e]["perf"]["g"] > 0 for e in ("2004-12", "2013-19")); most = max(R[e]["most"] for e in ("2004-12", "2013-19"))
        ok = bool(min(r1, r2) >= 1.05 and okp and ok8 and most <= .5 + 1e-9); nm = " + ".join(x.split(" ")[0] for x in c)
        OUT["combos"][nm] = dict(changes=list(c), R=R, rel=[r1, r2], at08={e: R8[e]["perf"] for e in ("2004-12", "2013-19")}, most=most, eligible=ok)
        if ok and (best is None or min(r1, r2) > best[1] + 1e-12): best = (c, min(r1, r2))
        say(f"{nm:20s} {show(R)} | rel {r1:.2f} {r2:.2f} | 0.8% {fmt(R8['2004-12']['perf'])} / {fmt(R8['2013-19']['perf'])} | {'eligible' if ok else '-'}")
    OUT["W2"] = dict(changes=list(best[0]), rule=rule(best[0]), score=best[1]) if best else None
    say(f"W2: {' + '.join(best[0])} (smaller rel {best[1]:.2f})" if best else "no W2: no combination qualifies; only W1 is watched")
    json.dump(OUT, open(os.path.join(HERE, "r102_design.json"), "w"), indent=1, default=float); say(f"saved r102_design.json [{time.time() - T0:.0f}s]")

if MODE in ("trunc", "info"):
    DES = json.load(open(os.path.join(HERE, "r102_design.json"))); RULES = {"W1": rule()}
    if DES.get("W2"): RULES["W2"] = rule(DES["W2"]["changes"])
if MODE == "trunc":
    BF, XF = RD.panel("live"); d = BF.dates; fri = pd.Series(d, index=d).groupby(d.to_period("W-THU")).transform("max").values == d.values; OUT = []; allok = True
    for nm, r in RULES.items():
        kwF = kwargs(BF, XF, r); eF, tF, _ = sim(BF, kwF, "2013-01-01")
        for c in ["2014-12-25", "2016-06-30", "2020-03-26", "2026-06-25"]:
            k = int(np.where(fri & (d <= pd.Timestamp(c)))[0][-1]); n = k + 1; BT, XT = RD.panel("live", n=n); kwT = kwargs(BT, XT, r); eT, tT, OT = sim(BT, kwT, "2013-01-01")
            a_b = sorted((int(x.i), int(x.j), int(x.d1)) for x in tF.itertuples() if x.d1 <= k); b_b = sorted((int(x.i), int(x.j), int(x.d1)) for x in tT.itertuples())
            a_s = sorted((int(x.j), int(x.d1), int(x.xo)) for x in tF.itertuples() if x.xo <= k); b_s = sorted((int(x.j), int(x.d1), int(x.xo)) for x in tT.itertuples() if x.xo < BT.T)
            a_nb = sorted(int(x.j) for x in tF.itertuples() if x.d1 == k + 1); b_nb = sorted(int(x["j"]) for x in OT["buys"]) if OT["i"] == k else []
            a_ns = sorted(int(x.j) for x in tF.itertuples() if x.xo == k + 1); b_ns = sorted(int(j) for j, _ in OT["sells"]) if OT["i"] == k else []
            gap = float(np.abs(eT.values - eF.values[:n]).max()); cand_ok = bool((kwT["cross"] == kwF["cross"][:n]).all())
            ok = a_b == b_b and a_s == b_s and a_nb == b_nb and a_ns == b_ns and gap < 1e-9 and cand_ok; allok &= ok
            OUT.append(dict(rule=nm, cut=str(d[k].date()), buys=len(a_b), sales=len(a_s), gap=gap, ok=bool(ok)))
            say(f"{nm} cut {d[k].date()}: buys {len(a_b)} / {len(b_b)}, sales {len(a_s)} / {len(b_s)}, next-morning orders {len(b_nb)} buys {len(b_ns)} sales (full {len(a_nb)}, {len(a_ns)}), gap {gap:.1e} -> {'PASS' if ok else 'FAIL'}")
    say("truncation test:", "PASS at every cut" if allok else "FAIL"); json.dump(dict(cuts=OUT, all_pass=bool(allok)), open(os.path.join(HERE, "r102_trunc.json"), "w"), indent=1)
if MODE == "info":
    BY, XY = RD.panel("live"); OUT = {}; say("already seen for this family: information, not evidence")
    eS, _, _ = sim(BY, swing3_kwargs(BY, XY, True), "2013-01-01")
    for nm, r in RULES.items():
        eq, tk, _ = sim(BY, kwargs(BY, XY, r), "2013-01-01"); eq8, _, _ = sim(BY, kwargs(BY, XY, r), "2013-01-01", side=.004); eC = combined(eS, eq)
        OUT[nm] = {e: dict(c4=perf(eq, a, b), c8=perf(eq8, a, b), trades=tstats(BY, tk, a, b), combined=perf(eC, a, b), swing3=perf(eS, a, b), most=float(exposure(BY, tk).max()))
                   for e, (a, b) in (("2020-26", ("2020-01-01", "2026-12-31")), ("2023-26", ("2023-01-01", "2026-12-31")))}
        for e, v in OUT[nm].items():
            say(f"{nm} {e}: 0.4% {fmt(v['c4'])} | 0.8% {fmt(v['c8'])} | {ft(v['trades'])} | beside Swing 3 a day {fmt(v['combined'])} (alone {fmt(v['swing3'])})")
    json.dump(OUT, open(os.path.join(HERE, "r102_info.json"), "w"), indent=1, default=float)
