"""Round 105, information after the judged run (nothing here is judged): the ranker version next to the swing strategies in one
account, its worst falls, year by year, and per-trade numbers."""
import os, sys, pickle, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r104")); sys.path.insert(0, os.path.join(HERE, "../r99"))
import r104data as D, trendsim as TS, r99
from r104 import pair
from r105 import book, PER
B, X = D.live(); S = pickle.load(open(D.SNAP, "rb")); BB = r99.saudi_book(S)
EQ0, _, TR0 = book(B, X, None); EQ1, _, TR1 = book(B, X, .50)
SW = {k: r99.run(BB, r99.rule_of(k), start="2013-01-01")[0] for k in ("A", "swing3")}
print("# one account: growth a year / worst fall / ratio")
for k, sc in (("A", .10), ("A", .25), ("A", .75), ("swing3", .5)):
    for nm, eq in (("trend book", EQ0), ("trend book + ranker 50%+", EQ1)):
        e = pair(SW[k], eq, sc); print(f"  {r99.BASES[k]['name']:13s} + {nm:26s} at {sc:.0%}: " + " | ".join(f"{p} {TS.perf(e, a, b)['g']:+.1%} / {TS.perf(e, a, b)['dd']:.1%} / {TS.perf(e, a, b)['ratio']:.2f}" for p, a, b in PER))
print("\n# worst falls, ranker version:", TS.episodes(EQ1, "2013-01-01", "2026-12-31", 4))
x = EQ1.dropna(); print(f"  now {x.iloc[-1] / x.cummax().iloc[-1] - 1:.1%} below its high of {x.idxmax().date()}")
yy = lambda eq: (lambda y: (y / y.shift() - 1).dropna())(pd.concat([pd.Series([eq.loc['2013':].dropna().iloc[0]], index=[2012]), eq.loc['2013':].dropna().groupby(eq.loc['2013':].dropna().index.year).last()]))
print("\n# year by year (%):"); print((pd.DataFrame({"trend book": yy(EQ0), "+ ranker 50%+": yy(EQ1)}) * 100).round(1).T.to_string())
for nm, tr in (("no filter", TR0), ("ranker 50%+", TR1)):
    for p, a, b in PER[1:3]:
        q = TS.tstats(tr, B, a, b); print(f"  {p} per trade, {nm}: {q['n']} trades, {q['win']:.0%} won, average {q['avg']:+.1%}, held {q['held']:.0f}")
