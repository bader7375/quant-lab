"""Round 129, data check: the same Gulf trades counted from the raw prices plus the payout, so that no payout can be counted twice or be missing.   R128_OPEN=1 R121_OPEN=1 python3 rawcheck129.py"""
import os, sys, numpy as np, pandas as pd; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r128")); import lib128 as L, yearly129 as Y
if __name__ == "__main__":
    assert L.OPEN; sys.path.insert(0, os.path.join(HERE, "../r121")); import lib121 as G; tot = []
    for mk in ("kuwait", "qatar", "dubai"):
        P = L.gulf(mk); T, E = Y.yearly(P, (2, 1), (6, 30)); T = L.trade(P, E, 7, 0); T = T[T.date >= "2010"].copy(); raw = {}; R = []
        for t in T.itertuples():
            if t.s not in raw: d = G.read(os.path.join(G.RAW, "raw", mk, f"{t.s}.csv")); raw[t.s] = d[d.volume > 0]
            d = raw[t.s]; a, b = P["d"][t.a], P["d"][t.b]; ia, ib = d.index.searchsorted(a), d.index.searchsorted(b)                                            # the first trading day at or after the planned one
            if ib >= len(d) or ia >= ib: R.append((np.nan,) * 4); continue
            o = lambda i: d.open.iloc[i] if d.open.iloc[i] > 0 and abs(d.open.iloc[i] / d.close.iloc[i] - 1) <= .25 else d.close.iloc[i]
            inside = d.index[ia] < pd.Timestamp(t.date) <= d.index[ib]; pay = t.div if inside else 0.; R.append(((o(ib) + pay) / o(ia) - 1, (d.close.iloc[ib] + pay) / o(ia) - 1, pay / o(ia), o(ib) / o(ia) - 1))
        T[["raw", "rawc", "pay", "px"]] = R; c = .998 / 1.002; T["r1"] = (1 + T.raw) * c - 1; T["r2"] = (1 + T.rawc) * c - 1; ok = T.raw.notna() & (T.raw.abs() < .6); q = T[ok]; tot.append(q.assign(mk=mk))
        print(f"{mk:7s} n {len(q)} of {len(T)}: as tested {100*q.r.mean():+.2f}%, raw prices plus payout {100*q.r1.mean():+.2f}% (sold at the close {100*q.r2.mean():+.2f}%); the payout itself {100*q.pay.mean():.2f}%, the price without it {100*q.px.mean():+.2f}%; differs by more than 1 point in {(q.r - q.r1).abs().gt(.01).sum()} trades; from 2020 {100*q[q.date>='2020'].r.mean():+.2f} / {100*q[q.date>='2020'].r1.mean():+.2f} / close {100*q[q.date>='2020'].r2.mean():+.2f}")
        w = q[(q.r - q.r1).abs() > .01][["s", "date", "div", "y", "r", "r1", "pay", "px"]]; print(w.sort_values("date").tail(12).round(4).to_string(index=False) if len(w) else "   none")
    A = pd.concat(tot); A["x1"] = A.r1 - A.m; A["x2"] = A.r2 - A.m; print(f"together n {len(A)}: as tested {100*A.r.mean():+.2f} (over the market {100*A.x.mean():+.2f}, t {L.tw(A):.1f}); raw {100*A.r1.mean():+.2f} ({100*A.x1.mean():+.2f}, t {L.tw(A, 'x1'):.1f}); raw, sold at the close {100*A.r2.mean():+.2f} ({100*A.x2.mean():+.2f}, t {L.tw(A, 'x2'):.1f}); above 0: {100*(A.r1 > 0).mean():.0f}%"); A.to_pickle(os.path.join(L.TOP, "r129_raw.pkl"))
