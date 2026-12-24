"""Round 112, made AFTER the exam (information for the screen): how many patches of the ground would agree in all three periods by luck alone?
Test A turns the sign of whole blocks of 13 weeks at random (the same turn for every patch, so storms and neighbours stay together): the link between place and result is gone, everything else stays.
Test B gives every stock another stock's results for the whole period (its place on the map stays its own).
R112_OPEN=1 python3 luck112.py"""
import json, os, sys, numpy as np, pandas as pd, lib112 as L, after112 as A
assert L.OPEN, "needs R112_OPEN=1"
rng = np.random.default_rng(112); N = 4000; o = {}


def agree(m, ok):
    """m: draws x periods x patches (means), ok: periods x patches with 50 stock-weeks or more."""
    s = np.sign(m); g = ok.all(0); return ((s == s[:, :1]).all(1) & g & (s[:, 0] != 0)).sum(1)


def turn(tabs, size):
    M, K = [], []
    for S, n in tabs:
        b = np.arange(len(S)) // size; f = rng.choice([-1., 1.], (N, b.max() + 1)); BS = np.zeros((b.max() + 1, S.shape[1])); np.add.at(BS, b, S); M.append(f @ BS / np.maximum(n.sum(0), 1)); K.append(n.sum(0) >= 50)
    K = np.array(K); real = np.array([S.sum(0) / np.maximum(n.sum(0), 1) for S, n in tabs])[None]; return int(agree(real, K)[0]), agree(np.stack(M, 1), K), int(K.all(0).sum())


def tables(R, key, P):
    out = []
    for q in R:
        w = pd.Index(sorted(q.t.unique())); i = w.get_indexer(q.t); S = np.zeros((len(w), P)); n = np.zeros_like(S); k = key(q); np.add.at(S, (i, k), q.above.values); np.add.at(n, (i, k), 1); out.append((S, n))
    return out


def report(nm, tabs):
    for size in (13, 26):
        real, d, valid = turn(tabs, size); p = float((d >= real).mean()); print(f"{nm:34s} blocks of {size} weeks: {real} of {tabs[0][0].shape[1]} patches agree ({valid} could); by luck {d.mean():.1f} on average, {int(np.quantile(d, .95))} or more in 1 of 20 draws; {real} or more in {100 * p:.2f}% of {N} draws"); o[f"{nm}|{size}"] = dict(real=real, valid=valid, luck=round(float(d.mean()), 1), p95=int(np.quantile(d, .95)), share=round(p, 4))


R = [A.rows(m, a, b) for _, m, a, b in A.PER]; key = lambda q: (q.wx * 21 + q.s * 3 + q.h).values.astype(int); T = tables(R, key, 42); report("Saudi, all", T)
for w, nm in ((0, "Saudi, normal days"), (1, "Saudi, storms")): report(nm, [(S[:, 21 * w:21 * w + 21], n[:, 21 * w:21 * w + 21]) for S, n in T])

# test B: another stock's results
def panel(mk, a, b, h=40):
    B = L.load(mk); s = A.score(B); ab = L.result(B, h); W = L.weeks(B, a, b, h); K = np.full((len(W), ab.shape[1]), -1); X = np.full((len(W), ab.shape[1]), np.nan)
    for i, t in enumerate(W):
        g = np.flatnonzero(B["el"][t] & np.isfinite(ab[t]) & np.isfinite(B["S"][t]) & np.isfinite(s[t])); K[i, g] = int(B["ms"][t] <= L.STORM) * 21 + np.digitize(B["S"][t][g], A.SB, right=True) * 3 + np.clip((s[t][g] * 3).astype(int), 0, 2); X[i, g] = ab[t][g]
    u = (K >= 0).any(0); return K[:, u], X[:, u]


Q = [panel(m, a, b) for _, m, a, b in A.PER]; D = 1500; M = np.zeros((D, 3, 42)); C = np.zeros((D, 3, 42))
for i, (K, X) in enumerate(Q):
    for d in range(D):
        Y = X[:, rng.permutation(X.shape[1])]; g = (K >= 0) & np.isfinite(Y); k = K[g]; M[d, i] = np.bincount(k, Y[g], 42); C[d, i] = np.bincount(k, minlength=42)
s = np.sign(M); d = ((s == s[:, :1]).all(1) & (C >= 35).all(1)).sum(1); real = o["Saudi, all|13"]["real"]; print(f"another stock's results: by luck {d.mean():.1f} on average, {int(np.quantile(d, .95))} or more in 1 of 20 draws; {real} or more in {100 * (d >= real).mean():.2f}% of {D} draws"); o["Saudi, all|swap"] = dict(real=real, luck=round(float(d.mean()), 1), p95=int(np.quantile(d, .95)), share=round(float((d >= real).mean()), 4))

if "us" in sys.argv:
    B = L.load("us"); ab = L.result(B, 40); PU = [("1990-01-01", "2003-12-31"), ("2004-01-01", "2019-12-31"), ("2020-01-01", "2026-12-31")]; TU = []
    for a, b in PU:
        W = L.weeks(B, a, b, 40); S = np.zeros((len(W), 14)); n = np.zeros_like(S)
        for i, t in enumerate(W):
            g = np.flatnonzero(B["el"][t] & np.isfinite(ab[t]) & np.isfinite(B["S"][t])); k = int(B["ms"][t] <= L.STORM) * 7 + np.digitize(B["S"][t][g], A.SB, right=True); np.add.at(S, (i, k), ab[t][g]); np.add.at(n, (i, k), 1)
        TU.append((S, n))
    report("US, all", TU); report("US, normal days", [(S[:, :7], n[:, :7]) for S, n in TU]); report("US, storms", [(S[:, 7:], n[:, 7:]) for S, n in TU])
f = os.path.join(L.HERE, "luck112.json"); old = json.load(open(f)) if os.path.exists(f) else {}; old.update(o); json.dump(old, open(f, "w"), indent=1)
