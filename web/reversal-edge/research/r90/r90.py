"""Round 90 (PREREG.md): four ways to handle Strategy A's daily cap - weekly first (C1), a bigger first-day cap (C2), carry
cap-skipped signals (C3), no 40-session block for cap-skipped signals (C4) - judged against A scaled to the same worst drawdown."""
import os, sys, json, time, numpy as np, pandas as pd, multiprocessing as mp
H90 = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(H90); sys.path.insert(0, os.path.join(SP, "r89"))
import r89
from r89 import *                 # A, W, QL, TCH, sig_y, L, ZL, ZWL, I04, plan_g, measure, shadow, account, trade_net, wf_from, MY, PB, I13, ERAS, ERA1, log
from r84 import ages, scaled_line, cash_cagr
SZ = (.0125, .01875, .025, .03125, .0375, .05, .0625, .075)      # sizes for "scaled A"

def rows_all(M, SIG, hold=40, i0=0):
    """every signal is a candidate (no 40-session block): i, j, d1, ex"""
    Of, T = M["Of"], M["T"]; ii, jj = np.where(SIG); m = ii >= i0; ii, jj = ii[m], jj[m]; d1 = ii + 1; ok = d1 < T; ii, jj, d1 = ii[ok], jj[ok], d1[ok]
    ok = np.isfinite(Of[d1, jj]) & (Of[d1, jj] > 0); ii, jj, d1 = ii[ok], jj[ok], d1[ok]
    SH = pd.DataFrame(dict(i=ii, j=jj, d1=d1, ex=d1 + hold)).astype(int); return SH[SH.ex < T].sort_values(["j", "i"]).reset_index(drop=True)

def plan_c(M, SH, slots=10, per_day=2, wk=None, first=None, carry=0, gap=20):
    """A's book with options: wk (weekly touches first), first (cap on the first signal day of a sell-off), carry (cap-skipped
    signals stay candidates for `carry` sessions, held 40 from their own entry). A stock already held is not bought again."""
    T = SH.reset_index(drop=True).copy(); n = len(T); TT = M["T"]; I, J, D1, EX = (T[c].values for c in ("i", "j", "d1", "ex"))
    rk = np.nan_to_num(M["VOL"][I, J], nan=-9e9); wv = wk[I, J].astype(int) if wk is not None else np.zeros(n, int)
    cap1 = {}
    if first is not None and n:
        for d, a in zip(D1, ages(T, gap)):
            if a == 0: cap1[int(d)] = first
    new = {}
    for k, d in enumerate(D1): new.setdefault(int(d), []).append(k)
    held, pend, take, why = [], {}, {}, np.array(["noslot"] * n, dtype=object)
    days = sorted(new); seq = range(days[0], days[-1] + carry + 1) if (carry and days) else days
    for d in seq:
        held = [h for h in held if h[0] > d]
        cand = [(k, True) for k in new.get(d, [])] + [(k, False) for k, e in pend.items() if e >= d]
        if not cand: continue
        cand.sort(key=lambda x: (-wv[x[0]], -rk[x[0]])); cap = cap1.get(d, per_day); cnt = 0
        for k, isnew in cand:
            if any(h[1] == J[k] for h in held): why[k] = "held"; continue
            if len(held) >= slots:
                if isnew: why[k] = "noslot"
                continue
            if cap is not None and cnt >= cap:
                if isnew: why[k] = "cap"
                if isnew and carry: pend[k] = d + carry
                continue
            xo = d + int(EX[k] - D1[k])
            if xo >= TT: why[k] = "end"; continue
            held.append((xo, J[k])); take[k] = (d, xo); cnt += 1; why[k] = "taken" if isnew else "carried"; pend.pop(k, None)
        pend = {k: e for k, e in pend.items() if e > d}
    T["taken"] = [k in take for k in range(n)]; T["d1"] = [take[k][0] if k in take else D1[k] for k in range(n)]
    T["xo"] = [take[k][1] if k in take else EX[k] for k in range(n)]; T["rk"] = rk; T["why"] = why; T["fill"] = np.nan; return T

def scaled(M, PL0, eras):
    P = {e: [] for e, *_ in eras}
    for s in SZ:
        eq = account(M, PL0, w=s)
        for e, a, b in eras: o = PB.perf(eq, a, b); P[e].append((o["dd"], o["cagr"]))
    return {e: scaled_line(P[e], cash_cagr(M, a, b)) for e, a, b in eras}, P

REF = {"A": dict(per_day=2), "A 1 a day": dict(per_day=1), "A 3 a day": dict(per_day=3)}
CANDS = {"C1": dict(wk=True), "C1 1 a day": dict(wk=True, per_day=1), "C1 3 a day": dict(wk=True, per_day=3),
         "C2": dict(first=4), "C2 first 3": dict(first=3), "C2 first 5": dict(first=5),
         "C3": dict(carry=5), "C3 carry 3": dict(carry=3), "C3 carry 10": dict(carry=10),
         "C4": dict(rows="all"), "C4 1 a day": dict(rows="all", per_day=1), "C4 3 a day": dict(rows="all", per_day=3)}
MAIN = ("C1", "C2", "C3", "C4"); NBR = {"C1": ("C1 1 a day", "C1 3 a day"), "C2": ("C2 first 3", "C2 first 5"), "C3": ("C3 carry 3", "C3 carry 10"),
                                       "C4": ("C4 1 a day", "C4 3 a day")}
COMP = {nm: {1: "A 1 a day", 3: "A 3 a day"}.get(c.get("per_day", 2), "A") for nm, c in CANDS.items()}

def books(M, SIG, WF, i0, names):
    SH = shadow(M, SIG, hold=40, i0=i0); SA = None; out = {}
    for nm in names:
        c = dict(REF, **CANDS)[nm]
        if c.get("rows") == "all":
            SA = rows_all(M, SIG, 40, i0) if SA is None else SA; base = SA
        else: base = SH
        out[nm] = plan_c(M, base, 10, c.get("per_day", 2), WF if c.get("wk") else None, c.get("first"), c.get("carry", 0))
    return out, SH

def yahoo_sig(PCT=None, PM=None): return sig_y(A, PCT, PM), TCH(A["q"])[1]
def lib_sig():
    zl, wl = QL[A["q"]]; ZF = PB._first(ZL, zl).values; WF = wf_from(ZWL, wl, L["D"], L["cols"]); return (ZF | WF) & (L["MS"] <= A["ms"])[:, None] & L["EL"], WF

def noise_one(seed):
    rng = np.random.default_rng(seed); P2 = PB.PCTv + rng.normal(0, .03, PB.PCTv.shape); M2 = PB.PMv + rng.normal(0, .0015, PB.PMv.shape)
    SIG, WF = yahoo_sig(P2, M2); B, _ = books(MY, SIG, WF, I13, ("A",) + MAIN); F, _ = scaled(MY, B["A"], ERAS); out = {}
    for c in MAIN:
        eq = account(MY, B[c], w=W); out[c] = {e: bool(PB.perf(eq, a, b)["cagr"] > F[e](PB.perf(eq, a, b)["dd"])) for e, a, b in ERAS}
    return out

def line(nm, r, F, eras):
    return f"   {nm:12s} " + " | ".join(f"{e} {100*r[e]['cagr']:+.2f}%/{100*r[e]['dd']:.1f}% (scaled {100*F[e](r[e]['dd']):+.2f}%) n{r[e]['trades']} w{100*r[e]['win']:.0f}% "
                                         f"avg{100*r[e]['avg']:+.1f}% stocks {100*r[e]['inv_avg']:.1f}%" for e, *_ in eras)

if __name__ == "__main__":
    t0 = time.time(); out = {}
    SIG, WF = yahoo_sig(); B, SH = books(MY, SIG, WF, I13, tuple(REF) + tuple(CANDS))
    PLg = plan_g(MY, SH, 10, 2); chk = int((PLg.sort_index().taken.values != B["A"].sort_index().taken.values).sum())
    log("check: plan_c(A) vs round 88 plan_g(A) taken rows differ in", chk, "of", len(SH), "| shadow rows", len(SH), "| all-signal rows", int(SIG[I13:].sum()))
    R = {nm: measure(MY, PL, W, ERAS) for nm, PL in B.items()}; FS = {}; PS = {}
    for ref in REF: FS[ref], PS[ref] = scaled(MY, B[ref], ERAS)
    log("A at each size (drawdown, growth):", {e: [(round(100 * d, 2), round(100 * g, 2)) for d, g in PS["A"][e]] for e, *_ in ERAS})
    log("full rule (snapshot), 2.5% positions; scaled = the comparator (A with the same daily cap) at the same worst drawdown:")
    for nm in tuple(REF) + tuple(CANDS): log(line(nm, R[nm], FS[COMP.get(nm, nm)], ERAS))
    why = {nm: {k: int(v) for k, v in pd.Series(PL.why.values).value_counts().items()} for nm, PL in B.items()}
    log("why per candidate row (taken / carried / cap / noslot / held / end):", why)
    out.update(check=chk, full=R, scaled_points=PS, why=why, time_full=time.time() - t0)
    # era 1: library 2004-12, simplified rule (no ML parts), same lines
    SL, WL = lib_sig(); BL, _ = books(L, SL, WL, I04, tuple(REF) + tuple(CANDS)); RL = {nm: measure(L, PL, W, (ERA1,)) for nm, PL in BL.items()}; FL = {}; PLp = {}
    for ref in REF: FL[ref], PLp[ref] = scaled(L, BL[ref], (ERA1,))
    log("era 1, library 2004-12, simplified rule, 2.5% positions:")
    for nm in tuple(REF) + tuple(CANDS): log(line(nm, RL[nm], FL[COMP.get(nm, nm)], (ERA1,)))
    out.update(era1=RL, era1_scaled_points=PLp)
    for nm in ("A",) + MAIN: log(f"   crisis-year drawdown {nm}: modern {R[nm]['crisis_dd']} | era 1 {RL[nm]['crisis_dd']}")
    with mp.Pool(4) as pool: NZ = pool.map(noise_one, range(100))
    NZs = {c: {e: float(np.mean([z[c][e] for z in NZ])) for e, *_ in ERAS} for c in MAIN}
    log("noise: share of 100 paired replays where the candidate beats that replay's scaled A:", NZs); out["noise_share"] = NZs
    dec = {}
    for c in MAIN:
        k1 = {e: bool(R[c][e]["cagr"] > R["A"][e]["cagr"] and R[c][e]["cagr"] > FS["A"][e](R[c][e]["dd"])) for e, *_ in ERAS}
        k2 = {n: {e: bool(R[n][e]["cagr"] > FS[COMP[n]][e](R[n][e]["dd"])) for e, *_ in ERAS} for n in NBR[c]}
        k3 = {e: bool(NZs[c][e] >= .70) for e, *_ in ERAS}; k4 = bool(RL[c]["2004-12"]["cagr"] > FL["A"]["2004-12"](RL[c]["2004-12"]["dd"]))
        dec[c] = dict(beats_A_and_scaled=k1, neighbours=k2, noise=k3, era1=k4,
                      passes=bool(all(k1.values()) and all(all(v.values()) for v in k2.values()) and all(k3.values()) and k4))
    log("decision:", dec); out["decision"] = dec; out["time"] = time.time() - t0
    json.dump(out, open(os.path.join(H90, "r90_results.json"), "w"), indent=1, default=float); log("done", round(time.time() - t0), "s")
