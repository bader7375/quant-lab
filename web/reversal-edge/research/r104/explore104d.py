"""Round 104 exploration, part 4, DESIGN YEARS ONLY (cut at 2019-12-31): (1) random entries with the same universe, exits and storm
handoff (does the new-high entry matter?); (2) the trend share that keeps each swing strategy's own worst fall (same risk, more growth)."""
import os, sys, pickle, numpy as np, pandas as pd
import r104data as D, trendsim as TS
from explore104 import sets, LIVE
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../r99"))
import r99
from explore104c import B, X, U, E, P, a0, BB, rk, storm, RULES, acct, END

paid = U["paid"]; C = X["C"]
print("# (1) random entries: on each day the rule buys k stocks, buy k random dividend payers instead (same exits, same handoff)")
for nm, (sig, kw) in RULES.items():
    eq, inv, tr = TS.simulate(B, X, sig & paid, rk, **kw, start=a0, force_exit=storm, regime=~storm)
    nb = np.bincount(tr.i.values, minlength=B.T)                                # buys per signal close in the rule's own book
    pool = paid & (C > X["sma100"]) & (C > X["sma200"])                          # payers in an uptrend (so the exit does not fire at once)
    rng = np.random.default_rng(1040); g = []; d = []
    for s in range(100):
        def pick(t, c_, k, nb=nb):
            m = min(nb[t], k, len(c_)); return list(rng.choice(c_, size=m, replace=False)) if m > 0 else []
        eqr, _, _ = TS.simulate(B, X, pool, rk, **kw, start=a0, force_exit=storm, regime=~storm, pick=pick)
        p = TS.perf(eqr, *P[0][1:]); g.append(p["g"]); d.append(p["dd"])
    p0 = TS.perf(eq, *P[0][1:]); g = np.array(g); d = np.array(d)
    print(f"  {nm:10s} rule {p0['g']:+.1%} DD {p0['dd']:.1%} | random median {np.median(g):+.1%} DD {np.median(d):.1%} | rule beats {np.mean(p0['g'] > g):.0%} of draws on growth, "
          f"{np.mean(p0['g'] / p0['dd'] > g / d):.0%} on ratio")

print("\n# (2) one account: the trend share that keeps the swing strategy's own 2013-19 worst fall")
SW = {k: r99.run(BB, r99.rule_of(k), start=a0)[0] for k in ("A", "bader", "swing3")}
sig, kw = RULES["B120 MA100"]; eqT, _, _ = TS.simulate(B, X, sig & paid, rk, **kw, start=a0, force_exit=storm, regime=~storm)
for k, mx in (("A", .75), ("bader", .75), ("swing3", .5)):
    own = TS.perf(SW[k], *P[0][1:]); print(f"  {r99.BASES[k]['name']}: alone {own['g']:+.1%} DD {own['dd']:.1%} ratio {own['ratio']:.2f}")
    for s in np.arange(.05, mx + .001, .05):
        q = TS.perf(acct((1, SW[k]), (s, eqT)), *P[0][1:]); h = [TS.perf(acct((1, SW[k]), (s, eqT)), a, b) for _, a, b in P[1:]]
        flag = " <= own fall" if q["dd"] <= own["dd"] + 1e-9 else ""
        print(f"    trend {s:.0%}: {q['g']:+.1%} DD {q['dd']:.1%} ratio {q['ratio']:.2f} | 13-16 {h[0]['g']:+.1%}/{h[0]['dd']:.1%} 17-19 {h[1]['g']:+.1%}/{h[1]['dd']:.1%}{flag}")
