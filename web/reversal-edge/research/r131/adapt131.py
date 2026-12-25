"""Round 131, second attempt (see the addendum of PREREG.md): votes that follow what paid lately.
python3 adapt131.py       -> <root>/<design|open>/adapt.npz: A12 A36 A60 AV W12 W36 W60 WV, rows as in facts.npz"""
import sys, numpy as np, pandas as pd, time, warnings; warnings.filterwarnings("ignore")
import panel131 as P, facts131 as F, learn131 as LN
WINDOWS = (12, 36, 60); HOLD = 40


def links(X, y, ti, wk):
    """evening x fact: the rank link of the fact's place with the place of the 40-session result (rows of one list; unknown fact = 0)."""
    o = np.full((len(wk), X.shape[1]), np.nan); g = np.isfinite(y); e = np.searchsorted(wk, ti)
    order = np.argsort(e, kind="stable"); lo = np.searchsorted(e[order], np.arange(len(wk))); hi = np.searchsorted(e[order], np.arange(len(wk)), side="right")
    for k in range(len(wk)):
        i = order[lo[k]:hi[k]]; i = i[g[i]]
        if len(i) < 60: continue
        a = X[i] - X[i].mean(0); b = y[i] - y[i].mean(); s = np.sqrt((a * a).sum(0) * (b @ b)); o[k] = np.where(s > 0, a.T @ b / np.where(s > 0, s, 1), 0.)
    return o


def weights(L, wk, months, sign):
    """for every evening the average link over the last months whose results are known; 0 while it points against a fixed direction."""
    W = np.zeros_like(L); V = np.nan_to_num(L); n = np.isfinite(L[:, 0]).astype(float); cv = np.vstack([np.zeros(L.shape[1]), np.cumsum(V, 0)]); cn = np.r_[0, np.cumsum(n)]
    for k, t in enumerate(wk):
        b = np.searchsorted(wk, t - HOLD - 1, side="right"); a = np.searchsorted(wk, t - HOLD - 1 - 21 * months, side="right"); m = cn[b] - cn[a]
        if m >= .6 * 21 * months / 5: W[k] = (cv[b] - cv[a]) / m
    return np.where((sign != 0) & (W * sign < 0), 0., W)


def marks(d):
    X, ti, rk, wk = d["X1000"], d["ti"], d["rk"], d["wk"]; g = np.flatnonzero(rk <= 1000); y = d["aim"][1000, "s"]; L = links(X[g], y[g], ti[g], wk); e = np.searchsorted(wk, ti[g]); fam = np.array(LN.FAM); S = {}; m = np.cumsum(d["mk"]); level = np.exp(m); down = level < pd.Series(level).rolling(250, min_periods=200).mean().values; down = down[ti[g]]
    for n in WINDOWS:
        W = weights(L, wk, n, LN.SIGN); part = {f: (X[g][:, fam == f] * W[e][:, fam == f]).mean(1) for f in sorted(set(fam))}
        for v, off in (("A", False), ("W", True)):
            s = sum(np.where(down, 0., p) if off and f == "trend" else p for f, p in part.items()); z = np.full(len(ti), np.nan, "float32"); ok = np.abs(W[e]).sum(1) > 0; q = LN.place(np.where(ok, s, np.nan), ti[g]); z[g] = q; S[f"{v}{n}"] = z
    for v in "AW": S[v + "V"] = LN.place(sum(S[f"{v}{n}"] for n in WINDOWS), ti)
    return S, L


if __name__ == "__main__":
    t0 = time.time(); d = LN.rows(); S, L = marks(d); np.savez(f"{P.DIR}/adapt.npz", **S); print(P.TAG, " ".join(S), f"{time.time()-t0:.0f} s", {v: int(np.isfinite(z).sum()) for v, z in S.items()})
