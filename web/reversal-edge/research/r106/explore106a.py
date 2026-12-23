"""Exploration A (design years only, library, price only, all stocks): what improves the round 104 trend book in every one of four periods?"""
import numpy as np, pandas as pd
import prep106 as PR, sim106 as S
P = PR.library_prep(); el, Cl, ma, hi, vol, wx, d = P["elig"], P["Cl"], P["ma"], P["hi"], P["vol"], P["wx"], P["dates"]
ns = wx < 2; storm = ~ns[:, None]; lowvol = -np.where(np.isfinite(vol), vol, np.inf); up = Cl > ma[200]
ER = [("04-08", "2004-01-01", "2008-12-31"), ("09-12", "2009-01-01", "2012-12-31"), ("13-16", "2013-01-01", "2016-12-31"), ("17-19", "2017-01-01", "2019-12-31")]
go = lambda **k: S.simulate(P, start="2003-06-01", **k)
br = lambda n: el & (Cl >= hi[n]) & up & np.isfinite(hi[n])
def show(lab, r): print(S.line(lab, *r, d, ER), flush=True)
mk = pd.Series(np.where(np.isfinite(P["idx"].values), P["idx"].values, np.nan), index=d)
print(S.line("equal-weight market", mk, None, None, d, ER))
base = dict(cand=br(120), rank=lowvol, exit_mask=(Cl < ma[100]) | storm, regime=ns); show("BASE r104: 120 high, <MA100, storm out", go(**base))
print("-- no handoff, other handoffs")
show("no handoff", go(cand=br(120), rank=lowvol, exit_mask=(Cl < ma[100])))
show("deep only", go(cand=br(120), rank=lowvol, exit_mask=(Cl < ma[100]) | (wx >= 3)[:, None], regime=wx < 3))
iu = P["idx_up"]; show("index>200: no buys below", go(cand=br(120), rank=lowvol, exit_mask=(Cl < ma[100]) | storm, regime=ns & iu))
show("index>200: sell all below", go(cand=br(120), rank=lowvol, exit_mask=(Cl < ma[100]) | storm | ~iu[:, None], regime=ns & iu))
print("-- failed starts: sold after n sessions if below the buy price")
for n in (3, 5, 10, 15, 20, 30): show(f"fail {n}", go(**base, fail_n=n))
print("-- sizes by volatility")
v = np.where(np.isfinite(vol), vol, np.nan)
for tgt in (.01, .0125, .015): show(f"size .05*{tgt}/vol, 2-8%", go(**base, size=np.clip(.05 * tgt / v, .02, .08)))
print("-- pick order"); rng = np.random.default_rng(1)
show("highest vol first", go(**{**base, "rank": -lowvol})); show("strongest 6m first", go(**{**base, "rank": P["X"]["m120"]}))
R = [go(**{**base, "rank": rng.random(Cl.shape)})[0] for _ in range(20)]
for lab, a, b in ER:
    q = [S.perf(x, a, b) for x in R]; print(f"   random order {lab}: growth {np.mean([p['g'] for p in q])*100:+.1f}% ({min(p['g'] for p in q)*100:+.1f}..{max(p['g'] for p in q)*100:+.1f}), fall {np.mean([p['dd'] for p in q])*100:.1f}%")
print("-- entry x exit grid (storm out)")
for n in (40, 60, 90, 120, 180, 250):
    for m in (50, 100, 150, 200): show(f"{n} high, <MA{m}", go(cand=br(n), rank=lowvol, exit_mask=(Cl < ma[m]) | storm, regime=ns))
