"""Round 87 (PREREG.md): liquidity-bar and hold-length surfaces, full rule (2013-19, 2020-26) and simplified rule (2004-12, 2013-26)."""
import os, sys, json, gzip, base64, numpy as np, pandas as pd
H87 = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(H87); sys.path.insert(0, os.path.join(SP, "r78"))
from eng import *                                   # round 78 engine (frozen snapshot + library), PB, log, ERAS, I13
W = .05; ERA1 = ("2004-12", "2004-01-01", "2012-12-31"); BARS_FULL = (3e6, 5e6, 7.5e6, 10e6); BARS_SIMPLE = (1e6, 2e6, 3e6, 5e6, 7.5e6, 10e6); HOLDS = (30, 35, 40, 45, 50)

def account_s(M, PL, w=.05):
    """round 78's account with a per-trade cost per side (column side)."""
    T = PL[PL.taken] if "taken" in PL else PL; Of, Cf, rate, TT = M["Of"], M["Cf"], M["cash"], M["T"]
    ent = {}; exo = {}
    for r in T.itertuples(): ent.setdefault(r.d1, []).append(r.Index); exo.setdefault(r.xo, []).append(r.Index)
    eq = np.ones(TT); cashv = 1.0; sh = {}; rows = T.to_dict("index"); t0 = int(T.d1.min()) if len(T) else 0
    for t in range(max(t0 - 1, 1), TT):
        prev = eq[t - 1]; cashv *= 1 + rate[t]
        for k in exo.get(t, []):
            if k in sh: cashv += sh[k] * Of[t, rows[k]["j"]] * (1 - rows[k]["side"]); del sh[k]
        for k in ent.get(t, []):
            px = Of[t, rows[k]["j"]]
            if np.isfinite(px) and px > 0: alloc = w * prev; sh[k] = alloc / (px * (1 + rows[k]["side"])); cashv -= alloc
        eq[t] = cashv + sum(s * Cf[t, rows[k]["j"]] for k, s in sh.items())
    return pd.Series(eq, index=M["D"])

def run(M, S, i0, eras, hold=40, MED=None):
    PL = plan(M, shadow(M, S, hold=hold, i0=i0)); tk = PL[PL.taken].copy()
    low = (MED[tk.i.values, tk.j.values] < 3e6) if MED is not None else np.zeros(len(tk), bool)
    PL["side"] = .002; PL.loc[tk.index[low], "side"] = .004; eq = account_s(M, PL, w=W)
    n = trade_net(M, tk) - np.where(low, .004, 0); y = M["D"][tk.i.values].year; out = {}
    for e, a, b in eras:
        o = PB.perf(eq, a, b); m = (y >= int(a[:4])) & (y <= int(b[:4])); x = n[m]
        out[e] = dict(cagr=o["cagr"], dd=o["dd"], ratio=o["ratio"], trades=int(m.sum()), low_liq=int((m & low).sum()),
                      win=float((x > 0).mean()) if m.any() else np.nan, avg=float(x.mean()) if m.any() else np.nan)
    return out

def lib_med(M):
    """library: 60-day median traded value and the listing condition, aligned to round 78's library arrays."""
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
    C, V = g("c"), g("v"); bad = (V <= 0) | V.isna() | C.isna() | (C <= 0); C[bad] = np.nan; V = V.where(~bad)
    C, V = C.reindex(index=M["D"], columns=M["cols"]), V.reindex(index=M["D"], columns=M["cols"])
    med = (V * C).rolling(60, min_periods=20).median(); listed = C.notna() & (C.notna().cumsum() >= 120)
    return med.values, listed.values

def show(R, eras, title):
    log(title)
    for nm, r in R.items():
        log(f"   {nm:18s} " + " | ".join(f"{e} {100*r[e]['cagr']:+.2f}%/{100*r[e]['dd']:.1f}% n{r[e]['trades']} (thin {r[e]['low_liq']}) w{100*r[e]['win']:.0f}% avg{100*r[e]['avg']:+.1f}%" for e, *_ in eras))

if __name__ == "__main__":
    out = {}; MY = yahoo(); MEDY = PB.P["VAL"].rolling(60, min_periods=20).median().reindex(index=MY["D"], columns=MY["cols"]).values
    LISTY = (PB.C.notna() & (PB.C.notna().cumsum() >= 120)).reindex(index=MY["D"], columns=MY["cols"]).values
    SIGF = PB.signals()
    RF = {}
    for b in BARS_FULL: RF[f"liquidity {b/1e6:g}m"] = run(MY, SIGF & (np.nan_to_num(MEDY) >= b), I13, ERAS, MED=MEDY)
    for h in HOLDS: RF[f"hold {h}"] = run(MY, SIGF, I13, ERAS, hold=h, MED=MEDY)
    show(RF, ERAS, "full live rule (snapshot):"); out["full"] = RF
    # simplified rule, 2013-26 (link) and 2004-12
    RS = {}
    for b in BARS_SIMPLE:
        EL_b = LISTY & (np.nan_to_num(MEDY) >= b); S = (MY["ZF"] | MY["WF"]) & (MY["MS"] <= PB.MS_GATE)[:, None] & EL_b
        RS[f"liquidity {b/1e6:g}m"] = run(MY, S, I13, ERAS, MED=MEDY)
    for h in HOLDS: RS[f"hold {h}"] = run(MY, sig_simple(MY), I13, ERAS, hold=h, MED=MEDY)
    show(RS, ERAS, "simplified rule on 2013-26:"); out["simple_yahoo"] = RS
    L = library(); MEDL, LISTL = lib_med(L); i04 = int(np.searchsorted(L["D"].values, np.datetime64("2004-01-01"))); RL = {}
    for b in BARS_SIMPLE:
        EL_b = LISTL & (np.nan_to_num(MEDL) >= b); S = (L["ZF"] | L["WF"]) & (L["MS"] <= PB.MS_GATE)[:, None] & EL_b
        RL[f"liquidity {b/1e6:g}m"] = run(L, S, i04, (ERA1,), MED=MEDL)
    for h in HOLDS: RL[f"hold {h}"] = run(L, sig_simple(L), i04, (ERA1,), hold=h, MED=MEDL)
    show(RL, (ERA1,), "era 1, library 2004-12, simplified rule:"); out["era1"] = RL
    # decision (round 77's rule) for each neighbour of the live values
    base = RF["hold 40"]; dec = {}
    def better(r): return all(r[e]["cagr"] > base[e]["cagr"] and r[e]["dd"] <= base[e]["dd"] + 1e-9 for e, *_ in ERAS)
    def atleast(r): return all(r[e]["cagr"] >= base[e]["cagr"] - 1e-12 for e, *_ in ERAS)
    def era1_ok(nm): return RL[nm]["2004-12"]["cagr"] >= RL["hold 40"]["2004-12"]["cagr"] and RL[nm]["2004-12"]["dd"] <= RL["hold 40"]["2004-12"]["dd"] + 1e-9
    grids = {"liquidity": [f"liquidity {b/1e6:g}m" for b in BARS_FULL], "hold": [f"hold {h}" for h in HOLDS]}
    live_nm = {"liquidity": "liquidity 3m", "hold": "hold 40"}
    for g, names in grids.items():
        for k, nm in enumerate(names):
            if nm == live_nm[g]: continue
            sides = [names[x] for x in (k - 1, k + 1) if 0 <= x < len(names) and names[x] != live_nm[g]]
            dec[nm] = dict(better_both=better(RF[nm]), plateau=all(atleast(RF[s]) for s in sides), era1=era1_ok(nm) if nm in RL else None)
            dec[nm]["passes"] = bool(dec[nm]["better_both"] and dec[nm]["plateau"] and dec[nm]["era1"])
    log("decision:", dec); out["decision"] = dec
    json.dump(out, open(os.path.join(H87, "r87_results.json"), "w"), indent=1, default=float); log("done")
