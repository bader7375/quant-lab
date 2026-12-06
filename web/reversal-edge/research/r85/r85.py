"""Round 85 (PREREG.md): a calm-near-the-high sleeve for the idle money (round 76's offer 13), next to the live Z plan."""
import os, sys, json, gzip, base64, numpy as np, pandas as pd, multiprocessing as mp
H85 = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(H85); sys.path.insert(0, os.path.join(SP, "r84"))
import r84
from r84 import *                                   # round 84 helpers (books, scaled_for, account_x), round 78 engine, PB, log, ERAS, I13
W = .05; ERA1 = ("2004-12", "2004-01-01", "2012-12-31"); CRISES = (2006, 2008, 2015, 2020, 2022)
BASE = dict(n=10, calm=.60, every=20, out=-1.18, budget=.25)
NBRS = {"5 stocks": dict(n=5), "20 stocks": dict(n=20), "calmest 40%": dict(calm=.40), "calmest 80%": dict(calm=.80),
        "every 10": dict(every=10), "every 40": dict(every=40), "out at -0.5": dict(out=-.5), "out at -2.0": dict(out=-2.0)}

def atrp_dhi(Hh, L, C):
    pc = C.shift(1); tr = pd.concat([Hh - L, (Hh - pc).abs(), (L - pc).abs()]).groupby(level=0).max().reindex(C.index)
    atrp = tr.ewm(alpha=1 / 14, adjust=False).mean() / C; dhi = C / C.rolling(250, min_periods=120).max() - 1
    return atrp, dhi

def feats_yahoo(M):
    P = PB.P; Hh, L, C = (P[k].reindex(index=M["D"], columns=M["cols"]) for k in ("H", "L", "C"))
    a, d = atrp_dhi(Hh, L, C); return a.values, d.values

def feats_library(M):
    """the same cleaning as round 78's library(), keeping highs and lows."""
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
    Hh, L, C, V = g("h"), g("l"), g("c"), g("v"); bad = (V <= 0) | V.isna() | C.isna() | (C <= 0)
    for X in (Hh, L, C): X[bad] = np.nan
    Hh, L, C = (X.reindex(index=M["D"], columns=M["cols"]) for X in (Hh, L, C))
    a, d = atrp_dhi(Hh, L, C); return a.values, d.values

def sleeve(M, A, Dh, i0, i1, n=10, calm=.60, every=20, out=-1.18, budget=.25):
    """sleeve trades (i decision close, j, d1 buy open, xo sell open, w share of the account at the previous close)."""
    MS, EL, Of, T = M["MS"], M["EL"], M["Of"], M["T"]; held = {}; trades = []
    def close_all(t):
        for j, (i, d1) in list(held.items()): trades.append((i, j, d1, t + 1)); del held[j]
    for t in range(i0, min(i1, T - 1)):
        normal = np.isfinite(MS[t]) and MS[t] > out
        if not normal:
            if held: close_all(t)
            continue
        if (t - i0) % every: continue
        ok = EL[t] & np.isfinite(A[t]) & np.isfinite(Dh[t]) & np.isfinite(Of[t + 1]) & (Of[t + 1] > 0)
        idx = np.where(ok)[0]
        if len(idx) < n: continue
        a = A[t, idx]; keep = idx[a <= np.quantile(a, calm)]; pick = set(keep[np.argsort(-Dh[t, keep], kind="stable")[:n]].tolist())
        for j in [j for j in held if j not in pick]: trades.append((held[j][0], j, held[j][1], t + 1)); del held[j]
        for j in pick:
            if j not in held: held[j] = (t, t + 1)
    for j, (i, d1) in held.items(): trades.append((i, j, d1, T))     # still held at the end of the data
    X = pd.DataFrame(trades, columns=["i", "j", "d1", "xo"]); X["w"] = budget / n; X["taken"] = True; X["fill"] = np.nan; return X

def combo(M, PLz, SL):
    Z = PLz[PLz.taken][["i", "j", "d1", "xo"]].copy(); Z["w"] = W; Z["taken"] = True; Z["fill"] = np.nan
    X = pd.concat([Z, SL], ignore_index=True); X["xo"] = X.xo.clip(upper=M["T"] + 1); return X

def account_c(M, X):
    """round 78's account with per-row weights; a position still held at the end is marked at the last close."""
    return account_x(M, X, w=W)

def stats(M, eq, inv, eras):
    out = {}
    for e, a, b in eras:
        o = PB.perf(eq, a, b); iv = inv.loc[a:b]; out[e] = dict(cagr=o["cagr"], dd=o["dd"], ratio=o["ratio"], worst_year=o["worst_year"], inv_avg=float(iv.mean()), inv_max=float(iv.max()))
    out["crisis_dd"] = {str(y): float(-(eq.loc[f"{y}-01-01":f"{y}-12-31"] / eq.loc[f"{y}-01-01":f"{y}-12-31"].cummax() - 1).min()) for y in CRISES if len(eq.loc[f"{y}-01-01":f"{y}-12-31"]) > 5}
    return out

def run_market(M, A, Dh, PLz, eras, i0, i1, F):
    """combined accounts for the base sleeve and its neighbours, the sleeve alone, the plan alone."""
    R = {}; curves = {}
    eqz, invz = account_x(M, PLz, w=W); R["plan alone"] = stats(M, eqz, invz, eras); curves["plan alone"] = eqz
    for nm, kw in [("sleeve", {})] + list(NBRS.items()):
        cfg = dict(BASE); cfg.update(kw); SL = sleeve(M, A, Dh, i0, i1, **cfg)
        eq, inv = account_c(M, combo(M, PLz, SL)); R[nm] = stats(M, eq, inv, eras); R[nm]["sleeve_trades"] = int(len(SL)); curves[nm] = eq
        if nm == "sleeve":
            eqs, invs = account_x(M, SL, w=W); R["sleeve alone"] = stats(M, eqs, invs, eras); curves["sleeve alone"] = eqs
            R["sleeve"]["sleeve_net"] = float(np.mean([M["Of"][min(r.xo, M["T"] - 1), r.j] / M["Of"][r.d1, r.j] - 1 - .004 for r in SL.itertuples()]))
    for nm in R:
        if nm in ("plan alone", "sleeve alone"): continue
        for e, *_ in eras: R[nm][e]["bigger_live"] = F[e](R[nm][e]["dd"])
    return R, curves

def show(R, eras, title):
    log(title)
    for nm, r in R.items():
        log(f"   {nm:13s} " + " | ".join(f"{e} {100*r[e]['cagr']:+.2f}%/{100*r[e]['dd']:.1f}%" + (f" (bigger live {100*r[e]['bigger_live']:+.2f}%)" if 'bigger_live' in r[e] else "")
                                         + f" worst yr {100*r[e]['worst_year']:+.1f}% in stocks {100*r[e]['inv_avg']:.0f}%/max {100*r[e]['inv_max']:.0f}%" for e, *_ in eras)
            + (f" | sleeve trades {r['sleeve_trades']}" if "sleeve_trades" in r else ""))

MY = r84.MY; AY, DY = feats_yahoo(MY); IY1 = MY["T"]
def noise_one(seed):
    rng = np.random.default_rng(seed); P2 = PB.PCTv + rng.normal(0, .03, PB.PCTv.shape); M2 = PB.PMv + rng.normal(0, .0015, PB.PMv.shape)
    SIG = (PB.ZFIRST | PB.WFIRST) & (M2 > 0)[:, None] & (PB.MS <= PB.MS_GATE)[:, None] & (np.nan_to_num(P2, nan=-1) >= .5) & PB.EL & ~PB.LOSS
    B = books(MY, SIG, I13); F, _ = scaled_for(MY, B["live"], ERAS); out = {}
    for e, a, b in ERAS:
        i0 = int(np.searchsorted(MY["D"].values, np.datetime64(a))); i1 = int(np.searchsorted(MY["D"].values, np.datetime64(b), side="right"))
        SL = sleeve(MY, AY, DY, i0, i1, **BASE); eq, _ = account_c(MY, combo(MY, B["live"], SL)); o = PB.perf(eq, a, b); out[e] = bool(o["cagr"] > F[e](o["dd"]))
    return out

if __name__ == "__main__":
    out = {}
    # each test period runs its own sleeve from its first session (the 20-session dates are counted from there)
    B = books(MY, PB.signals(), I13); F, P = scaled_for(MY, B["live"], ERAS); R = {}; C = {}
    for e, a, b in ERAS:
        i0 = int(np.searchsorted(MY["D"].values, np.datetime64(a))); i1 = int(np.searchsorted(MY["D"].values, np.datetime64(b), side="right"))
        Re, Ce = run_market(MY, AY, DY, B["live"], ((e, a, b),), i0, i1, F)
        for nm, r in Re.items(): R.setdefault(nm, {}).update(r)
        for nm, c in Ce.items(): C[(nm, e)] = c
    show(R, ERAS, "full live rule (snapshot): the plan + the sleeve (25% at most):"); out["full"] = R
    # monthly correlation of the sleeve alone with the plan alone, by period
    cor = {}
    for e, a, b in ERAS:
        x = C[("plan alone", e)].loc[a:b].resample("ME").last().pct_change(); y = C[("sleeve alone", e)].loc[a:b].resample("ME").last().pct_change(); cor[e] = float(x.corr(y))
    log("monthly correlation, sleeve alone vs plan alone:", cor); out["corr"] = cor
    # era 1
    L = library(); AL, DL = feats_library(L); i04 = int(np.searchsorted(L["D"].values, np.datetime64("2004-01-01"))); i12 = int(np.searchsorted(L["D"].values, np.datetime64("2012-12-31"), side="right"))
    BL = books(L, sig_simple(L), i04); FL, _ = scaled_for(L, BL["live"], (ERA1,))
    RL, CL = run_market(L, AL, DL, BL["live"], (ERA1,), i04, i12, FL); show(RL, (ERA1,), "era 1, library 2004-12 (simplified plan + the same sleeve):"); out["era1"] = RL
    x = CL["plan alone"].loc["2004":"2012"].resample("ME").last().pct_change(); y = CL["sleeve alone"].loc["2004":"2012"].resample("ME").last().pct_change()
    log("monthly correlation 2004-12, sleeve alone vs plan alone:", round(float(x.corr(y)), 2)); out["corr_era1"] = float(x.corr(y))
    for nm in ("plan alone", "sleeve", "sleeve alone"): log(f"   crisis-year drawdown {nm}: modern {R[nm]['crisis_dd']} | era 1 {RL[nm]['crisis_dd']}")
    with mp.Pool(4) as pool: NZ = pool.map(noise_one, range(100))
    NZs = {e: float(np.mean([z[e] for z in NZ])) for e, *_ in ERAS}; log("noise: share of 100 replays where plan + sleeve beats that replay's bigger live:", NZs); out["noise_share"] = NZs
    k1 = all(R["sleeve"][e]["cagr"] > R["plan alone"][e]["cagr"] and R["sleeve"][e]["cagr"] > R["sleeve"][e]["bigger_live"] for e, *_ in ERAS)
    k2 = {nm: all(R[nm][e]["cagr"] > R[nm][e]["bigger_live"] for e, *_ in ERAS) for nm in NBRS}
    k3 = all(NZs[e] >= .70 for e, *_ in ERAS); k4 = RL["sleeve"]["2004-12"]["cagr"] > RL["sleeve"]["2004-12"]["bigger_live"]
    dec = dict(beats_live_and_bigger=k1, plateau=all(k2.values()), plateau_detail=k2, noise=k3, era1=k4, passes=bool(k1 and all(k2.values()) and k3 and k4))
    log("decision:", dec); out["decision"] = dec
    json.dump(out, open(os.path.join(H85, "r85_results.json"), "w"), indent=1, default=float); log("done")
