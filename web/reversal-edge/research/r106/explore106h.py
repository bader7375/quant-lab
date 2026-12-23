"""Exploration H (design years): the practical shape (A up to 25% + leaders 15 x 5%), order bursts, weather flips, and a yearly walk-forward re-choice."""
import itertools, numpy as np, pandas as pd, explore106c as C, explore106e as E, multi106 as MU, sim106 as S
P, d, el, fin, wx, last, Q = C.P, C.d, C.el, C.fin, C.wx, C.last, C.Q; q = Q["pred"]; A, L, show = E.A, E.L, E.show; calm_out = wx >= 1
ms = np.nan_to_num(P["ms"], nan=0.); ix = pd.Series(P["idx"].values); r = np.log(ix).diff(); sd = r.rolling(60, min_periods=40).std().shift(20); m20 = (np.log(ix / ix.shift(20)) / (sd * np.sqrt(20))).values
fast = np.nan_to_num(m20, nan=0.) <= -1.5; OUT = calm_out | fast
if __name__ == "__main__":
    print("-- A 25% + leaders 75% (15 x 5%)"); show("calm only", [A(), L(.75, out=calm_out)]); show("calm only + fast brake", [A(), L(.75, out=OUT)]); show("same, 10 x 7.5%", [A(), L(.75, n=10, out=OUT)]); show("leaders 50% (10 x 5%)", [A(), L(.5, n=10, out=OUT)]); show("leaders 25% (5 x 5%)", [A(), L(.25, n=5, out=OUT)])
    show("leaders 100% (20 x 5%), A first", [A(), L(1., n=20, out=OUT)]); show("leaders alone 75%", [L(.75, out=OUT)])
    print("-- at most n new buys a week")
    for n in (3, 5, 8): show(f"{n} a week", [A(), L(.75, out=OUT, per_day=n)])
    m = (d >= "2004-01-01"); o = OUT[m]; flips = int(((o[1:]) & (~o[:-1])).sum()); print(f"-- the book is told to go to cash {flips/16:.1f} times a year; in the market {100*(~o).mean():.0f}% of days")
    eq, inv, tr, _ = MU.account(P, [A(), L(.75, out=OUT)], start="2004-01-01"); t = tr[tr.k == 1]; wks = pd.Series(d[t.d1.values]).dt.to_period("W-WED").value_counts(); allw = 16 * 52
    print(f"   leaders: {len(t)/16:.0f} buys a year; weeks with any buy {len(wks)/16:.0f} a year; buys in such a week: median {wks.median():.0f}, 90th percentile {wks.quantile(.9):.0f}, most {wks.max()}; won {100*(t.net>0).mean():.0f}%, average {100*t.net.mean():+.1f}%, held {np.median((t.xo.where(t.xo>0,len(d))-t.d1)):.0f} sessions (median)")
    print("   by year (account):", {int(y): round(100 * (x.iloc[-1] / eq[:x.index[0]].iloc[-2 if len(eq[:x.index[0]].dropna()) > 1 else -1] - 1), 1) for y, x in eq.dropna().groupby(eq.dropna().index.year)})
    print("-- yearly walk-forward re-choice among 72 settings, judged on growth / worst fall of all earlier years (from 2007)")
    G = []
    for n, (a, b), (ol, o_) in itertools.product((10, 15, 20), ((.9, .5), (.9, .3), (.8, .5), (.85, .4)), (("storm", wx >= 2), ("calm", calm_out), ("storm+fast", (wx >= 2) | fast), ("calm+fast", OUT), ("none", np.zeros(len(d), bool)), ("M<=-0.9", ms <= -.9))):
        G.append(((n, a, b, ol), MU.account(P, [A(), L(.75, ent=a, ext=b, n=n, out=o_)], start="2004-01-01")[0]))
    ret = pd.DataFrame({i: g[1].pct_change() for i, g in enumerate(G)}); pick, parts = {}, []
    for y in range(2007, 2020):
        sc = {i: (lambda p: p["ratio"])(S.perf(g[1], "2004-01-01", f"{y-1}-12-31")) for i, g in enumerate(G)}; b = max(sc, key=sc.get); pick[y] = G[b][0]; parts.append(ret[b].loc[str(y)])
    w = (1 + pd.concat(parts)).cumprod(); fixed = eq; print("   picks:", pick)
    for l, a, b in (("2007-12", "2007-01-01", "2012-12-31"), ("2013-19", "2013-01-01", "2019-12-31")):
        x, y_ = S.perf(w, a, b), S.perf(fixed, a, b); med = np.median([S.perf(g[1], a, b)["g"] for g in G]); lo = min(S.perf(g[1], a, b)["g"] for g in G); print(f"   {l}: walk-forward {x['g']*100:+.1f}% / {x['dd']*100:.1f}% | fixed candidate {y_['g']*100:+.1f}% / {y_['dd']*100:.1f}% | all 72 settings: median {med*100:+.1f}%, worst {lo*100:+.1f}%")
