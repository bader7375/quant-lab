"""Round 88 (PREREG.md): the user's goal - less risk, more reward, more signals - tested at one size per candidate.
G1 10 slots; G2 10 slots + at most 2 new buys a day; G3 G2 + the 3% stretch-Z lines. Size set on 2013-19 to a 6.0% worst drawdown."""
import os, sys, json, gzip, base64, numpy as np, pandas as pd, multiprocessing as mp
H88 = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(H88); sys.path.insert(0, os.path.join(SP, "r84"))
import r84
from r84 import account_x                          # round 84: round 78's account plus the share in stocks
from eng import *                                   # round 78 engine (frozen snapshot + library), PB, log, ERAS, I13
ERA1 = ("2004-12", "2004-01-01", "2012-12-31"); DD_TARGET = .060; CRISES = (2006, 2008, 2015, 2020, 2022)
MY = r84.MY; D = MY["D"]; COLS = list(MY["cols"])

# ---------------------------------------------------------------- stretch-Z lines and first touches
def wf_from(ZW, line, Dx, cols):
    wf = (ZW <= line) & ~(ZW <= line).shift(1, fill_value=False); ix = np.searchsorted(Dx.values, wf.index.values)
    WF = np.zeros((len(Dx), len(cols)), bool); WF[ix] = wf.reindex(columns=cols).fillna(False).values; return WF
def lines_yahoo():
    yr = D.year.values; m = PB.EL & ((yr >= 2013) & (yr <= 2019))[:, None]; zd = PB.ZC.values[m]; zd = zd[np.isfinite(zd)]
    ix = np.searchsorted(D.values, PB.ZW.index.values); ELw = PB.EL[ix]; yw = D[ix].year.values; mw = ELw & ((yw >= 2013) & (yw <= 2019))[:, None]
    zw = PB.ZW.reindex(columns=COLS).values[mw]; zw = zw[np.isfinite(zw)]
    q = {p: (float(np.quantile(zd, p)), float(np.quantile(zw, p))) for p in (.02, .025, .03, .04)}
    shift = abs(q[.02][0] - PB.ZLINE) > .05 or abs(q[.02][1] - PB.WLINE) > .05
    L = {p: ((PB.ZLINE + v[0] - q[.02][0], PB.WLINE + v[1] - q[.02][1]) if shift else v) for p, v in q.items()}
    return q, shift, L
def touches_yahoo(dl, wl):
    return PB._first(PB.ZC, dl).values, wf_from(PB.ZW, wl, D, COLS)
def lib_close(M):
    t = gzip.decompress(base64.b64decode(open(os.path.join(SP, "r78", "libdata", "tadawul_gz_base64.txt")).read().strip())).decode()
    rows, cur, F = [], None, {}
    for line in t.split("\n"):
        if not line: continue
        if line[0] == "#":
            if cur is not None: F[cur] = rows
            cur, rows = line[1:].split("|")[0], []; continue
        rows.append(line.split(","))
    if cur is not None: F[cur] = rows
    fr = {}
    for s, rr in F.items():
        df = pd.DataFrame(rr, columns=["d", "o", "h", "l", "c", "v"]); df.index = pd.to_datetime(df.d, format="%Y%m%d"); fr[s] = df.drop(columns="d").apply(pd.to_numeric, errors="coerce")
    idx = sorted(set().union(*[x.index for x in fr.values()])); g = lambda k: pd.DataFrame({s: d[k] for s, d in fr.items()}).reindex(idx)
    C, V = g("c"), g("v"); bad = (V <= 0) | V.isna() | C.isna() | (C <= 0); C[bad] = np.nan
    return C.reindex(index=M["D"], columns=M["cols"])
def lib_weekly_z(C):
    Dx = C.index; wk = Dx.to_period("W-THU"); wend = pd.Series(Dx, index=Dx).groupby(wk).max(); Cw = C.groupby(wk).last(); Cw.index = wend.reindex(Cw.index).values
    r = np.log(Cw.where(Cw > 0)).diff().clip(-.6, .6); sd = r.rolling(60, min_periods=40).std()
    z = [r.rolling(k, min_periods=int(.8 * k)).sum() / (sd.shift(k) * np.sqrt(k)) for k in (10, 20, 60)]; return (z[0] + z[1] + z[2]) / 3

# ---------------------------------------------------------------- signals, book, account
def sig_full(ZF, WF, PCT=None, PM=None):
    PCT = PB.PCTv if PCT is None else PCT; PM = PB.PMv if PM is None else PM
    return (ZF | WF) & (PM > 0)[:, None] & (PB.MS <= PB.MS_GATE)[:, None] & (np.nan_to_num(PCT, nan=-1) >= .5) & PB.EL & ~PB.LOSS
def sig_lib(M, ZF, WF): return (ZF | WF) & (M["MS"] <= PB.MS_GATE)[:, None] & M["EL"]
def plan_g(M, SH, slots=5, per_day=None):
    T = SH.copy(); T["rk"] = np.nan_to_num(M["VOL"][T.i.values, T.j.values], nan=-9e9); T["xo"] = T.ex; T["fill"] = np.nan
    T = T.sort_values(["d1", "rk"], ascending=[True, False]); held = []; take = []; cnt = {}
    for idx, d1, xo in zip(T.index, T.d1.values, T.xo.values):
        held = [x for x in held if x > d1]
        if len(held) >= slots: continue
        if per_day is not None and cnt.get(d1, 0) >= per_day: continue
        held.append(xo); take.append(idx); cnt[d1] = cnt.get(d1, 0) + 1
    T["taken"] = T.index.isin(take); return T
def calibrate(M, PL, a="2013-01-01", b="2019-12-31", target=DD_TARGET):
    lo, hi = .005, .15
    for _ in range(30):
        w = (lo + hi) / 2; dd = PB.perf(account(M, PL, w=w), a, b)["dd"]
        if abs(dd - target) < 2e-5: break
        lo, hi = (w, hi) if dd < target else (lo, w)
    return w
def measure(M, PL, w, eras):
    eq, inv = account_x(M, PL, w=w); tk = PL[PL.taken]; n = trade_net(M, tk); y = M["D"][tk.i.values].year; out = {"w": w}
    for e, a, b in eras:
        o = PB.perf(eq, a, b); m = (y >= int(a[:4])) & (y <= int(b[:4])); x = n[m]; iv = inv.loc[a:b]
        out[e] = dict(cagr=o["cagr"], dd=o["dd"], ratio=o["ratio"], worst_year=o["worst_year"], trades=int(m.sum()),
                      win=float((x > 0).mean()) if m.any() else np.nan, avg=float(x.mean()) if m.any() else np.nan, inv_avg=float(iv.mean()), inv_max=float(iv.max()))
    out["crisis_dd"] = {str(y_): float(-(eq.loc[f"{y_}-01-01":f"{y_}-12-31"] / eq.loc[f"{y_}-01-01":f"{y_}-12-31"].cummax() - 1).min()) for y_ in CRISES if len(eq.loc[f"{y_}-01-01":f"{y_}-12-31"]) > 5}
    return out
def goal(r, base, e): return r[e]["dd"] < base[e]["dd"] and r[e]["cagr"] > base[e]["cagr"] and r[e]["trades"] > base[e]["trades"]
def goal_ab(r, base, e): return r[e]["dd"] < base[e]["dd"] and r[e]["cagr"] > base[e]["cagr"]

CFG = {"live": dict(slots=5, per_day=None, q=.02), "G1": dict(slots=10, per_day=None, q=.02), "G1 8 slots": dict(slots=8, per_day=None, q=.02),
       "G1 15 slots": dict(slots=15, per_day=None, q=.02), "G2": dict(slots=10, per_day=2, q=.02), "G2 1 a day": dict(slots=10, per_day=1, q=.02),
       "G2 3 a day": dict(slots=10, per_day=3, q=.02), "G3": dict(slots=10, per_day=2, q=.03), "G3 2.5% lines": dict(slots=10, per_day=2, q=.025),
       "G3 4% lines": dict(slots=10, per_day=2, q=.04)}
MAIN = ("G1", "G2", "G3"); NBR = {"G1": ("G1 8 slots", "G1 15 slots"), "G2": ("G2 1 a day", "G2 3 a day"), "G3": ("G3 2.5% lines", "G3 4% lines")}
Q, SHIFTED, LINES = lines_yahoo(); TOUCH = {q: touches_yahoo(*LINES[q]) if q != .02 else (PB.ZFIRST, PB.WFIRST) for q in (.02, .025, .03, .04)}
SIZES = {}
def noise_one(seed):
    rng = np.random.default_rng(seed); P2 = PB.PCTv + rng.normal(0, .03, PB.PCTv.shape); M2 = PB.PMv + rng.normal(0, .0015, PB.PMv.shape); R = {}
    for nm in ("live",) + MAIN:
        c = CFG[nm]; ZF, WF = TOUCH[c["q"]]; PL = plan_g(MY, shadow(MY, sig_full(ZF, WF, P2, M2), i0=I13), c["slots"], c["per_day"])
        eq = account(MY, PL, w=SIZES[nm]); R[nm] = {e: PB.perf(eq, a, b) for e, a, b in ERAS}
    return {nm: {e: bool(R[nm][e]["dd"] < R["live"][e]["dd"] and R[nm][e]["cagr"] > R["live"][e]["cagr"]) for e, *_ in ERAS} for nm in MAIN}

if __name__ == "__main__":
    out = {}
    zf_chk = int((PB._first(PB.ZC, PB.ZLINE).values != PB.ZFIRST).sum()); wf_chk = int((wf_from(PB.ZW, PB.WLINE, D, COLS) != PB.WFIRST).sum())
    log("checks: daily / weekly first touches rebuilt at the live lines differ from the plan book in", zf_chk, "/", wf_chk, "cells")
    log("2013-19 quantiles (daily, weekly):", {p: (round(v[0], 3), round(v[1], 3)) for p, v in Q.items()}, "| shift used:", SHIFTED)
    log("lines used:", {p: (round(v[0], 3), round(v[1], 3)) for p, v in LINES.items()})
    out.update(checks=dict(daily=zf_chk, weekly=wf_chk), quantiles=Q, shifted=SHIFTED, lines=LINES)
    PLS = {}
    for nm, c in CFG.items():
        ZF, WF = TOUCH[c["q"]]; PLS[nm] = plan_g(MY, shadow(MY, sig_full(ZF, WF), i0=I13), c["slots"], c["per_day"])
        SIZES[nm] = .05 if nm == "live" else calibrate(MY, PLS[nm])
    R = {nm: measure(MY, PLS[nm], SIZES[nm], ERAS) for nm in CFG}
    log("full rule (snapshot); each candidate at its own size (2013-19 worst drawdown 6.0%):")
    for nm, r in R.items():
        log(f"   {nm:14s} size {100*r['w']:.2f}% " + " | ".join(f"{e} {100*r[e]['cagr']:+.2f}%/{100*r[e]['dd']:.1f}% n{r[e]['trades']} w{100*r[e]['win']:.0f}% avg{100*r[e]['avg']:+.1f}% "
                                                           f"stocks {100*r[e]['inv_avg']:.1f}%/max {100*r[e]['inv_max']:.0f}% goal {'YES' if goal(r, R['live'], e) else 'no'}" for e, *_ in ERAS))
    out["full"] = R; out["sizes"] = SIZES
    # era 1: same sizes, simplified rule, the same numeric lines
    L = library(); CL = lib_close(L); ZL = stretch(CL); ZWL = lib_weekly_z(CL); i04 = int(np.searchsorted(L["D"].values, np.datetime64("2004-01-01")))
    chk = int((PB._first(ZL, PB.ZLINE).values != L["ZF"]).sum()) + int((wf_from(ZWL, PB.WLINE, L["D"], L["cols"]) != L["WF"]).sum())
    log("library check: first touches rebuilt at the live lines differ from round 78's library in", chk, "cells")
    RL = {}
    for nm in ("live",) + MAIN:
        c = CFG[nm]; dl, wl = LINES[c["q"]] if c["q"] != .02 else (PB.ZLINE, PB.WLINE)
        ZF = L["ZF"] if c["q"] == .02 else PB._first(ZL, dl).values; WF = L["WF"] if c["q"] == .02 else wf_from(ZWL, wl, L["D"], L["cols"])
        PL = plan_g(L, shadow(L, sig_lib(L, ZF, WF), i0=i04), c["slots"], c["per_day"]); RL[nm] = measure(L, PL, SIZES[nm], (ERA1,))
    log("era 1, library 2004-12, simplified rule, same sizes:")
    for nm, r in RL.items():
        e = "2004-12"; log(f"   {nm:14s} size {100*r['w']:.2f}% {e} {100*r[e]['cagr']:+.2f}%/{100*r[e]['dd']:.1f}% n{r[e]['trades']} w{100*r[e]['win']:.0f}% avg{100*r[e]['avg']:+.1f}% "
                           f"stocks {100*r[e]['inv_avg']:.1f}%/max {100*r[e]['inv_max']:.0f}% goal {'YES' if goal(r, RL['live'], e) else 'no'}")
    out["era1"] = RL
    for nm in ("live",) + MAIN: log(f"   crisis-year drawdown {nm}: modern {R[nm]['crisis_dd']} | era 1 {RL[nm]['crisis_dd']}")
    with mp.Pool(4) as pool: NZ = pool.map(noise_one, range(100))
    NZs = {nm: {e: float(np.mean([z[nm][e] for z in NZ])) for e, *_ in ERAS} for nm in MAIN}
    log("noise: share of 100 replays with less drawdown and more growth than that replay's live:", NZs); out["noise_share"] = NZs
    dec = {}
    for nm in MAIN:
        k1 = {e: goal(R[nm], R["live"], e) for e, *_ in ERAS}; k1["2004-12"] = goal(RL[nm], RL["live"], "2004-12")
        k2 = {n: all(goal(R[n], R["live"], e) for e, *_ in ERAS) for n in NBR[nm]}; k3 = all(NZs[nm][e] >= .70 for e, *_ in ERAS)
        dec[nm] = dict(goal_by_period=k1, neighbours=k2, noise=k3, meets_goal=bool(all(k1.values()) and all(k2.values()) and k3))
    log("decision:", dec); out["decision"] = dec
    json.dump(out, open(os.path.join(H88, "r88_results.json"), "w"), indent=1, default=float); log("done")
