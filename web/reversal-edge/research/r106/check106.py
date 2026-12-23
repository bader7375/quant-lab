"""the fast account must reproduce r104/trendsim.py trade by trade, on several rule shapes."""
import time, numpy as np, pandas as pd
import prep106 as PR, sim106 as S, trendsim as TS
P = PR.library_prep(); B, X = P["B"], P["X"]; el = P["elig"]; ns = P["wx"] < 2; T, N = P["Cl"].shape; bad = 0
c120 = el & (P["Cl"] >= P["hi"][120]) & (P["Cl"] > P["ma"][200]) & np.isfinite(P["hi"][120]); c60 = el & (P["Cl"] >= P["hi"][60]) & np.isfinite(P["hi"][60])
lowvol = -np.where(np.isfinite(P["vol"]), P["vol"], np.inf)
for lab, a, b in [
    ("120 high, below 100 average, storm out", dict(cand=c120, exit_kind="ma", ma_key="sma100", regime=ns, force_exit=~ns), dict(cand=c120, exit_mask=(P["Cl"] < P["ma"][100]) | ~ns[:, None], regime=ns)),
    ("60 high, 3 ATR", dict(cand=c60, exit_kind="atr", k_atr=3.), dict(cand=c60, k_atr=3.)),
    ("60 high, 5 ATR, cap 40, a day late", dict(cand=c60, exit_kind="atr", k_atr=5., cap=40, late=1), dict(cand=c60, k_atr=5., cap=40, late=1))]:
    t0 = time.time(); e1, i1, t1 = TS.simulate(B, X, rank=lowvol, start="2004-01-01", **a); t_a = time.time() - t0
    S.simulate(P, rank=lowvol, start="2004-01-01", **b); t0 = time.time(); e2, i2, t2 = S.simulate(P, rank=lowvol, start="2004-01-01", **b); t_b = time.time() - t0
    k1 = sorted(zip(t1.i, t1.j, t1.d1, t1.xo.fillna(-1).astype(int), t1.net.round(9))); k2 = sorted(zip(t2.i, t2.j, t2.d1, t2.xo, t2.net.round(9)))
    d = float((e1 - e2).abs().max()); ok = k1 == k2 and d < 1e-9; bad += not ok
    print(f"{lab:42s} old {len(k1)} trades {t_a:.1f}s, new {len(k2)} trades {t_b:.2f}s, biggest account difference {d:.1e}: {'SAME' if ok else 'DIFFERENT'}")
print("all the same" if not bad else f"{bad} DIFFERENT")
