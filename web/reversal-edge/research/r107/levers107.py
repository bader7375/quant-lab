"""Round 107, step 10 (design years only): what makes a dip worth buying? Levers inside calm weather, 21 foreign markets, each day counts once.
Extra return over the market's own average on the same days (so the lists' flattery mostly cancels)."""
import lib107 as M, resid107 as R7, two107 as T, numpy as np, pandas as pd, sys, os
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(M.HERE, "../r72")); import wpanel, glob
HZ = (3, 5, 10, 20); PER = T.ER[:4]


def load(mk):
    f = [d for d in glob.glob(f"{R7.W}/*/{mk}") + glob.glob(f"{R7.W}/{mk}") if os.path.isdir(d)][0]; P = wpanel.panel(f); return {k: (v.loc[:M.CUT] if hasattr(v, "loc") else v) for k, v in P.items()}


def one(mk):
    P = load(mk); C, O, H, L, V, el = (P[k] for k in ("C", "O", "H", "L", "V", "elig")); O = O.where(O > 0, C); el = el & (C.index >= "2004-01-01")[:, None]; r, m, MS, Z = R7.readings(C, el); ms = MS.values[:, None]
    F = {h: M.fwd(O, h) for h in HZ}; base = {h: F[h].where(el).mean(1) for h in HZ}; pc = lambda x: x.where(el).rank(axis=1, pct=True); z = {k: M.stretch(C, k) for k in (1, 3, 5, 10)}
    mom12, mom6, hi = pc(C.shift(20) / C.shift(250) - 1), pc(C / C.shift(120) - 1), C / C.rolling(250, min_periods=200).max() - 1; up = C > C.rolling(200, min_periods=150).mean(); vol = pc(r.rolling(60, min_periods=40).std())
    val = V * C; tv = val.rolling(5, min_periods=3).mean() / val.shift(5).rolling(60, min_periods=40).mean(); m5 = m.rolling(5).sum() / (m.rolling(60).std() * np.sqrt(5)); m5 = m5.values[:, None]; ibs = (C - L) / (H - L).where(H > L); down = (C.diff() < 0).rolling(3).sum() == 3; g1 = O / C.shift(1) - 1
    calm = ms > -.59; lead = (mom6 >= .8) & calm; dip = lead & (z[3] <= -1.5); S = {
        "leader 6m, z3<-1.5 (base)": dip, "  z3 -1 to -1.5": lead & (z[3] <= -1) & (z[3] > -1.5), "  z3 -1.5 to -2": lead & (z[3] <= -1.5) & (z[3] > -2), "  z3 -2 to -3": lead & (z[3] <= -2) & (z[3] > -3), "  z3 below -3": lead & (z[3] <= -3), "  z1<-2": lead & (z[1] <= -2), "  z5<-1.5": lead & (z[5] <= -1.5), "  own z5<-1.5": lead & (Z[5] <= -1.5), "  own z5<-2": lead & (Z[5] <= -2),
        "  base, market up over 5 days": dip & (m5 > 0), "  base, market down over 5 days": dip & (m5 <= 0), "  base, market down hard (<-1)": dip & (m5 <= -1), "  base, quiet volume (<1x)": dip & (tv < 1), "  base, heavy volume (>1.5x)": dip & (tv > 1.5),
        "  base, close near the low (IBS<.2)": dip & (ibs < .2), "  base, close near the high (IBS>.6)": dip & (ibs > .6), "  base, 3 down days": dip & down, "  base, above 200-day": dip & up, "  base, below 200-day": dip & ~up,
        "  base, calm > .5": dip & (ms > .5), "  base, calm -.59..0.5": dip & (ms <= .5), "  base, wild half": dip & (vol >= .5), "  base, quiet half": dip & (vol < .5), "  base, within 10% of 1y high": dip & (hi >= -.10), "  base, 10-25% off the high": dip & (hi < -.10) & (hi >= -.25), "  base, more than 25% off": dip & (hi < -.25),
        "  both leaders lists (6m and 12m)": dip & (mom12 >= .8), "  6m only (12m not top fifth)": dip & (mom12 < .8), "leader 12m only, z3<-1.5": calm & (mom12 >= .8) & (mom6 < .8) & (z[3] <= -1.5), "middle 6m (.4-.8), z3<-1.5": calm & (mom6 >= .4) & (mom6 < .8) & (z[3] <= -1.5), "top tenth 6m, z3<-1.5": calm & (mom6 >= .9) & (z[3] <= -1.5), "all leaders 6m": lead}
    out = []
    for k, s in S.items():
        s = s & el; row = dict(market=mk, sig=k, n=s.values.sum() / 16)
        for h in HZ:
            d = M.daily(s, F[h]); x = d - base[h].reindex(d.index); row[f"a{h}"] = d.mean(); row[f"x{h}"] = x.mean(); row[f"d{h}"] = len(d)
            for p, a, b in PER: row[f"x{h}_{p}"] = x.loc[a:b].mean() if len(x.loc[a:b]) >= 5 else np.nan
        out.append(row)
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex: R = pd.DataFrame([x for y in ex.map(one, T.W) for x in y])
    R.to_pickle(os.path.join(os.path.dirname(M.DATA), "levers.pkl")); print("after costs / above the market's average the same days [markets above], at 3, 5, 10, 20 sessions | signals a year a market | above the market at 5 by era | at 20 by era")
    for k in R.sig.unique():
        q = R[R.sig == k]; w = lambda c, h: np.average(q[c].fillna(0), weights=q[f"d{h}"].clip(lower=1)); print(f"{k:38s} " + " ".join(f"{100*w(f'a{h}',h):+5.2f}/{100*w(f'x{h}',h):+5.2f}[{(q[f'x{h}']>0).sum():2d}]" for h in HZ) + f" | {q.n.mean():4.0f} | " + " ".join(f"{100*q[f'x5_{p[0]}'].mean():+5.2f}" for p in PER) + " | " + " ".join(f"{100*q[f'x20_{p[0]}'].mean():+5.2f}" for p in PER))
