"""Round 104, information after the judged run (nothing here is judged): worst-fall episodes, year by year for the pairs, what the
storm handoff did in each period, the loss check's effect, and what the pick holds at the last close."""
import os, sys, json, pickle, numpy as np, pandas as pd
import r104data as D, trendsim as TS
from r104 import run, universe, entries, CONF, START, pair
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../r99"))
import r99
episodes = TS.episodes

B, X = D.live(); S = pickle.load(open(D.SNAP, "rb")); BB = r99.saudi_book(S)
EQ, INV, TR = run(B, X, "B120/MA100", None); EQn, _, TRn = run(B, X, "B120/MA100", None, handoff=None)
SW = {k: r99.run(BB, r99.rule_of(k), start=START)[0] for k in ("A", "bader", "swing3")}
print("# worst falls, 2013-26")
print("  trend book:          ", episodes(EQ, START, "2026-12-31", 4))
print("  trend, no handoff:   ", episodes(EQn, START, "2026-12-31", 3))
print("  Strategy A:          ", episodes(SW["A"], START, "2026-12-31", 3))
print("  A + trend at 75%:    ", episodes(pair(SW["A"], EQ, .75), START, "2026-12-31", 3))
print("  Swing 3 + trend 50%: ", episodes(pair(SW["swing3"], EQ, .5), START, "2026-12-31", 3))
x = EQ.dropna(); print(f"  trend book now: {x.iloc[-1] / x.cummax().iloc[-1] - 1:.1%} below its high of {x.idxmax().date()}")

print("\n# year by year (growth of the account)")
yy = lambda eq: (lambda y: (y / y.shift() - 1).dropna())(pd.concat([pd.Series([eq.loc[START:].dropna().iloc[0]], index=[2012]), eq.loc[START:].dropna().groupby(eq.loc[START:].dropna().index.year).last()]))
T = pd.DataFrame({"trend book": yy(EQ), "trend, all stocks": yy(run(B, X, "B120/MA100", None, uni="all")[0]), "Strategy A": yy(SW["A"]),
                  "A + trend 75%": yy(pair(SW["A"], EQ, .75)), "Swing 3 a day": yy(SW["swing3"]), "Swing 3 + trend 50%": yy(pair(SW["swing3"], EQ, .5)),
                  "equal-weight market": yy(pd.Series(X["idx"], index=B.dates).ffill())})
print((T * 100).round(1).to_string())

print("\n# the storm handoff: sales forced by the weather, and growth / worst fall with and without it")
fx = X["wx"] >= 2; starts = np.where(fx & ~np.r_[False, fx[:-1]])[0]; s0 = np.searchsorted(B.dates, pd.Timestamp(START))
starts = starts[starts >= s0]
held = TR.copy(); n_forced = 0
for p, a, b in CONF[:4]:
    pa, pn = TS.perf(EQ, a, b), TS.perf(EQn, a, b)
    k = sum((B.dates[i] >= pd.Timestamp(a)) & (B.dates[i] <= pd.Timestamp(b)) for i in starts)
    print(f"  {p}: storms began {k} times | with handoff {pa['g']:+.1%} / {pa['dd']:.1%} | without {pn['g']:+.1%} / {pn['dd']:.1%}")

print("\n# the loss check (live rule, accounts FY2022+): signals it removed")
sig = entries(X)["B120"] & universe(B, X, "all") & X["paid"]
rm = sig & X["loss"]; print(f"  payer signals 2023-26: {int(sig[np.searchsorted(B.dates, pd.Timestamp('2023-01-01')):].sum())}, removed as loss-making: {int(rm.sum())}")

print("\n# what the trend book holds at the last close", B.dates[-1].date(), "(a replay since 2013, not an account)")
op = TR[TR.xo.isna()]; t = B.T - 1
for r in op.itertuples():
    print(f"  {B.cols[r.j]}: bought {B.dates[r.d1].date()} at {r.entry:.2f}, close {B.Cf[t, r.j]:.2f} ({r.net:+.1%} after costs), "
          f"100-session average {X['sma100'][t, r.j]:.2f}")
print(f"  weather at the last close: {['calm', 'clouds', 'storm', 'deep'][int(X['wx'][t])]}; market momentum {X['ms'][t]:+.2f}")
c = np.where(entries(X)["B120"][t] & universe(B, X, "paid"))[0]
print(f"  signals at the last close (buy at the next open if slots allow): {[B.cols[j] for j in c]}")

print("\n# trend share next to each swing strategy (information): growth a year / worst fall / ratio")
for k in ("A", "swing3"):
    for sc in (0, .1, .25, .5, .75):
        e = pair(SW[k], EQ, sc); s_ = " | ".join(f"{p} {TS.perf(e, a, b)['g']:+.1%} / {TS.perf(e, a, b)['dd']:.1%} / {TS.perf(e, a, b)['ratio']:.2f}" for p, a, b in CONF[:4])
        print(f"  {r99.BASES[k]['name']:14s} + trend {sc:4.0%}: {s_}")
    own = SW[k]
    for p, a, b in CONF[1:3]:
        o = TS.perf(own, a, b); kx = TS.perf(pair(SW[k], EQ, .75 if k == "A" else .5), a, b)
        print(f"    {p}: {r99.BASES[k]['name']} made bigger to the pair's fall ({kx['dd']:.1%}) would grow about {o['g'] * kx['dd'] / o['dd']:+.1%} a year; the pair grows {kx['g']:+.1%}")
