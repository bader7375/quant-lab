"""Round 91 (PREREG.md): Strategy A's position size by sell-off breadth - 3.75% when few stocks are stretched, 1.25% when many."""
import os, sys, json, time, numpy as np, pandas as pd, multiprocessing as mp
H91 = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(H91); sys.path.insert(0, os.path.join(SP, "r90"))
import r90
from r90 import *                 # plan_c, scaled, books, yahoo_sig, lib_sig, measure, account, MY, L, ZL, PB, I13, I04, ERAS, ERA1, W, log
ZLINE_A = QL[A["q"]][0]
def breadth(Z, EL): el = np.asarray(EL, bool); return ((np.asarray(Z) <= ZLINE_A) & el).sum(1) / np.maximum(el.sum(1), 1)
BRY = breadth(PB.ZC.values, PB.EL); BRL = breadth(ZL.values, L["EL"])
def sized(PL, BR, tau, hi=.0375, lo=.0125):
    P = PL.copy(); P["w"] = np.where(BR[P.i.values] < tau, hi, lo); return P

def noise_one(seed, tau):
    rng = np.random.default_rng(seed); P2 = PB.PCTv + rng.normal(0, .03, PB.PCTv.shape); M2 = PB.PMv + rng.normal(0, .0015, PB.PMv.shape)
    SIG, WF = yahoo_sig(P2, M2); B, _ = books(MY, SIG, WF, I13, ("A",)); F, _ = scaled(MY, B["A"], ERAS); eq = account(MY, sized(B["A"], BRY, tau), w=W)
    return {e: bool(PB.perf(eq, a, b)["cagr"] > F[e](PB.perf(eq, a, b)["dd"])) for e, a, b in ERAS}
def _nz(seed): return noise_one(seed, TAU[0])
TAU = [None]

def line(nm, r, F, eras):
    return f"   {nm:16s} " + " | ".join(f"{e} {100*r[e]['cagr']:+.2f}%/{100*r[e]['dd']:.1f}% (scaled A {100*F[e](r[e]['dd']):+.2f}%) n{r[e]['trades']} "
                                         f"stocks {100*r[e]['inv_avg']:.1f}%/max {100*r[e]['inv_max']:.0f}%" for e, *_ in eras)

if __name__ == "__main__":
    t0 = time.time(); out = {}
    SIG, WF = yahoo_sig(); B, SH = books(MY, SIG, WF, I13, ("A",)); PA = B["A"]
    yrs = MY["D"][SH.i.values].year; des = (yrs >= 2013) & (yrs <= 2019); br = BRY[SH.i.values[des]]
    Q = {k: float(np.quantile(br, k)) for k in (.35, .5, .65)}; TAU[0] = Q[.5]
    log("breadth of A's candidate signals 2013-19 (share of eligible stocks at or below", ZLINE_A, "):", {k: round(100 * v, 2) for k, v in Q.items()},
        "| all days median", round(100 * float(np.median(BRY[I13:])), 2))
    tk = PA[PA.taken]; nb = BRY[tk.i.values] < Q[.5]; n = trade_net(MY, tk); y = MY["D"][tk.i.values].year
    for a, b in ((2013, 2019), (2020, 2026)):
        m = (y >= a) & (y <= b)
        for lab, s in (("narrow", nb), ("broad", ~nb)):
            x = n[m & s]; log(f"   A's trades {a}-{b % 100} {lab:6s}: n{len(x)} win {100 * (x > 0).mean():.0f}% avg {100 * x.mean():+.1f}%" if len(x) else f"   {a} {lab}: none")
    FS, PS = scaled(MY, PA, ERAS); R = {"A": measure(MY, PA, W, ERAS)}
    CF = {"B1": (Q[.5], .0375, .0125), "B1 35th pct": (Q[.35], .0375, .0125), "B1 65th pct": (Q[.65], .0375, .0125), "B1 mild (info)": (Q[.5], .03125, .01875)}
    for nm, (tau, hi, lo) in CF.items(): R[nm] = measure(MY, sized(PA, BRY, tau, hi, lo), W, ERAS)
    log("full rule (snapshot); scaled A = A with other position sizes at the same worst drawdown:")
    for nm in R: log(line(nm, R[nm], FS, ERAS))
    out.update(quantiles=Q, full=R, scaled_points=PS)
    SL, WL = lib_sig(); BL, _ = books(L, SL, WL, I04, ("A",)); FL, PLp = scaled(L, BL["A"], (ERA1,)); RL = {"A": measure(L, BL["A"], W, (ERA1,))}
    for nm, (tau, hi, lo) in CF.items(): RL[nm] = measure(L, sized(BL["A"], BRL, tau, hi, lo), W, (ERA1,))
    tkl = BL["A"][BL["A"].taken]; nbl = BRL[tkl.i.values] < Q[.5]; nl = trade_net(L, tkl); yl = L["D"][tkl.i.values].year; ml = (yl >= 2004) & (yl <= 2012)
    for lab, s in (("narrow", nbl), ("broad", ~nbl)):
        x = nl[ml & s]; log(f"   era-1 A's trades 2004-12 {lab:6s}: n{len(x)} win {100 * (x > 0).mean():.0f}% avg {100 * x.mean():+.1f}%" if len(x) else f"   era 1 {lab}: none")
    log("era 1, library 2004-12, simplified rule:")
    for nm in RL: log(line(nm, RL[nm], FL, (ERA1,)))
    out.update(era1=RL, era1_scaled_points=PLp)
    for nm in ("A", "B1"): log(f"   crisis-year drawdown {nm}: modern {R[nm]['crisis_dd']} | era 1 {RL[nm]['crisis_dd']}")
    with mp.Pool(4) as pool: NZ = pool.map(_nz, range(100))
    NZs = {e: float(np.mean([z[e] for z in NZ])) for e, *_ in ERAS}; log("noise: share of 100 paired replays where B1 beats that replay's scaled A:", NZs); out["noise_share"] = NZs
    k1 = {e: bool(R["B1"][e]["cagr"] > R["A"][e]["cagr"] and R["B1"][e]["cagr"] > FS[e](R["B1"][e]["dd"])) for e, *_ in ERAS}
    k2 = {nm: {e: bool(R[nm][e]["cagr"] > FS[e](R[nm][e]["dd"])) for e, *_ in ERAS} for nm in ("B1 35th pct", "B1 65th pct")}
    k3 = {e: bool(NZs[e] >= .70) for e, *_ in ERAS}; k4 = bool(RL["B1"]["2004-12"]["cagr"] > FL["2004-12"](RL["B1"]["2004-12"]["dd"]))
    dec = dict(beats_A_and_scaled=k1, neighbours=k2, noise=k3, era1=k4, passes=bool(all(k1.values()) and all(all(v.values()) for v in k2.values()) and all(k3.values()) and k4))
    log("decision:", dec); out["decision"] = dec
    json.dump(out, open(os.path.join(H91, "r91_results.json"), "w"), indent=1, default=float); log("done", round(time.time() - t0), "s")
