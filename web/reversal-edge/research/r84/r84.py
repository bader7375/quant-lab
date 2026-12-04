"""Round 84 (PREREG.md): extra slots that only the later signals may use - L (from session 6 of a sell-off) and T (inside the
market-turn window) - judged against the live plan scaled to the same worst drawdown, with plateau, noise and era-1 checks."""
import os, sys, json, numpy as np, pandas as pd, multiprocessing as mp
H84 = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(H84); sys.path.insert(0, os.path.join(SP, "r78"))
from eng import *                                   # round 78 engine (frozen snapshot + library), PB, log, ERAS, I13
W = .05; ERA1 = ("2004-12", "2004-01-01", "2012-12-31"); SIZES = (.025, .05, .075, .10, .125, .15); CRISES = (2006, 2008, 2015, 2020, 2022)

def ages(SH, gap=20):
    """sessions since the first signal day of the signal's sell-off (a new sell-off starts after `gap` sessions with no signal)."""
    days = np.array(sorted(SH.i.unique())); start = {}; cur = prev = None
    for i in days:
        if prev is None or i - prev > gap: cur = i
        start[i] = cur; prev = i
    return np.array([i - start[i] for i in SH.i.values])

def plan_x(M, SH, ok, extra, slots=5):
    """live slots plus `extra` slots that only rows with ok=True may use (extra slot first, then a main slot)."""
    T = SH.copy(); T["rk"] = np.nan_to_num(M["VOL"][T.i.values, T.j.values], nan=-9e9); T["xo"] = T.ex; T["fill"] = np.nan; T["ok"] = ok
    T = T.sort_values(["d1", "rk"], ascending=[True, False]); main, ext_, take, slot = [], [], [], {}
    for idx, d1, xo, okk in zip(T.index, T.d1.values, T.xo.values, T.ok.values):
        main = [x for x in main if x > d1]; ext_ = [x for x in ext_ if x > d1]
        if okk and len(ext_) < extra: ext_.append(xo); take.append(idx); slot[idx] = "extra"
        elif len(main) < slots: main.append(xo); take.append(idx); slot[idx] = "main"
    T["taken"] = T.index.isin(take); T["slot"] = T.index.map(lambda k: slot.get(k, "")); return T

def account_x(M, PL, w=.05, side=.002):
    """eng.account plus the share of the account in stocks at each close."""
    T = PL[PL.taken] if "taken" in PL else PL; Of, Cf, rate, TT = M["Of"], M["Cf"], M["cash"], M["T"]
    ent = {}; exo = {}
    for r in T.itertuples(): ent.setdefault(r.d1, []).append(r.Index); exo.setdefault(r.xo, []).append(r.Index)
    eq = np.ones(TT); inv = np.zeros(TT); cashv = 1.0; sh = {}; rows = T.to_dict("index"); t0 = int(T.d1.min()) if len(T) else 0
    for t in range(max(t0 - 1, 1), TT):
        prev = eq[t - 1]; cashv *= 1 + rate[t]
        for k in exo.get(t, []):
            if k in sh: cashv += sh[k] * Of[t, rows[k]["j"]] * (1 - side); del sh[k]
        for k in ent.get(t, []):
            px = Of[t, rows[k]["j"]]
            if np.isfinite(px) and px > 0: alloc = rows[k].get("w", w) * prev; sh[k] = alloc / (px * (1 + side)); cashv -= alloc
        stock = sum(s * Cf[t, rows[k]["j"]] for k, s in sh.items()); eq[t] = cashv + stock; inv[t] = stock / eq[t]
    return pd.Series(eq, index=M["D"]), pd.Series(inv, index=M["D"])

def cash_cagr(M, a, b):
    eq = pd.Series(np.cumprod(1 + M["cash"]), index=M["D"]); return PB.perf(eq, a, b)["cagr"]

def scaled_line(pts, cash_g):
    """pts: [(dd, cagr)] of live at SIZES -> f(dd) growth of live scaled to that drawdown."""
    p = sorted(pts); xs = [0.0] + [d for d, _ in p]; ys = [cash_g] + [g for _, g in p]
    def f(dd):
        if dd <= xs[-1]: return float(np.interp(dd, xs, ys))
        s = (ys[-1] - ys[-2]) / (xs[-1] - xs[-2]); return float(ys[-1] + s * (dd - xs[-1]))
    return f

def books(M, SIG, i0):
    """name -> plan table for live, L, T and their neighbours."""
    SH = shadow(M, SIG, i0=i0).reset_index(drop=True); age = ages(SH); turn = M["GATE"][SH.i.values]; out = {}
    out["live"] = plan_x(M, SH, np.zeros(len(SH), bool), 0)
    for nm, k, a in (("L", 3, 6), ("L x2", 2, 6), ("L x4", 4, 6), ("L s3", 3, 3), ("L s10", 3, 10)): out[nm] = plan_x(M, SH, age >= a, k)
    for nm, k in (("T", 3), ("T x2", 2), ("T x4", 4)): out[nm] = plan_x(M, SH, turn, k)
    return out

def evaluate(M, B, eras):
    R = {}; curves = {}
    for nm, PL in B.items():
        eq, inv = account_x(M, PL, w=W); tk = PL[PL.taken]; n = trade_net(M, tk); y = M["D"][tk.i.values].year; curves[nm] = eq; R[nm] = {}
        for e, a, b in eras:
            o = PB.perf(eq, a, b); m = (y >= int(a[:4])) & (y <= int(b[:4])); x = n[m]; xe = n[m & (tk.slot.values == "extra")]; iv = inv.loc[a:b]
            R[nm][e] = dict(cagr=o["cagr"], dd=o["dd"], ratio=o["ratio"], worst_year=o["worst_year"], trades=int(m.sum()),
                            win=float((x > 0).mean()) if m.any() else np.nan, avg=float(x.mean()) if m.any() else np.nan,
                            extra_n=int(len(xe)), extra_win=float((xe > 0).mean()) if len(xe) else np.nan, extra_avg=float(xe.mean()) if len(xe) else np.nan,
                            inv_avg=float(iv.mean()), inv_max=float(iv.max()))
        R[nm]["crisis_dd"] = {str(y_): float(-(eq.loc[f"{y_}-01-01":f"{y_}-12-31"] / eq.loc[f"{y_}-01-01":f"{y_}-12-31"].cummax() - 1).min())
                              for y_ in CRISES if len(eq.loc[f"{y_}-01-01":f"{y_}-12-31"])}
    return R, curves

def scaled_for(M, PL0, eras):
    """per era: the scaled-live function and the points."""
    F = {}; P = {}
    for e, a, b in eras: P[e] = []
    for s in SIZES:
        eq = account(M, PL0, w=s)
        for e, a, b in eras: o = PB.perf(eq, a, b); P[e].append((o["dd"], o["cagr"]))
    for e, a, b in eras: F[e] = scaled_line(P[e], cash_cagr(M, a, b))
    return F, P

def show(R, F, eras, title):
    log(title)
    for nm, r in R.items():
        log(f"   {nm:6s} " + " | ".join(f"{e} {100*r[e]['cagr']:+.2f}%/{100*r[e]['dd']:.1f}% (scaled live {100*F[e](r[e]['dd']):+.2f}%) n{r[e]['trades']} "
                                       f"w{100*r[e]['win']:.0f}% avg{100*r[e]['avg']:+.1f}% extra n{r[e]['extra_n']} w{100*np.nan_to_num(r[e]['extra_win']):.0f}% "
                                       f"avg{100*np.nan_to_num(r[e]['extra_avg']):+.1f}% in stocks {100*r[e]['inv_avg']:.1f}%/max {100*r[e]['inv_max']:.0f}%" for e, *_ in eras))

MY = yahoo()
def noise_one(seed):
    rng = np.random.default_rng(seed); P2 = PB.PCTv + rng.normal(0, .03, PB.PCTv.shape); M2 = PB.PMv + rng.normal(0, .0015, PB.PMv.shape)
    SIG = (PB.ZFIRST | PB.WFIRST) & (M2 > 0)[:, None] & (PB.MS <= PB.MS_GATE)[:, None] & (np.nan_to_num(P2, nan=-1) >= .5) & PB.EL & ~PB.LOSS
    B = books(MY, SIG, I13); F, _ = scaled_for(MY, B["live"], ERAS); out = {}
    for c in ("L", "T"):
        eq = account(MY, B[c], w=W); out[c] = {}
        for e, a, b in ERAS: o = PB.perf(eq, a, b); out[c][e] = bool(o["cagr"] > F[e](o["dd"]))
    return out

if __name__ == "__main__":
    out = {}
    # engine check: the live book through plan_x / account_x equals round 78's plan / account
    SH0 = shadow(MY, PB.signals(), i0=I13); a1 = account(MY, plan(MY, SH0), w=W); B = books(MY, PB.signals(), I13); a2, _ = account_x(MY, B["live"], w=W)
    log("engine check (max curve difference vs round 78):", float(np.abs(a1.values - a2.values).max()))
    R, C = evaluate(MY, B, ERAS); F, P = scaled_for(MY, B["live"], ERAS)
    log("live at each size (drawdown, growth):", {e: [(round(100 * d, 2), round(100 * g, 2)) for d, g in P[e]] for e, *_ in ERAS})
    show(R, F, ERAS, "full live rule (snapshot), 5% positions:"); out["full"] = R; out["scaled_points"] = P
    # era 1 and the simplified rule on 2013-26
    L = library(); i04 = int(np.searchsorted(L["D"].values, np.datetime64("2004-01-01")))
    BL = books(L, sig_simple(L), i04); RL, CL = evaluate(L, BL, (ERA1,)); FL, PLp = scaled_for(L, BL["live"], (ERA1,))
    show(RL, FL, (ERA1,), "era 1, library 2004-12, simplified rule:"); out["era1"] = RL; out["era1_scaled_points"] = PLp
    BS = books(MY, sig_simple(MY), I13); RS, _ = evaluate(MY, BS, ERAS); FS, _ = scaled_for(MY, BS["live"], ERAS)
    show(RS, FS, ERAS, "simplified rule on 2013-26 (link between the eras):"); out["simple_yahoo"] = RS
    for nm in ("live", "L", "T"): log(f"   crisis-year drawdown {nm}: modern {R[nm]['crisis_dd']} | era 1 {RL[nm]['crisis_dd']}")
    with mp.Pool(4) as pool: NZ = pool.map(noise_one, range(100))
    NZs = {c: {e: float(np.mean([z[c][e] for z in NZ])) for e, *_ in ERAS} for c in ("L", "T")}
    log("noise: share of 100 paired replays where the candidate beats that replay's scaled live:", NZs); out["noise_share"] = NZs
    dec = {}
    for c, nbs in (("L", ("L x2", "L x4", "L s3", "L s10")), ("T", ("T x2", "T x4"))):
        k1 = all(R[c][e]["cagr"] > R["live"][e]["cagr"] and R[c][e]["cagr"] > F[e](R[c][e]["dd"]) for e, *_ in ERAS)
        k2 = all(R[n][e]["cagr"] > F[e](R[n][e]["dd"]) for n in nbs for e, *_ in ERAS)
        k3 = all(NZs[c][e] >= .70 for e, *_ in ERAS)
        k4 = RL[c]["2004-12"]["cagr"] > FL["2004-12"](RL[c]["2004-12"]["dd"])
        dec[c] = dict(beats_live_and_scaled=k1, plateau=k2, noise=k3, era1=k4, passes=bool(k1 and k2 and k3 and k4))
    log("decision:", dec); out["decision"] = dec
    json.dump(out, open(os.path.join(H84, "r84_results.json"), "w"), indent=1, default=float); log("done")
