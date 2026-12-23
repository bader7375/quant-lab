"""Exploration C (design years, library, long-history ranker): the leaders book made usable. Which score horizon, how often to decide, how many
stocks, what to do in storms, which sizes. Four periods; nothing after 2019 is read."""
import sys, numpy as np, pandas as pd
import prep106 as PR, sim106 as S
P = PR.library_prep(); d = P["dates"]; el, Cl, ma, vol, wx = P["elig"], P["Cl"], P["ma"], P["vol"], P["wx"]; fin = np.isfinite(Cl)
R = pd.read_parquet(f"{PR.OUT}/rank_long.parquet")
Q = {k: np.nan_to_num(PR.add_rank(P, R, col=k), nan=-1.) for k in ("p5", "p10", "p20", "p60", "pred")}
wk = d.to_period("W-THU") if d[-1].dayofweek != 4 else d.to_period("W-THU"); last = np.r_[wk[1:] != wk[:-1], True]           # last session of each Sunday-Thursday week (before mid-2013 Saturday-Wednesday)
wk2 = np.where(d < pd.Timestamp("2013-06-29"), pd.PeriodIndex(d, freq="W-WED").astype(str), pd.PeriodIndex(d, freq="W-THU").astype(str)); last = np.r_[wk2[1:] != wk2[:-1], True]
mon = np.r_[d.month[1:] != d.month[:-1], True]
ER = [("04-08", "2004-01-01", "2008-12-31"), ("09-12", "2009-01-01", "2012-12-31"), ("13-16", "2013-01-01", "2016-12-31"), ("17-19", "2017-01-01", "2019-12-31")]
def show(lab, r): print(S.line(lab, *r, d, ER), flush=True)
def lead(q, ent, ext, slots, per_day=None, when=None, out=None, w=None, size=None, rank=None, **k):
    """when: decision days; out: days with everything sold (and no buys)."""
    when = np.ones(len(d), bool) if when is None else when; out = np.zeros(len(d), bool) if out is None else out
    c = el & (q >= ent) & when[:, None]; x = ((q < ext) & fin & when[:, None]) | out[:, None]
    return S.simulate(P, start="2004-01-01", cand=c, rank=q if rank is None else rank, exit_mask=x, regime=~out, slots=slots, w=w or 1 / slots, per_day=per_day or slots, size=size, **k)
storm, deep = wx >= 2, wx >= 3
if __name__ == "__main__":
    print("-- score horizon (15 stocks, buy .9, sell .5, storm out): daily, then weekly decisions")
    for nm in Q: show(f"{nm} daily", lead(Q[nm], .9, .5, 15, out=storm)); show(f"{nm} weekly", lead(Q[nm], .9, .5, 15, out=storm, when=last))
    A = Q["pred"]
    print("-- weekly decisions: bands"); 
    for a, b in ((.9, .3), (.9, .5), (.9, .7), (.85, .4), (.8, .3), (.8, .5)): show(f"weekly buy {a} sell {b}", lead(A, a, b, 15, out=storm, when=last))
    print("-- monthly decisions"); show("monthly buy .9 sell .5", lead(A, .9, .5, 15, out=storm, when=mon)); show("monthly p60", lead(Q["p60"], .9, .5, 15, out=storm, when=mon))
    print("-- number of stocks, weekly")
    for n in (8, 10, 12, 20): show(f"{n} stocks weekly", lead(A, .9, .5, n, out=storm, when=last))
    print("-- weather, weekly, 15 stocks")
    show("no handoff", lead(A, .9, .5, 15, when=last)); show("deep storm out only", lead(A, .9, .5, 15, out=deep, when=last))
    ix = P["idx"].values; m200 = pd.Series(ix).rolling(200, min_periods=160).mean().values; m100 = pd.Series(ix).rolling(100, min_periods=80).mean().values
    show("storm AND index < 200 avg out", lead(A, .9, .5, 15, out=storm & (ix < m200), when=last)); show("index < 200 avg out", lead(A, .9, .5, 15, out=ix < m200, when=last))
    show("storm out checked weekly", lead(A, .9, .5, 15, out=storm & last, when=last))
    print("-- sizes: smaller for wild stocks, weekly, storm out")
    v = np.where(np.isfinite(vol), vol, np.nan)
    for tgt in (.012, .016): show(f"1/15 x {tgt}/vol, max 1/10", lead(A, .9, .5, 15, out=storm, when=last, size=np.clip(tgt / v, .3, 1.5) / 15))
