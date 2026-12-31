"""Round 154: checks of help154.py that judge nothing. (1) Prices after a session cannot change what was known on it: facts of old signals stay the same when the later rows are cut away.
(2) VWAP since the purchase, its width, the 5-session VWAP and every sale day again with plain loops on one country and on the Saudi library. (3) In the whole account every sale happens on the day the helper names."""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import help154 as H, world152 as W2, family151 as F
from engine import Book
def facts(B, W, n=None):
    if n:
        ix = B.dates[:n]; q = lambda X: pd.DataFrame(X[:n], index=ix, columns=B.cols); B = Book(C=B.C.iloc[:n], O=q(W.O), elig=q(W.el), week=B._wk); W = F.World(W.O[:n], W.H[:n], W.L[:n], W.C[:n], W.V[:n], W.el[:n], ix, None, which=["m", "q", "b", "k"])
    return B, W, H.helpers(B, W, H.papers(B, False))
bad = 0; rng = np.random.default_rng(3)
for name in ("saudi", "japan", "germany"):
    B, W = H.library_() if name == "saudi" else H.country([m for m in W2.FOLD if name in m][0]); B._wk = "W-THU" if name == "saudi" else "W-FRI"; B, W, A = facts(B, W); T = B.T; cut = int(T * .8); _, _, Z = facts(B, W, cut)
    m = A.merge(Z, on=["i", "j"], suffixes=("", "_")); same = {k: float(np.nanmax(np.abs(m[k].astype(float) - m[k + "_"].astype(float)))) for k in ("o1", "o2", "o3")}; f = m[m.d1 + H.LONG + 1 < cut]; ex = {k: int((f[k].astype(float) != f[k + "_"].astype(float)).sum()) for k in ("f1", "f2", "f3", "f3_i", "x1", "x2", "x3", "x4", "x5")}
    print(name, len(A), "signals,", len(m), "before the cut; largest change of a rank value", max(same.values()), "| changed answers", ex); bad += max(same.values()) > 1e-6 or any(ex.values())
    wrong = 0; P = (np.where(np.isfinite(W.H), W.H, W.C) + np.where(np.isfinite(W.L), W.L, W.C) + W.C) / 3
    for r in A.iloc[rng.choice(len(A), min(120, len(A)), replace=False)].itertuples():
        j, d1 = r.j, r.d1; q = lambda t: W.V[t, j] / P[t, j] if np.isfinite(P[t, j]) and W.V[t, j] > 0 else 0.; x4 = x5 = None; s0 = s1 = s2 = 0.; f3 = -1
        for t in range(r.i + 1, min(r.i + 10, T - 1) + 1):
            d = [u for u in range(t - 4, t + 1) if q(u) > 0]
            if len(d) >= 4 and W.C[t, j] >= sum(q(u) * P[u, j] for u in d) / sum(q(u) for u in d) - 1e-12: f3 = t; break
        for t in range(d1, min(d1 + 79, T - 1) + 1):
            w = q(t); s0 += w; s1 += w * P[t, j] if w else 0; s2 += w * P[t, j] ** 2 if w else 0
            if not s0 or not np.isfinite(W.C[t, j]): continue
            v = s1 / s0; sd = max(np.sqrt(max(s2 / s0 - v * v, 0)), .5 * W.A[t, j]) if np.isfinite(W.A[t, j]) else np.sqrt(max(s2 / s0 - v * v, 0))
            if x5 is None and d1 + 4 <= t < d1 + 40 and W.C[t, j] < v - 2 * sd - 1e-9: x5 = t + 1
            if x4 is None and t >= d1 + 39 and W.C[t, j] < v - 1e-9: x4 = t + 1
        wrong += (f3 != r.f3_i) + ((x5 or d1 + 40) != r.x5) + ((x4 or d1 + 80) != r.x4)
        for k in ("x1", "x2", "x3"):
            hit = next((t + 1 for t in range(d1, min(d1 + 39, T - 1) + 1) if W.C[t, j] >= {"x1": W.R["q"][0][t, j], "x2": W.R["q"][0][t, j] + W.R["q"][1][t, j], "x3": W.R["k"][0][t, j]}[k]), d1 + 40); wrong += hit != r._asdict()[k]
    print("   plain loops:", wrong, "answers differ"); bad += wrong
    if name == "saudi":
        import leaders as LD; e = A.x1.values - 1; z = e < T; X = np.zeros((T, B.N), bool); X[A.i, A.j] = True; E = np.zeros((T, B.N), bool); E[e[z], A.j.values[z]] = True; _, _, tr, _ = LD.run(B, [dict(cand=X, rank=np.nan_to_num(B.VOL, nan=-9), exit=E, cap=40, slots=10, w=.025, per_day=2)], start="2004-01-01"); q = tr[tr.xo > 0].merge(A[["i", "j", "x1"]], on=["i", "j"]); print("   account:", len(q), "sales,", int((q.xo != q.x1).sum()), "on another day than the helper says"); bad += int((q.xo != q.x1).sum())
print("ALL THE SAME" if not bad else "SOMETHING DIFFERS")
