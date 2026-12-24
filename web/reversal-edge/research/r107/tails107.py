"""Round 107, step 16 (design years only): the trades one by one. Best and worst, how much rests on a few lucky ones, what stop-losses do."""
import pool107 as P, brake107 as B, robust107 as RB, numpy as np, pandas as pd, sys, os, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
import sim106 as S
def stops(W, kind):
    """stop-losses need the position, so they run in sim106 (one engine): k_atr = trailing stop in units of the stock's normal day; fail_n = sold if below the buy price after n sessions."""
    e = RB.rule(W); vol = W["vol"] * W["C"]; pan = {**W.pan, "atr": vol}; kw = dict(cand=e["cand"], rank=e["rank"], exit_mask=e["exit"], w=.05, slots=20, per_day=5, cap=20, start="2004-01-01"); r = S.simulate(pan, **kw, **kind); return r
def job(a): s, nm, kind = a; W = G[s]; eq, inv, tr = stops(W, kind); return s, nm, P.row(nm, (eq, inv, tr), wide=46)
if __name__ == "__main__":
    G = {"ALL 21": P.World(P.OLD), "8 DEVELOPED": P.World(B.DEV)}
    for s, W in G.items():
        eq, inv, tr = W.go(RB.rule(W)); tr["stock"] = [W.names[j] for j in tr.j]; tr["buy"] = W.dates[tr.d1.values]; tr["held"] = np.where(tr.xo > 0, tr.xo - tr.d1, 0); n = tr.net; q = n.quantile([.01, .05, .25, .5, .75, .95, .99])
        print(f"== {s}: {len(tr)} trades | percentiles 1/5/25/50/75/95/99: " + " ".join(f"{100*x:+.1f}" for x in q) + f" | mean {100*n.mean():+.2f} | without the best 1%: {100*n[n<q[.99]].mean():+.2f}, without best and worst 1%: {100*n[(n<q[.99])&(n>q[.01])].mean():+.2f} | held {tr.held.mean():.1f} sessions")
        for lab, x in (("best", tr.nlargest(12, "net")), ("worst", tr.nsmallest(12, "net"))): print(f"  {lab}: " + "; ".join(f"{a.stock} {a.buy.date()} {100*a.net:+.0f}%" for a in x.itertuples()))
        y = tr.groupby(tr.buy.dt.year).net.agg(["size", "mean", lambda v: (v > 0).mean()]); e = eq.resample("YE").last().pct_change(); e.iloc[0] = eq.loc["2004"].iloc[-1] - 1; print("  by year: " + " ".join(f"{d.year}:{100*v:+.0f}%({int(y['size'].get(d.year,0))})" for d, v in e.items()))
    J = [(s, nm, k) for s in G for nm, k in (("no stop", {}), ("trailing stop 3 normal days", dict(k_atr=3.)), ("trailing stop 5 normal days", dict(k_atr=5.)), ("trailing stop 8 normal days", dict(k_atr=8.)), ("sold if below the buy price after 5 sessions", dict(fail_n=5)), ("sold if below the buy price after 10 sessions", dict(fail_n=10)))]
    with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex: R = list(ex.map(job, J))
    for s in G: print(f"== STOPS {s}\n" + " " * 46 + " ".join(f"{e[0]:>10s}" for e in P.ER)); print("\n".join(x for q, n, x in R if q == s))
