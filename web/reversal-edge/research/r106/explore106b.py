"""Exploration B (design years, library): one book of the ranker's leaders. What do the entry line, exit line, number of stocks, weather
handoff and trend filter do, in each of four periods? Score = percentile among liquid stocks."""
import sys, numpy as np, pandas as pd
import prep106 as PR, sim106 as S
P = PR.library_prep(sys.argv[1] if len(sys.argv) > 1 else "long"); el, Cl, ma, hi, vol, wx, d, pc = P["elig"], P["Cl"], P["ma"], P["hi"], P["vol"], P["wx"], P["dates"], P["pct"]
ns = wx < 2; storm = ~ns[:, None]; pcn = np.nan_to_num(pc, nan=-1.)
ER = [("04-08", "2004-01-01", "2008-12-31"), ("09-12", "2009-01-01", "2012-12-31"), ("13-16", "2013-01-01", "2016-12-31"), ("17-19", "2017-01-01", "2019-12-31")]
if len(sys.argv) > 1 and sys.argv[1] == "short": ER = ER[2:]
st = "2004-01-01" if len(ER) == 4 else "2013-01-01"; go = lambda **k: S.simulate(P, start=st, **k)
def show(lab, r): print(S.line(lab, *r, d, ER), flush=True)
def lead(ent, ext, slots, storm_out=True, up=None, per_day=3, **k):
    c = el & (pcn >= ent); x = (pcn < ext) & np.isfinite(Cl)
    if up is not None: c = c & up; x = x | (np.isfinite(Cl) & ~up)
    return go(cand=c, rank=pcn, exit_mask=x | storm if storm_out else x, regime=ns if storm_out else None, slots=slots, w=1 / slots, per_day=per_day, **k)
print("-- entry x exit line, 20 stocks of 5%, storm out")
for a in (.8, .9):
    for b in (.3, .5, .6, .7, .8): show(f"buy >= {a}, sell < {b}", lead(a, b, 20))
print("-- number of stocks (buy .9, sell .5)")
for n in (10, 15, 30): show(f"{n} stocks", lead(.9, .5, n))
print("-- weather (20 stocks, buy .9, sell .5)")
show("no handoff", lead(.9, .5, 20, storm_out=False))
print("-- only while the stock trends up")
u1 = Cl > ma[200]; u2 = (Cl > ma[100]) & (Cl > ma[200]); u3 = Cl > ma[100]
for lab, u in (("above 200 average", u1), ("above 100 and 200", u2), ("above 100", u3)): show(lab, lead(.9, .5, 20, up=u)); show(lab + ", buy .8 sell .4", lead(.8, .4, 20, up=u))
print("-- trend book with the ranker"); lowvol = -np.where(np.isfinite(vol), vol, np.inf)
b120 = el & (Cl >= hi[120]) & (Cl > ma[200]) & np.isfinite(hi[120]); base = dict(exit_mask=(Cl < ma[100]) | storm, regime=ns)
show("r104 base", go(cand=b120, rank=lowvol, **base)); show("r105: rank >= .5", go(cand=b120 & (pcn >= .5), rank=lowvol, **base)); show("rank >= .5, best rank first", go(cand=b120 & (pcn >= .5), rank=pcn, **base))
show("rank >= .7", go(cand=b120 & (pcn >= .7), rank=pcn, **base)); show("rank >= .5, sell also rank < .2", go(cand=b120 & (pcn >= .5), rank=pcn, exit_mask=(Cl < ma[100]) | storm | ((pcn < .2) & np.isfinite(Cl)), regime=ns))
