"""Round 128: is the opening price on the dividend date real?  (Saudi 2013-19)  Yahoo sometimes writes yesterday's close into an empty opening price; on the dividend date that would look like a profit."""
import glob, os, numpy as np, pandas as pd, lib128 as L
assert not L.OPEN; P = L.saudi(); E = L.events(P); E = E[(E.date >= "2013-01-01") & (E.date <= "2019-12-31") & (E.i + 3 < len(P["d"]))]; row = []
for s, g in E.groupby("s"):
    d = pd.read_csv(f"{L.WORK}/edge26/data/d/{s}.SR.csv", index_col=0, parse_dates=True); d = d[~d.index.duplicated(keep="last")].sort_index().reindex(P["d"])
    pc = d.close.ffill().shift(1); same = (d.open - pc).abs() < 1e-6 * pc; out = (d.open > d.high * 1.0005) | (d.open < d.low * .9995); w = (d.index >= "2013-01-01")
    for x in g.itertuples(): row.append((x.s, x.i, x.kind, x.y, bool(same.iloc[x.i]), bool(out.iloc[x.i]), d.volume.iloc[x.i], d.open.iloc[x.i] / pc.iloc[x.i] - 1, d.close.iloc[x.i] / pc.iloc[x.i] - 1, float(same[w].mean()), P["el"][x.i - 1, x.j]))
Q = pd.DataFrame(row, columns=["s", "i", "kind", "y", "same", "out", "vol", "gap", "cc", "usual", "el"]); Q = Q[Q.el]
print("payouts of shares that can be traded:", len(Q)); print(f"opening price on D exactly yesterday's close: {100*Q.same.mean():.1f}% (on an ordinary day of the same shares {100*Q.usual.mean():.1f}%) | outside the day's own range {100*Q.out.mean():.1f}% | no volume {100*(Q.vol<=0).mean():.1f}%")
B = Q[Q.y >= .02]; print(f"payout of 2% or more: n {len(B)}, opening price exactly yesterday's close {100*B.same.mean():.1f}%; middle fall at the open {100*B.gap.median():.2f}%, at the close {100*B.cc.median():.2f}%, middle payout {100*B.y.median():.2f}%")
for nm, T0 in (("all", E), ("opening price differs from yesterday's close", E.merge(Q[~Q.same & ~Q.out][["s", "i"]], on=["s", "i"])), ("opening price equals yesterday's close or is outside the range", E.merge(Q[Q.same | Q.out][["s", "i"]], on=["s", "i"]))):
    for kind, k, y in (("assembly", 7, .02), ("board", 2, 0)):
        S = T0[(T0.kind == kind) & (T0.y >= y)]; T = L.trade(P, S, k, 0)
        a, j = T.a.values, T.j.values; b = T.b.values; pre = P["C"][b - 1, j] / P["O"][a, j] - 1; m1 = np.exp(P["cum"][b] - P["cum"][a]) - 1; nite = P["O"][b, j] / P["C"][b - 1, j] - 1; clo = P["C"][b, j] / P["O"][b, j] - 1
        print(f"{nm:62s} {kind:9s} n {len(T):4d} | whole trade after costs over market {100*T.x.mean():+.2f}% (t {L.tw(T):.1f}) | up to the last close with the payout {100*pre.mean():+.2f}%, the night into D {100*nite.mean():+.2f}%, D itself from open to close {100*clo.mean():+.2f}%")
