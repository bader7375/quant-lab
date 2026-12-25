"""Round 129, two extra checks (information).   R128_OPEN=1 R121_OPEN=1 python3 extra129.py"""
import os, sys, numpy as np, pandas as pd; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../r128")); import lib128 as L, learn128 as LN, yearly129 as Y
if __name__ == "__main__":
    assert L.OPEN; print("(a) the payout's size measured on the evening before the purchase")
    for m in ("saudi", "kuwait", "qatar", "dubai"):
        P = L.saudi() if m == "saudi" else L.gulf(m); f, l = ((3, 1), (6, 30)) if m == "saudi" else ((2, 1), (6, 30)); E0 = L.events(P, f, l); y = E0["div"].values / P["raw"][E0.i.values - 8, E0.j.values]; ev = L.events; L.events = lambda *a, _e=E0.assign(y=y), **k: _e.copy(); _, E = Y.yearly(P, f, l); L.events = ev; T = L.trade(P, E, 7, 0); T = T[T.date >= ("2013" if m == "saudi" else "2010")]; print(f"   {m:7s} {Y.line(T)}; from 2020 {Y.line(T[T.date>='2020'])}")
    print("(b) twenty other countries, yearly payers, 2% or more"); al = []
    for c in sorted(os.listdir(f"{L.TOP}/world")):
        if c in LN.SKIP or not os.path.isdir(f"{L.TOP}/world/{c}"): continue
        P = LN.country(c)
        if P is None: continue
        E = L.events(P, (1, 1), (12, 31)); keep = []
        for s, g in E.groupby("s"):
            ds = g.date.values
            for x in g.itertuples(): gap = (np.datetime64(x.date) - ds) / np.timedelta64(1, "D"); keep.append((x.Index, not ((gap > 0) & (gap <= 330)).any() and ((gap > 330) & (gap <= 800)).any()))
        if not len(E): continue
        k = pd.Series(dict(keep)).reindex(E.index).astype(bool) & (E.y >= .02)
        if k.any(): T = L.trade(P, E[k], 7, 0, cost=0.); T["c"] = c; al.append(T)
    W = pd.concat(al); sh = lambda q: f"{100*q.x.mean():+.2f}% (t {L.tw(q):.1f}, n {len(q)})"
    for nm, a, z in (("to 2012", "1990", "2012-12-31"), ("2013-19", "2013", "2019-12-31"), ("2020-26, never looked at", "2020", "2026-12-31")): q = W[(W.date >= a) & (W.date <= z)]; print(f"   {nm:26s} before costs, over the own market {sh(q)}; after 0.4% costs {100*(q.x.mean()-.004):+.2f}%; countries above 0 before costs: {sum(g.x.mean() > 0 for _, g in q.groupby('c') if len(g) >= 20)} of {sum(len(g) >= 20 for _, g in q.groupby('c'))}")
    q = W[W.date >= "2020"]; print("   2020-26 by country: " + "  ".join(f"{c} {100*g.x.mean():+.2f} ({len(g)})" for c, g in q.groupby("c") if len(g) >= 20))
