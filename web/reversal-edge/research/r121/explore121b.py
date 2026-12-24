"""Round 121, design years only: the grid of two dials (mean of the five weekdays), and whether the opening prices of the files can be trusted."""
import explore121 as E1, judge121 as J, lib121 as L, numpy as np, pandas as pd, sys
print("\n=== the two dials, mean of five weekdays (rows: score averaged over 0/5/10/20 sessions; columns: sell below 50/40/30/20%)")
for sm in (0, 5, 10, 20):
    for se in (.5, .4, .3, .2): E1.show(f"average {sm}, sell below {100*se:.0f}%", days=True, smooth=sm, sell=se)
print("\n=== the opening price: how often is it exactly yesterday's close, exactly today's close (eligible days since 2013)")
for mk in L.MK:
    P = E1.Q["P"][mk]; el = P["el"].values & (P["C"].index >= "2013-01-01")[:, None]; O, C = P["O"].values, P["C"].ffill(); p = C.shift().values; c = P["C"].values; print(f"  {mk}: open = yesterday's close {100*np.mean((np.abs(O/p-1) < 1e-6)[el]):.0f}%, open = close {100*np.mean((np.abs(O/c-1) < 1e-6)[el]):.0f}%, middle size of the opening gap {100*np.nanmedian(np.abs(O/p-1)[el]):.2f}%")
keep = {mk: E1.Bk[mk].Of.copy() for mk in L.MK}
for nm, f in (("trades at the next close instead of the next open", lambda B, P: B.Cf), ("trades at the middle of the next day's high, low and close", lambda B, P: ((P["H"] + P["L"] + P["C"]) / 3).ffill().values)):
    for mk in L.MK: E1.Bk[mk].Of = f(E1.Bk[mk], E1.Q["P"][mk])
    for a in (dict(sell=.5), dict(sell=.3), dict(sell=.3, smooth=10)): E1.show(f"{nm} {a}", days=True, **a)
for mk in L.MK: E1.Bk[mk].Of = keep[mk]
print("\n=== stress of three forms, mean of five weekdays")
for a in (dict(sell=.5), dict(sell=.3), dict(sell=.3, smooth=10)):
    E1.show(f"{a} costs 1.2%", days=True, side=.006, **a); E1.show(f"{a} a day late", days=True, late=1, **a); E1.show(f"{a} costs 0.4%", days=True, side=.002, **a)
for sl, w in ((6, .125), (8, .09375), (15, .05), (20, .0375)): E1.show(f"sell below 30%, {sl} places of {100*w:.1f}%", days=True, sell=.3, slots=sl, w=w)
for b in (.8, .85, .95): E1.show(f"sell below 30%, buy from {100*b:.0f}%", days=True, sell=.3, buy=b)
