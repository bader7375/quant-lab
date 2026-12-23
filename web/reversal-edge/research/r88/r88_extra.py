"""Round 88 addendum (description only, written after the planned result): (1) live and G3 averaged over holds 35/40/45 in each period,
because round 87 found live's 2004-12 growth sits on a steep peak at 40 sessions; (2) weekly touches only, sized like the candidates."""
from r88 import *
def run_y(cfg, w, hold, ZF, WF):
    PL = plan_g(MY, shadow(MY, sig_full(ZF, WF), hold=hold, i0=I13), cfg["slots"], cfg["per_day"]); return measure(MY, PL, w, ERAS)
def run_l(L, cfg, w, hold, ZF, WF, i04):
    PL = plan_g(L, shadow(L, sig_lib(L, ZF, WF), hold=hold, i0=i04), cfg["slots"], cfg["per_day"]); return measure(L, PL, w, (ERA1,))
if __name__ == "__main__":
    L = library(); CL = lib_close(L); ZL = stretch(CL); ZWL = lib_weekly_z(CL); i04 = int(np.searchsorted(L["D"].values, np.datetime64("2004-01-01")))
    dl, wl = LINES[.03]; ZF3l, WF3l = PB._first(ZL, dl).values, wf_from(ZWL, wl, L["D"], L["cols"]); ZF3, WF3 = TOUCH[.03]
    G3w = calibrate(MY, plan_g(MY, shadow(MY, sig_full(ZF3, WF3), i0=I13), 10, 2)); out = {}
    for nm, cfg, w, (zy, wy), (zl, wl_) in (("live", CFG["live"], .05, (PB.ZFIRST, PB.WFIRST), (L["ZF"], L["WF"])), ("G3", CFG["G3"], G3w, (ZF3, WF3), (ZF3l, WF3l))):
        rows = []
        for h in (35, 40, 45):
            ry = run_y(cfg, w, h, zy, wy); rl = run_l(L, cfg, w, h, zl, wl_, i04); rows.append({**{e: (ry[e]["cagr"], ry[e]["dd"], ry[e]["trades"]) for e, *_ in ERAS}, "2004-12": (rl["2004-12"]["cagr"], rl["2004-12"]["dd"], rl["2004-12"]["trades"])})
            log(f"{nm} hold {h}: " + " | ".join(f"{e} {100*rows[-1][e][0]:+.2f}%/{100*rows[-1][e][1]:.1f}% n{rows[-1][e][2]}" for e in ("2013-19", "2020-26", "2004-12")))
        avg = {e: tuple(float(np.mean([r[e][k] for r in rows])) for k in range(3)) for e in ("2013-19", "2020-26", "2004-12")}; out[nm] = avg
        log(f"{nm} average of holds 35/40/45: " + " | ".join(f"{e} {100*avg[e][0]:+.2f}%/{100*avg[e][1]:.1f}% n{avg[e][2]:.0f}" for e in avg))
    # weekly touches only, 5 slots, sized to a 6.0% 2013-19 drawdown
    NOZ = np.zeros_like(PB.ZFIRST); PLw = plan_g(MY, shadow(MY, sig_full(NOZ, PB.WFIRST), i0=I13), 5, None); ww = calibrate(MY, PLw); rw = measure(MY, PLw, ww, ERAS)
    PLwl = plan_g(L, shadow(L, sig_lib(L, np.zeros_like(L["ZF"]), L["WF"]), i0=i04), 5, None); rwl = measure(L, PLwl, ww, (ERA1,))
    log(f"weekly only, size {100*ww:.2f}%: " + " | ".join(f"{e} {100*rw[e]['cagr']:+.2f}%/{100*rw[e]['dd']:.1f}% n{rw[e]['trades']}" for e, *_ in ERAS) + f" | 2004-12 {100*rwl['2004-12']['cagr']:+.2f}%/{100*rwl['2004-12']['dd']:.1f}% n{rwl['2004-12']['trades']}")
    out["weekly_only"] = dict(w=ww, modern={e: (rw[e]["cagr"], rw[e]["dd"], rw[e]["trades"]) for e, *_ in ERAS}, era1=(rwl["2004-12"]["cagr"], rwl["2004-12"]["dd"], rwl["2004-12"]["trades"]))
    json.dump(out, open(os.path.join(H88, "r88_extra.json"), "w"), indent=1, default=float); log("done")
