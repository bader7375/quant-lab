"""Round 114, looking for a hidden mistake: is any fund's worth dated a day early, do the trades depend on a few funds, on the open print, on the last hour?  R114_OPEN=1 python3 audit114.py"""
import lib114 as L, books114 as B, explore114c as C3, numpy as np, pandas as pd, pickle, os
P2 = ["2005-01-01", "2010-01-01", "2015-01-01", "2020-01-01", "2023-06-01", "2026-12-23"]
if __name__ == "__main__":
    W = B.World(); Z = W.Z; dN = np.log(Z["N"].ffill(limit=3)).diff().clip(-.1, .1); g = np.isin(W.grp, ["bond", "muni", "preferred"]); early = []; n = 0
    for k in ("bond", "muni", "preferred", "equity"):
        c = [s for s in dN.columns if L.GROUP[s] == k]; m = dN[c].median(axis=1)
        for a, b in zip(P2[:-1], P2[1:]):
            x = dN.loc[a:b, c]; q = m.loc[a:b]; nx = q.shift(-1); pv = q.shift(1)
            for s in c:
                v = x[s]
                if v.notna().sum() < 250: continue
                n += 1; now, nxt, prv = v.corr(q), v.corr(nx), v.corr(pv)
                if nxt > now: early.append((s, k, a[:4], round(now, 2), round(nxt, 2), round(prv, 2)))
    print(f"fund-periods checked {n}; the worth moved more with tomorrow than with today in {len(early)}: {early[:20]}")
    bad = sorted({e[0] for e in early}); rt = C3.bill(W.dates).values; T, N = W.el.shape; bl = np.broadcast_to(g[None, :], (T, N)); E = B.E
    def show(nm, m, **k): e, i, t = W.go([W.engine("both", mask=m, w=.025)], rate=rt, **k); print(f"{nm:60s}" + "  ".join(f"{a} {100*B.perf(e, x, y)['g']:+5.1f}/{100*B.perf(e, x, y)['dd']:4.1f}" for a, x, y in E)); return e, t
    e, t = show("the rule", bl); show(f"without those {len(bad)} funds", bl & ~np.isin(W.names, bad)[None, :]); d = W.dates[t.d1.astype(int)]; o = t[d >= "2020-01-01"]; s = o.groupby(W.names[o.j.astype(int)]).net.agg(["size", "sum", "mean"]).sort_values("sum", ascending=False); top = list(s.index[:10]); print("2020-26: funds bought", len(s), "| the ten best funds:", {k: (int(v["size"]), round(100 * v["mean"], 2)) for k, v in s.head(10).iterrows()}); show("without the ten funds that earned most in 2020-26", bl & ~np.isin(W.names, top)[None, :])
    n_ = o.net.sort_values(); print(f"2020-26 trades {len(n_)}: average {100*n_.mean():+.2f}%, middle {100*n_.median():+.2f}%, without the best 1% {100*n_.iloc[:-len(n_)//100].mean():+.2f}%, without the best 5% {100*n_.iloc[:-len(n_)//20].mean():+.2f}%, worst {100*n_.iloc[0]:.1f}%, a loss of 10% or more in {(n_ < -.10).sum()}")
    rng = np.random.default_rng(1); hold = {x: [] for x in (0, 1)}
    for z in range(6): h = rng.random(N) < .5; [hold[x].append(B.perf(W.go([W.engine("both", mask=bl & (h if x else ~h)[None, :], w=.025)], rate=rt)[0], "2020-01-01", "2026-12-23")["g"]) for x in (0, 1)]
    print("only a random half of the funds allowed, growth 2020-26:", " ".join(f"{100*v:+.1f}" for x in hold.values() for v in x)); f = pd.Series(e).pct_change().loc["2020":]; R = pickle.load(open(os.path.join(L.BASE, "r107", "risk111.pkl"), "rb"))[("8 x 7.5% + 20 x 3.75%", .002, 0)][0].pct_change().loc["2020":]; sp = Z["spy"].pct_change().loc["2020":]; w = lambda x: (1 + x).resample("W-FRI").prod() - 1; print(f"weekly link of the rule with: Rebound {w(f).corr(w(R)):.2f}, S&P 500 {w(f).corr(w(sp)):.2f}, average bond-type fund {w(f).corr(w(W.peer.pct_change().loc['2020':])):.2f}")
    q = pd.Series(e); dd = 1 - q / q.cummax(); lo = dd.loc["2020":].idxmax(); pk = q.loc[:lo].idxmax(); print(f"the worst fall: from {pk.date()} to {lo.date()}, back at the old high on {q.loc[lo:][q.loc[lo:] >= q[pk]].index[0].date()}")
