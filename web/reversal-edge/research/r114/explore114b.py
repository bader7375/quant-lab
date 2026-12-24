"""Round 114, design years only: can the fills be trusted, where does the gain come from, and how to keep the falls small.  python3 explore114b.py"""
import books114 as B, lib114 as L, numpy as np, pandas as pd
row = B.row
if __name__ == "__main__":
    assert not L.OPEN; W = B.World(); T, N = W.el.shape; g = lambda *k: np.broadcast_to(np.isin(W.grp, k)[None, :], (T, N)); bl = g("bond", "muni", "preferred"); O, C = W.O, W.C; Z = W.Z; k = C / Z["P"]; print("average of all usable funds " + B.f(W.peer.loc["2004-12-31":]))
    base = lambda **q: [W.engine("both", mask=bl, **q)]; e0, i0, t0 = row(W, "bond-like, next open (the base)", base()); keep = W.P["Of"].copy()
    for nm, X in (("filled at the next close", C), ("filled at the middle of high, low, open, close", (O + C + Z["H"] * k + Z["L"] * k) / 4), ("bought at the high, sold at the low third", None)):
        if X is None: continue
        W.P["Of"] = X.where(C.notna()).values; row(W, "bond-like, " + nm, base())
    W.P["Of"] = keep; row(W, "bond-like, 0.8% costs", base(), side=.004); row(W, "bond-like, 1.2% costs", base(), side=.006); row(W, "bond-like, a day late", base(), late=1); row(W, "bond-like, a day late and 0.8%", base(), late=1, side=.004)
    for v in (1e6, 2e6): el = W.el; W.el = L.usable(Z, v); row(W, f"bond-like, at least ${v/1e6:.0f}m a day", base()); row(W, f"all funds, at least ${v/1e6:.0f}m a day", [W.engine("both")]); W.el = el
    row(W, "munis only", [W.engine("both", mask=g("muni"))]); row(W, "bonds only", [W.engine("both", mask=g("bond"))]); row(W, "bonds and preferred", [W.engine("both", mask=g("bond", "preferred"))])
    v = np.log(C.ffill()).diff().rolling(60, min_periods=40).std(); med = v.where(W.el).median(axis=1); s = (.05 * v.rdiv(med, axis=0).clip(.4, 1.3)).values; x = W.engine("both"); x["size"] = s; row(W, "all funds, smaller places for wilder funds", [x])
    vb = np.clip(.004 / v, .3, 1.2); x = W.engine("both"); x["size"] = (.05 * vb).values; row(W, "all funds, places sized to a fixed swing", [x]); x = W.engine("both", mask=bl); x["size"] = (.05 * vb).values; row(W, "bond-like, places sized to a fixed swing", [x])
    for q in (dict(slots=30, w=.0333), dict(slots=15, w=.0667), dict(buy=.9), dict(buy=.9, sell=.6), dict(buy=.9, sell=.4), dict(per_day=2), dict(per_day=8)): row(W, f"bond-like, {q}", base(**q))
    y = e0.resample("YE").last().pct_change().dropna(); print("bond-like by year: " + " ".join(f"{d.year}:{100*v:+.0f}" for d, v in y.items())); p = W.peer.resample("YE").last().pct_change(); print("average fund by year: " + " ".join(f"{d.year}:{100*v:+.0f}" for d, v in p.loc["2005":].items()))
    a = W.above(t0) - .004; d = W.dates[t0.d1.values.astype(int)]; print("above peers by month of buying: " + " ".join(f"{m}:{100*a[d.month == m].mean():+.2f}({(d.month == m).sum()})" for m in range(1, 13))); gp = Z["G"].values[t0.i.astype(int), t0.j.astype(int)]; zz = L.gapz(Z["G"]).values[t0.i.astype(int), t0.j.astype(int)]
    for nm, u, q in (("gap at the signal", gp, (-1, -.12, -.09, -.06, -.03, 0, 1)), ("gap Z at the signal", zz, (-9, -2.5, -2, -1.5, -1, 0, 9))): print(nm + ": " + " ".join(f"{lo}..{hi}: {100*a[(u > lo) & (u <= hi)].mean():+.2f}({((u > lo) & (u <= hi)).sum()})" for lo, hi in zip(q[:-1], q[1:])))
    i = i0.iloc[:, 0]; print("invested on average by period: " + " ".join(f"{n} {100*i.loc[s:e].mean():.0f}%" for n, s, e in B.E))
