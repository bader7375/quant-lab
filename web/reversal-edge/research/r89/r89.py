"""Round 89 (PREREG.md): fragility audit of Strategy A - surfaces, noise band, knife-edge census."""
import os, sys, json, numpy as np, pandas as pd, multiprocessing as mp
H89 = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(H89); sys.path.insert(0, os.path.join(SP, "r88"))
import r88
from r88 import *                                    # plan_g, measure, touches_yahoo, lib_close, lib_weekly_z, wf_from, MY, PB, I13, ERAS
W = .025; A = dict(slots=10, per_day=2, q=.03, hold=40, ml=.5, pm=0.0, ms=-1.18)
yr = D.year.values; _m = PB.EL & ((yr >= 2013) & (yr <= 2019))[:, None]; _zd = PB.ZC.values[_m]; _zd = _zd[np.isfinite(_zd)]
_ix = np.searchsorted(D.values, PB.ZW.index.values); _mw = PB.EL[_ix] & ((D[_ix].year.values >= 2013) & (D[_ix].year.values <= 2019))[:, None]
_zw = PB.ZW.reindex(columns=COLS).values[_mw]; _zw = _zw[np.isfinite(_zw)]
QL = {q: (round(float(np.quantile(_zd, q)), 2), round(float(np.quantile(_zw, q)), 2)) for q in (.025, .0275, .03, .035, .04)}
QL[.03] = (-2.22, -1.87)                               # the live A lines (rounded)
_TC = {}
def TCH(q):
    if q not in _TC: _TC[q] = touches_yahoo(*QL[q])
    return _TC[q]
def sig_y(c, PCT=None, PM=None):
    PCT = PB.PCTv if PCT is None else PCT; PM = PB.PMv if PM is None else PM; ZF, WF = TCH(c["q"])
    return (ZF | WF) & (PM > c["pm"])[:, None] & (PB.MS <= c["ms"])[:, None] & (np.nan_to_num(PCT, nan=-1) >= c["ml"]) & PB.EL & ~PB.LOSS
def run_y(c, PCT=None, PM=None):
    PL = plan_g(MY, shadow(MY, sig_y(c, PCT, PM), hold=c["hold"], i0=I13), c["slots"], c["per_day"]); return measure(MY, PL, W, ERAS), PL
L = library(); CL = lib_close(L); ZL = stretch(CL); ZWL = lib_weekly_z(CL); I04 = int(np.searchsorted(L["D"].values, np.datetime64("2004-01-01")))
def run_l(c):
    zl, wl = QL[c["q"]]; ZF = PB._first(ZL, zl).values; WF = wf_from(ZWL, wl, L["D"], L["cols"])
    S = (ZF | WF) & (L["MS"] <= c["ms"])[:, None] & L["EL"]
    PL = plan_g(L, shadow(L, S, hold=c["hold"], i0=I04), c["slots"], c["per_day"]); return measure(L, PL, W, (ERA1,))
GRID = {"slots": [6, 8, 10, 12, 15], "per_day": [1, 2, 3, 4, None], "q": [.025, .0275, .03, .035, .04], "hold": [30, 35, 40, 45, 50],
        "ml": [.40, .45, .50, .55, .60], "pm": [-.0025, 0.0, .0025], "ms": [-.8, -1.0, -1.18, -1.4, -1.6]}
ERA1_OK = ("slots", "per_day", "q", "hold", "ms")
def noise_one(seed):
    rng = np.random.default_rng(seed); P2 = PB.PCTv + rng.normal(0, .03, PB.PCTv.shape); M2 = PB.PMv + rng.normal(0, .0015, PB.PMv.shape)
    r, _ = run_y(A, P2, M2); return {e: (r[e]["cagr"], r[e]["dd"]) for e, *_ in ERAS}
if __name__ == "__main__":
    out = {"lines": {str(k): v for k, v in QL.items()}}; R = {}; RL = {}
    log("lines by quantile (daily, weekly):", QL)
    for k, vals in GRID.items():
        for v in vals:
            c = dict(A); c[k] = v; nm = f"{k}={v}"; R[nm], _ = run_y(c)
            if k in ERA1_OK: RL[nm] = run_l(c)
            e1 = f" | 2004-12 {100*RL[nm]['2004-12']['cagr']:+.2f}%/{100*RL[nm]['2004-12']['dd']:.1f}% n{RL[nm]['2004-12']['trades']}" if nm in RL else ""
            log(f"   {nm:14s} " + " | ".join(f"{e} {100*R[nm][e]['cagr']:+.2f}%/{100*R[nm][e]['dd']:.1f}% n{R[nm][e]['trades']}" for e, *_ in ERAS) + e1)
    out["full"] = R; out["era1"] = RL
    base, PLA = run_y(A); tk = PLA[PLA.taken].copy(); pct = PB.PCTv[tk.i.values, tk.j.values]; pmv = PB.PMv[tk.i.values]; n = trade_net(MY, tk)
    edge = (pct < .53) | (pmv < .0025); out["census"] = dict(n=int(len(tk)), edge=int(edge.sum()), net_edge=float(n[edge].mean()) if edge.any() else None, net_rest=float(n[~edge].mean()))
    log("knife-edge census:", out["census"])
    with mp.Pool(4) as pool: NZ = pool.map(noise_one, range(100))
    band = {e: dict(p5=float(np.percentile([z[e][0] for z in NZ], 5)), p50=float(np.median([z[e][0] for z in NZ])), p95=float(np.percentile([z[e][0] for z in NZ], 95)),
                    dd_p5=float(np.percentile([z[e][1] for z in NZ], 5)), dd_p95=float(np.percentile([z[e][1] for z in NZ], 95)), live=base[e]["cagr"]) for e, *_ in ERAS}
    log("noise band:", {e: {k: round(100 * v, 2) for k, v in b.items()} for e, b in band.items()}); out["noise"] = band
    dec = {}
    def better(r): return all(r[e]["cagr"] > base[e]["cagr"] and r[e]["dd"] <= base[e]["dd"] + 1e-9 for e, *_ in ERAS)
    def atleast(r): return all(r[e]["cagr"] >= base[e]["cagr"] - 1e-12 for e, *_ in ERAS)
    for k, vals in GRID.items():
        names = [f"{k}={v}" for v in vals]; live = f"{k}={A[k]}"
        for idx, nm in enumerate(names):
            if nm == live: continue
            sides = [names[x] for x in (idx - 1, idx + 1) if 0 <= x < len(names) and names[x] != live]
            e1 = (RL[nm]["2004-12"]["cagr"] >= RL[live]["2004-12"]["cagr"] and RL[nm]["2004-12"]["dd"] <= RL[live]["2004-12"]["dd"] + 1e-9) if k in ERA1_OK else None
            d = dict(better_both=better(R[nm]), plateau=all(atleast(R[s]) for s in sides), era1=e1); d["passes"] = bool(d["better_both"] and d["plateau"] and d["era1"] is not False); dec[nm] = d
    log("passing settings:", [k for k, v in dec.items() if v["passes"]] or "none"); out["decision"] = dec
    json.dump(out, open(os.path.join(H89, "r89_results.json"), "w"), indent=1, default=float); log("done")
