"""Round 86 (PREREG.md): remove one part of the live rule at a time and measure what it adds."""
import os, sys, json, numpy as np, pandas as pd, multiprocessing as mp
H86 = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(H86); sys.path.insert(0, os.path.join(SP, "r78"))
from eng import *                                   # round 78 engine (frozen snapshot + library), PB, log, ERAS, I13
W = .05; ERA1 = ("2004-12", "2004-01-01", "2012-12-31")
VERS = {"live": {}, "no market model": dict(pm=False), "no ML rank": dict(ml=False), "no loss filter": dict(loss=False),
        "daily only": dict(weekly=False), "weekly only": dict(daily=False), "no momentum gate": dict(msg=False)}
SIMPLE_PARTS = ("daily only", "weekly only", "no momentum gate")

def sig(pm=True, ml=True, loss=True, daily=True, weekly=True, msg=True, PCT=None, PM=None):
    PCT = PB.PCTv if PCT is None else PCT; PM = PB.PMv if PM is None else PM
    S = np.zeros_like(PB.ZFIRST)
    if daily: S = S | PB.ZFIRST
    if weekly: S = S | PB.WFIRST
    S = S & PB.EL
    if pm: S = S & (PM > 0)[:, None]
    if msg: S = S & (PB.MS <= PB.MS_GATE)[:, None]
    if ml: S = S & (np.nan_to_num(PCT, nan=-1) >= .5)
    if loss: S = S & ~PB.LOSS
    return S
def sig_lib(M, daily=True, weekly=True, msg=True, **_):
    S = np.zeros_like(M["ZF"])
    if daily: S = S | M["ZF"]
    if weekly: S = S | M["WF"]
    S = S & M["EL"]
    if msg: S = S & (M["MS"] <= PB.MS_GATE)[:, None]
    return S
def run(M, S, i0, eras):
    PL = plan(M, shadow(M, S, i0=i0)); eq = account(M, PL, w=W); tk = PL[PL.taken]; n = trade_net(M, tk); y = M["D"][tk.i.values].year; out = {}
    for e, a, b in eras:
        o = PB.perf(eq, a, b); m = (y >= int(a[:4])) & (y <= int(b[:4])); x = n[m]
        out[e] = dict(cagr=o["cagr"], dd=o["dd"], ratio=o["ratio"], worst_year=o["worst_year"], trades=int(m.sum()),
                      win=float((x > 0).mean()) if m.any() else np.nan, avg=float(x.mean()) if m.any() else np.nan)
    return out
def ok(r, base, e): return r[e]["cagr"] >= base[e]["cagr"] - .0025 and r[e]["dd"] <= base[e]["dd"] + .005
MY = yahoo()
def noise_one(seed):
    rng = np.random.default_rng(seed); P2 = PB.PCTv + rng.normal(0, .03, PB.PCTv.shape); M2 = PB.PMv + rng.normal(0, .0015, PB.PMv.shape)
    R = {nm: run(MY, sig(PCT=P2, PM=M2, **kw), I13, ERAS) for nm, kw in VERS.items()}
    return {nm: {e: bool(ok(R[nm], R["live"], e)) for e, *_ in ERAS} for nm in VERS if nm != "live"}
if __name__ == "__main__":
    out = {}
    R = {nm: run(MY, sig(**kw), I13, ERAS) for nm, kw in VERS.items()}
    log("full rule (snapshot), 5 x 5%: growth/drawdown, trades, winners, average trade; change in growth and drawdown vs live")
    for nm, r in R.items():
        log(f"   {nm:17s} " + " | ".join(f"{e} {100*r[e]['cagr']:+.2f}%/{100*r[e]['dd']:.1f}% n{r[e]['trades']} w{100*r[e]['win']:.0f}% avg{100*r[e]['avg']:+.1f}% "
                                         f"(d {100*(r[e]['cagr']-R['live'][e]['cagr']):+.2f} / {100*(r[e]['dd']-R['live'][e]['dd']):+.1f})" for e, *_ in ERAS))
    out["full"] = R
    L = library(); i04 = int(np.searchsorted(L["D"].values, np.datetime64("2004-01-01")))
    RL = {nm: run(L, sig_lib(L, **VERS[nm]), i04, (ERA1,)) for nm in ("live",) + SIMPLE_PARTS}
    log("era 1, library 2004-12, simplified rule:")
    for nm, r in RL.items():
        e = "2004-12"; log(f"   {nm:17s} {e} {100*r[e]['cagr']:+.2f}%/{100*r[e]['dd']:.1f}% n{r[e]['trades']} w{100*r[e]['win']:.0f}% avg{100*r[e]['avg']:+.1f}% "
                           f"(d {100*(r[e]['cagr']-RL['live'][e]['cagr']):+.2f} / {100*(r[e]['dd']-RL['live'][e]['dd']):+.1f})")
    out["era1"] = RL
    with mp.Pool(4) as pool: NZ = pool.map(noise_one, range(100))
    NZs = {nm: {e: float(np.mean([z[nm][e] for z in NZ])) for e, *_ in ERAS} for nm in VERS if nm != "live"}
    log("noise: share of 100 replays meeting the margins (growth -0.25 pt, drawdown +0.5 pt) against that replay's live:", NZs); out["noise_share"] = NZs
    dec = {}
    for nm in VERS:
        if nm == "live": continue
        k1 = all(ok(R[nm], R["live"], e) for e, *_ in ERAS); k2 = all(NZs[nm][e] >= .70 for e, *_ in ERAS)
        k3 = ok(RL[nm], RL["live"], "2004-12") if nm in SIMPLE_PARTS else None
        dec[nm] = dict(margins_both=k1, noise=k2, era1=k3, removable=bool(k1 and k2 and (k3 is not False)) and nm != "no loss filter")
    log("decision:", dec); out["decision"] = dec
    json.dump(out, open(os.path.join(H86, "r86_results.json"), "w"), indent=1, default=float); log("done")
