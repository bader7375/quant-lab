"""Round 107, step 1 (design years only, to 2019): where do funds reverse? Every signal, weather and holding time; each day counts once; 0.4% a round trip."""
import lib107 as M, numpy as np, pandas as pd, sys
P = M.panel(); C, O, H, L, V, el, g = (P[k] for k in ("C", "O", "H", "L", "V", "elig", "group")); eq = g.isin(M.EQ).values; el = el & (C.index >= "2004-01-01")[:, None]
r = np.log(C).diff().clip(-.25, .25); mr = r.where(el & eq).mean(1); sd = mr.rolling(60, min_periods=40).std(); MS = mr.rolling(60, min_periods=48).sum() / (sd.shift(60) * np.sqrt(60)); up = C > C.rolling(200, min_periods=150).mean()
Z = {k: M.stretch(C, k) for k in (1, 2, 3, 5, 10, 20, 60)}; S = (Z[10] + Z[20] + Z[60]) / 3; ibs = (C - L) / (H - L).where(H > L); R2 = M.rsi(C, 2); bb = (C - C.rolling(20).mean()) / C.rolling(20).std()
HZ = (1, 3, 5, 10, 20, 40); F = {h: M.fwd(O, h) for h in HZ}
sig = {"z1<-2": Z[1] <= -2, "z1<-3": Z[1] <= -3, "z3<-2": Z[3] <= -2, "z3<-3": Z[3] <= -3, "z5<-2": Z[5] <= -2, "z5<-3": Z[5] <= -3, "z10<-2": Z[10] <= -2, "z10<-3": Z[10] <= -3, "z20<-2": Z[20] <= -2, "z20<-3": Z[20] <= -3, "z60<-2": Z[60] <= -2,
       "S<-1.5": S <= -1.5, "S<-2.22": S <= -2.22, "S<-2.62": S <= -2.62, "ibs<.1": ibs < .1, "rsi2<5": R2 < 5, "rsi2<2": R2 < 2, "bb<-2": bb <= -2, "bb<-2.5": bb <= -2.5, "all days": C > 0}
cal = (MS > -.59).values[:, None]; sto = (MS <= -1.18).values[:, None]; st = {"any": np.ones_like(cal), "calm": cal, "storm": sto, "calm+up": cal & up.values, "calm+down": cal & ~up.values}
def cell(s):
    if len(s) < 30: return "      -      "
    m = s.groupby(s.index.to_period("M")); w = m.size(); mu = s.mean(); se = np.sqrt((w ** 2 * (m.mean() - mu) ** 2).sum()) / w.sum(); return f"{100*mu:+5.2f} ({mu/se:+4.1f})"
print("equity funds, 2004-19: average result per event day in % after 0.4% (t over months) at 1, 3, 5, 10, 20, 40 sessions | event days a year")
for sn, sm in st.items():
    print("==", sn, f"({100*np.mean(sm):.0f}% of cells)")
    for k, m in sig.items():
        mk = (m & el & eq & sm); d = [M.daily(mk, F[h]) for h in HZ]; print(f"{k:9s} " + " ".join(cell(x) for x in d) + f" | {len(d[0])/16:4.0f} days/y, {mk.values.sum()/16:6.0f} signals/y")
