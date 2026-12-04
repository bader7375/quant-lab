"""Round 78 (PREREG.md): five new rules for the Saudi Z score plan. Full live rule on the snapshot (2013-19, 2020-26), era 1 on the
library with the simplified rule (2004-12), plateau neighbours, paired noise replays."""
import os, sys, json, numpy as np, pandas as pd, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eng import *
W = .05; ERA1 = ("2004-12", "2004-01-01", "2012-12-31")
def variants(M, SIG, i0):
    """name -> (curve, taken trades) for the baseline, the 5 candidates, their neighbours and the pacing reference."""
    T = M["T"]; out = {}
    def go(nm, PL, curve_PL=None): out[nm] = (account(M, curve_PL if curve_PL is not None else PL, w=W), PL[PL.taken])
    SH = shadow(M, SIG, i0=i0); PL0 = plan(M, SH); go("live", PL0)
    for nm, bar in (("C1", 0.0), ("C1 n-0.5", -.5), ("C1 n+0.5", .5)): go(nm, plan(M, shadow(M, SIG, exit_fn=mkt_exit(M["MS"], T, bar=bar), i0=i0)))
    for nm, cap in (("C2", 3), ("C2 n2", 2), ("C2 n4", 4)): go(nm, plan(M, SH, pre_cap=cap))
    for nm, line_ in (("C3", -2.53), ("C3 n-2.0", -2.0), ("C3 n-3.0", -3.0)):
        PL = PL0.copy(); PL["w"] = np.where(M["MS"][PL.i.values] <= line_, .075, .05); go(nm, PL)
    for nm, h in (("C4", 60), ("C4 n50", 50), ("C4 n70", 70)): go(nm, plan(M, shadow(M, SIG, hold=h, i0=i0)))
    for nm, k in (("C5", 5), ("C5 n3", 3), ("C5 n10", 10)): go(nm, PL0, curve_PL=tranches(PL0, k, W))
    go("ref pacing 3", plan(M, SH, pace=3)); return out
def summarize(M, V, eras):
    R = {}
    for nm, (eq, tk) in V.items():
        n = trade_net(M, tk); y = M["D"][tk.i.values].year; R[nm] = {}
        for e, a, b in eras:
            o = PB.perf(eq, a, b); m = (y >= int(a[:4])) & (y <= int(b[:4])); x = n[m]
            R[nm][e] = dict(cagr=o["cagr"], dd=o["dd"], ratio=o["ratio"], worst_year=o["worst_year"], trades=int(m.sum()),
                            win=float((x > 0).mean()) if m.any() else np.nan, avg=float(x.mean()) if m.any() else np.nan)
    return R
def show(R, eras, title):
    log(title)
    for nm, r in R.items(): log(f"   {nm:14s} " + " | ".join(f"{e} {100*r[e]['cagr']:+.2f}%/{100*r[e]['dd']:.1f}% n{r[e]['trades']} w{100*r[e]['win']:.0f}% avg{100*r[e]['avg']:+.1f}%" for e, *_ in eras))
MY = yahoo()
def noise_one(seed):
    rng = np.random.default_rng(seed); P2 = PB.PCTv + rng.normal(0, .03, PB.PCTv.shape); M2 = PB.PMv + rng.normal(0, .0015, PB.PMv.shape)
    SIG = (PB.ZFIRST | PB.WFIRST) & (M2 > 0)[:, None] & (PB.MS <= PB.MS_GATE)[:, None] & (np.nan_to_num(P2, nan=-1) >= .5) & PB.EL & ~PB.LOSS
    V = variants(MY, SIG, I13); keep = ("live", "C1", "C2", "C3", "C4", "C5")
    return {nm: {e: PB.perf(V[nm][0], a, b)["cagr"] for e, a, b in ERAS} for nm in keep}
if __name__ == "__main__":
    out = {}
    V = variants(MY, PB.signals(), I13); R = summarize(MY, V, ERAS); show(R, ERAS, "full live rule (snapshot):"); out["full"] = R
    VS = variants(MY, sig_simple(MY), I13); RS = summarize(MY, VS, ERAS); show(RS, ERAS, "simplified rule on 2013-26 (no ML rank, market model or loss filter):"); out["simple_yahoo"] = RS
    L = library(); i04 = int(np.searchsorted(L["D"].values, np.datetime64("2004-01-01")))
    VL = variants(L, sig_simple(L), i04); RL = summarize(L, VL, (ERA1,)); show(RL, (ERA1,), "era 1, library 2004-12, simplified rule:"); out["era1"] = RL
    with mp.Pool(4) as pool: NZ = pool.map(noise_one, range(100))
    NZs = {}
    for c in ("C1", "C2", "C3", "C4", "C5"):
        NZs[c] = {e: float(np.mean([z[c][e] > z["live"][e] for z in NZ])) for e, *_ in ERAS}
    log("noise: share of 100 paired replays where the candidate's growth beats live:", NZs); out["noise_win_share"] = NZs
    # decision
    dec = {}
    for c, nbs in (("C1", ("C1 n-0.5", "C1 n+0.5")), ("C2", ("C2 n2", "C2 n4")), ("C3", ("C3 n-2.0", "C3 n-3.0")), ("C4", ("C4 n50", "C4 n70")), ("C5", ("C5 n3", "C5 n10"))):
        k1 = all(R[c][e]["cagr"] > R["live"][e]["cagr"] and R[c][e]["dd"] <= R["live"][e]["dd"] + 1e-9 for e, *_ in ERAS)
        k2 = all(R[n][e]["cagr"] >= R["live"][e]["cagr"] for n in nbs for e, *_ in ERAS)
        k3 = all(NZs[c][e] >= .70 for e, *_ in ERAS)
        k4 = RL[c]["2004-12"]["cagr"] >= RL["live"]["2004-12"]["cagr"] and RL[c]["2004-12"]["dd"] <= RL["live"]["2004-12"]["dd"] + 1e-9
        dec[c] = dict(both_eras=k1, plateau=k2, noise=k3, era1=k4, passes=bool(k1 and k2 and k3 and k4))
    log("decision:", dec); out["decision"] = dec
    json.dump(out, open("r78_results.json", "w"), indent=1, default=float); log("done")
