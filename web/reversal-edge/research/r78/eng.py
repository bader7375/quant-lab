"""Round 78 engine: the plan book's logic for any market (arrays), plus the library loader (era 1, Saudi 2001-2020 from the terminal)."""
import os, sys, gzip, base64, numpy as np, pandas as pd
H78 = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(H78); sys.path.insert(0, os.path.join(SP, "r77"))
from lab import *                     # PB on the frozen snapshot
import opt7
from panel import ext
ZLINE, WLINE, MS_GATE = PB.ZLINE, PB.WLINE, PB.MS_GATE

def stretch(C):
    r = np.log(C.where(C > 0)).diff().clip(-.25, .25); sd = r.rolling(60, min_periods=40).std()
    z = [r.rolling(k, min_periods=int(.8 * k)).sum() / (sd.shift(k) * np.sqrt(k)) for k in (10, 20, 60)]; return (z[0] + z[1] + z[2]) / 3
def weekly_first(C, wline=WLINE):
    D = C.index; wk = D.to_period("W-THU"); wend = pd.Series(D, index=D).groupby(wk).max(); Cw = C.groupby(wk).last(); Cw.index = wend.reindex(Cw.index).values
    r = np.log(Cw.where(Cw > 0)).diff().clip(-.6, .6); sd = r.rolling(60, min_periods=40).std()
    z = [r.rolling(k, min_periods=int(.8 * k)).sum() / (sd.shift(k) * np.sqrt(k)) for k in (10, 20, 60)]; ZW = (z[0] + z[1] + z[2]) / 3
    wf = (ZW <= wline) & ~(ZW <= wline).shift(1, fill_value=False); ix = np.searchsorted(D.values, wf.index.values)
    WF = np.zeros(C.shape, bool); WF[ix] = wf.reindex(columns=C.columns).fillna(False).values; return WF
def market_mom(C, EL):
    r = np.log(C.where(C > 0)).diff().clip(-.25, .25); mr = r.where(EL).mean(1); msd = mr.rolling(60, min_periods=40).std()
    return (mr.rolling(60, min_periods=48).sum() / (msd.shift(60) * np.sqrt(60))).values

def library():
    t = gzip.decompress(base64.b64decode(open(os.path.join(H78, "libdata", "tadawul_gz_base64.txt")).read().strip())).decode()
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
    O, Hh, L, C, V = g("o"), g("h"), g("l"), g("c"), g("v")
    bad = (V <= 0) | V.isna() | C.isna() | (C <= 0)
    for X in (O, Hh, L, C): X[bad] = np.nan
    O = O.where(O > 0); cnt = (~bad).sum(1); med = cnt.rolling(21, center=True, min_periods=1).median(); keep = ~((cnt < .3 * med) & (med >= 5))
    O, Hh, L, C, V = (X.loc[keep] for X in (O, Hh, L, C, V)); V = V.where(C.notna())
    EL = C.notna() & (C.notna().cumsum() >= 120) & ((V * C).rolling(60, min_periods=20).median() >= 3e6)
    Z = stretch(C); MS = market_mom(C, EL); GATE = opt7.market_turn(C, V * C, C.notna() & (C.notna().cumsum() >= 120)).gate.reindex(C.index).fillna(False).values
    vol = np.log(C.where(C > 0)).diff().clip(-.25, .25).rolling(60, min_periods=40).std().values
    ZF = ((Z <= ZLINE) & ~(Z <= ZLINE).shift(1, fill_value=False)).values; WF = weekly_first(C)
    cash = (ext("^IRX")["close"].reindex(C.index, method="ffill").fillna(0) / 100 / 250).values
    return dict(D=C.index, cols=list(C.columns), Of=O.ffill().values.astype(float), Cf=C.ffill().values.astype(float), MS=MS, EL=EL.values, GATE=GATE,
                VOL=vol, ZF=ZF, WF=WF, cash=cash, T=len(C.index))
def yahoo():
    return dict(D=PB.dates, cols=list(PB.cols), Of=PB.Of, Cf=PB.Cf, MS=PB.MS, EL=PB.EL, GATE=PB.GATE, VOL=PB.VOL, ZF=PB.ZFIRST, WF=PB.WFIRST,
                cash=PB.P["cash"].reindex(PB.dates).fillna(0).values, T=PB.T_)
def sig_simple(M, ms=MS_GATE): return (M["ZF"] | M["WF"]) & (M["MS"] <= ms)[:, None] & M["EL"]

def shadow(M, SIG, hold=40, exit_fn=None, i0=0):
    Of, T = M["Of"], M["T"]; out = []
    for j in range(SIG.shape[1]):
        ex_ = -1
        for i in np.where(SIG[:, j])[0]:
            if i < i0 or i < ex_: continue
            d1 = i + 1
            if d1 < T and not (np.isfinite(Of[d1, j]) and Of[d1, j] > 0): continue
            ex_ = exit_fn(i, j, d1) if exit_fn is not None else d1 + hold; out.append((i, j, d1, ex_))
    SH = pd.DataFrame(out, columns=["i", "j", "d1", "ex"]).astype(int); return SH[SH.ex < T]
def plan(M, SH, slots=5, pre_cap=None, pace=None):
    T = SH.copy(); T["rk"] = np.nan_to_num(M["VOL"][T.i.values, T.j.values], nan=-9e9); T["pre"] = ~M["GATE"][T.i.values]; T["xo"] = T.ex; T["fill"] = np.nan
    T = T.sort_values(["d1", "rk"], ascending=[True, False]); held = []; take = []; last = None
    for idx, d1, xo, pre in zip(T.index, T.d1.values, T.xo.values, T.pre.values):
        held = [f for f in held if f[0] > d1]
        if len(held) >= slots: continue
        if pre_cap is not None and pre and sum(1 for f in held if f[1]) >= pre_cap: continue
        if pace is not None and last is not None and d1 - last < pace: continue
        held.append((xo, bool(pre))); take.append(idx); last = d1
    T["taken"] = T.index.isin(take); return T
def account(M, PL, w=.05, side=.002):
    T = PL[PL.taken] if "taken" in PL else PL; Of, Cf, rate, TT = M["Of"], M["Cf"], M["cash"], M["T"]
    ent = {}; exo = {}
    for r in T.itertuples(): ent.setdefault(r.d1, []).append(r.Index); exo.setdefault(r.xo, []).append(r.Index)
    eq = np.ones(TT); cashv = 1.0; sh = {}; rows = T.to_dict("index"); t0 = int(T.d1.min()) if len(T) else 0
    for t in range(max(t0 - 1, 1), TT):
        prev = eq[t - 1]; cashv *= 1 + rate[t]
        for k in exo.get(t, []):
            if k in sh: cashv += sh[k] * Of[t, rows[k]["j"]] * (1 - side); del sh[k]
        for k in ent.get(t, []):
            px = Of[t, rows[k]["j"]]
            if np.isfinite(px) and px > 0: alloc = rows[k].get("w", w) * prev; sh[k] = alloc / (px * (1 + side)); cashv -= alloc
        eq[t] = cashv + sum(s * Cf[t, rows[k]["j"]] for k, s in sh.items())
    return pd.Series(eq, index=M["D"])
def trade_net(M, PL, cost=.004):
    Of = M["Of"]; return np.array([Of[r.xo, r.j] / Of[r.d1, r.j] - 1 - cost for r in PL.itertuples()])
def mkt_exit(MS, T, bar=0.0, minh=10, maxh=60):
    def f(i, j, d1):
        for k in range(d1 + minh - 1, min(d1 + maxh - 1, T - 1) + 1):
            if np.isfinite(MS[k]) and MS[k] >= bar: return k + 1
        return d1 + maxh
    return f
def tranches(PL, k, w=.05):
    tk = PL[PL.taken]; a = tk.copy(); a["w"] = w / 2; b = tk.copy(); b["d1"] = b.d1 + k; b["w"] = w / 2; b = b[b.d1 < b.xo]
    X = pd.concat([a, b], ignore_index=True); X["taken"] = True; return X
