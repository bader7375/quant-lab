"""Exploration E (design years): one account with two engines. A = the storm swing's price shape + ranker 50% (no market model or company
accounts in the library); L = the leaders book. Shares of the account, brakes on the falls, stress."""
import sys, numpy as np, pandas as pd, explore106c as C, multi106 as MU, sim106 as S
P, d, el, fin, wx, last, Q, storm, deep = C.P, C.d, C.el, C.fin, C.wx, C.last, C.Q, C.storm, C.deep; q = Q["pred"]
z = P["z"]; f = z <= -2.22; f = f & ~np.vstack([np.zeros((1, f.shape[1]), bool), f[:-1]]); vol = np.where(np.isfinite(P["vol"]), P["vol"], -1)
def A(k=1., slots=10): return dict(cand=el & f & storm[:, None] & (q >= .5), rank=vol, cap=40, slots=slots, w=.025 * k, per_day=2)
def L(share=1., ent=.9, ext=.5, n=15, when=last, out=storm, score=q, size=None, per_day=None, extra=None):
    c = el & (score >= ent) & when[:, None]
    if extra is not None: c = c & extra
    return dict(cand=c, rank=score, exit=((score < ext) & fin & when[:, None]) | out[:, None], regime=~out, slots=n, w=share / n, size=size, per_day=per_day or n)
def show(lab, e, **k):
    eq, inv, tr, miss = MU.account(P, e, start="2004-01-01", **k); o = f"{lab:44s}"
    for l, a, b in C.ER:
        p = S.perf(eq, a, b); o += f" | {l} {p['g']*100:+5.1f}% /{p['dd']*100:4.1f}% r{p['ratio']:4.2f} 12m{p['w12']*100:+4.0f}"
    print(o + f" | {len(tr)/16:4.0f}/yr inv {inv.sum(axis=1).loc['2004':].mean()*100:3.0f}% missed {miss}", flush=True); return eq
if __name__ == "__main__":
    print("-- each engine alone, then together"); show("A alone (25%)", [A()]); show("leaders 100%", [L()])
    for s in (.25, .5, .75, 1.): show(f"A 25% + leaders {s:.0%}", [A(), L(s)])
    show("A 50% (5% a position) + leaders 100%", [A(2), L(1.)])
    print("-- brakes: smaller sizes when the market itself swings wildly (60-day volatility of the equal-weight market, at the signal)")
    r = pd.Series(P["idx"].values).pct_change(); mv = r.rolling(60, min_periods=40).std().values; mv20 = r.rolling(20, min_periods=15).std().values
    print("   market daily volatility, median by period:", {e: round(float(np.nanmedian(mv[(d >= a) & (d <= b)])) if False else float(np.nanmedian(mv[(d >= a) & (d <= b)])), 4) for e, a, b in C.ER})
    for t in (.006, .008, .010, .012):
        k = np.minimum(1, t / mv); show(f"size x min(1, {t:.1%} / market vol)", [A(), L(size=np.repeat((k / 15)[:, None], el.shape[1], 1))])
    print("-- brakes by weather: clouds"); show("no new buys in clouds", [A(), {**L(), "regime": wx == 0}]); show("clouds out too", [A(), L(out=wx >= 1)])
    print("-- only stocks above their own average"); up1 = P["Cl"] > P["ma"][100]; up2 = P["Cl"] > P["ma"][200]; up5 = P["Cl"] > P["ma"][50]
    show("buy only above the 200-day average", [A(), L(extra=up2)]); show("buy only above the 100-day average", [A(), L(extra=up1)]); show("buy only above the 50-day average", [A(), L(extra=up5)])
    print("-- calm stocks: skip the wildest"); vp = pd.DataFrame(np.where(el, P["vol"], np.nan)).rank(axis=1, pct=True).values
    for c_ in (.8, .6, .5): show(f"only the calmest {c_:.0%} of stocks", [A(), L(extra=vp <= c_)])
