"""Round 152 checks. 1. cutting the data changes no habit of a finished year (all windows end 10 sessions before the cut), no dip and no record before the cut. 2. the record worked out by hand.
Usage: RE_WORK=... python3 check152.py     (practice years only)"""
import os, sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("", "../r151", "../r147", "../tadawul")]
import library as LB, family151 as F, own152 as OW, dips152 as D2, habits152 as H; from back147 import lim

if __name__ == "__main__":
    D = LB.panel(start="2001-01-01", end="2019-12-31"); cols = np.flatnonzero(D["elig"].values.sum(0) > 800)[::3]
    def world(n=None): q = [D[k].values[:n, cols].astype(float) for k in ("O", "H", "L", "C", "VAL")]; ix = D["C"].index[:n]; return F.World(*q, D["elig"].values[:n, cols].astype(bool), ix, np.array([lim(d) for d in ix]), which=["m", "q"])
    W = world(); ix = W.dates; T = OW.trades(W, OW.signals(W)); DD = D2.remember(D2.table(W)); bad = 0; dy = lambda W: H.daily(W.O, W.H, W.L, W.C, W.V, W.el, W.up); A = dy(W)
    for day in ("2009-12-31", "2012-12-31", "2015-12-31", "2017-06-29"):
        n = int(np.searchsorted(ix, pd.Timestamp(day), side="right")); Z = world(n); t = OW.trades(Z, OW.signals(Z)); a, b = T[T.k < n - 1].sort_values(["way", "j", "i"]), t[t.k < n - 1].sort_values(["way", "j", "i"]); s = a.shape == b.shape and np.allclose(a[["i", "j", "k", "raw", "avg"]].astype(float), b[["i", "j", "k", "raw", "avg"]].astype(float)); bad += not s
        d = D2.remember(D2.table(Z)); a, b = DD[DD.k < n - 1].sort_values(["depth", "j", "i"]), d[d.k < n - 1].sort_values(["depth", "j", "i"]); c = ["i", "j", "k", "raw", "avg", *D2.FACTS]; s2 = a.shape == b.shape and np.allclose(a[c].astype(float).fillna(-9), b[c].astype(float).fillna(-9)); bad += not s2
        w = np.zeros(len(ix), bool); w[n - 260:n - 11] = True; h1, h2 = H.year(A, w), H.year(dy(Z), w[:n]); s3 = np.allclose(h1.fillna(-9), h2.fillna(-9)); bad += not s3; print(day, "trades", s, "dips and records", s2, "habits", s3, flush=True)
    q = DD[(DD.depth == 1.5)]; y = 2014; p = q[(q.y >= 2009) & (q.ys < y)]; m = np.mean(list(p.on)); hand = {}
    for j in sorted(set(p.j)):
        r = [x for x, z in zip(p.on, p.j) if z == j]
        if len(r) >= 5: hand[j] = (sum(r) + 30 * m) / (len(r) + 30) - m
    got = DD[(DD.y == y) & DD.record.notna()].groupby("j").record.first(); ok = all(abs(hand[j] - v) < 1e-12 for j, v in got.items()); print("record by hand for", len(got), "shares:", "the same" if ok else "NOT the same"); print("ALL GOOD" if bad == 0 and ok else "PROBLEM")
