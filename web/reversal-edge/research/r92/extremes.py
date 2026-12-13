"""Round 92 check: the biggest winning and losing trades of the three rules in 2004-2012, with the raw closes around them, so a data
error (an unadjusted event, a bad print) would show. Usage: python3 extremes.py"""
import os, sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0], "none"]
exec(open(os.path.join(HERE, "r92.py")).read().split('if MODE == "main":')[0])          # the rules and helpers, without running anything
B, P = library_book(); D = LB.prices().set_index(["symbol", "date"]).sort_index()
for rn, r in RULES.items():
    eq, tk, _ = run(B, r, "2004-01-01"); tk = tk[tk.xo < B.T].copy()
    tk["net"] = [B.Of[o, j] / B.Of[e, j] - 1 - .004 for e, o, j in zip(tk.d1, tk.xo, tk.j)]; tk["stock"] = B.cols[tk.j.values]
    tk["buy"] = B.dates[tk.d1.values].date; tk["sell"] = B.dates[tk.xo.values].date; tk["pnl"] = tk.net * tk.w        # share of the account (at the buy)
    print(f"\n== {rn}: {len(tk)} trades; best and worst five")
    for _, t in pd.concat([tk.nlargest(5, "net"), tk.nsmallest(5, "net")]).iterrows():
        s = t.stock.split("~")[0]; x = D.loc[s].loc[str(t.buy):str(t.sell)]
        mv = np.log(x.close).diff().abs().max()
        print(f"{t.stock:7s} bought {t.buy} at {B.Of[t.d1, t.j]:.2f}, sold {t.sell} at {B.Of[t.xo, t.j]:.2f}: {100 * t.net:+.1f}% (account {100 * t.pnl:+.2f}%) | "
              f"{len(x)} sessions in the file, biggest one-day move {100 * np.expm1(mv):.1f}%, closes min {x.close.min():.2f} max {x.close.max():.2f}")

# Added after seeing the results (a description, not a pass rule): how much of 2004-12 rests on the five best trades?
print("\n== 2004-12 growth a year with the five best (or five worst) trades taken out, everything else unchanged")
for rn, r in RULES.items():
    eq, tk, _ = run(B, r, "2004-01-01"); done = tk[tk.xo < B.T].copy(); done["net"] = [B.Of[o, j] / B.Of[e, j] - 1 for e, o, j in zip(done.d1, done.xo, done.j)]
    out = {}
    for nm, drop in (("all trades", []), ("without the 5 best", list(done.nlargest(5, "net").index)), ("without the 5 worst", list(done.nsmallest(5, "net").index)),
                     ("without the 10 best", list(done.nlargest(10, "net").index))):
        e2 = B.account(tk.drop(index=drop).assign(taken=True), side=.002, cash=False); out[nm] = perf(e2, "2004-01-01", "2012-12-31")
    print(f"{rn:18s} " + " | ".join(f"{k} {100 * v['cagr']:+.1f}% / {100 * v['dd']:.1f}%" for k, v in out.items()))

# The same description for 2013-26 (the live Saudi panel, price-only), for a fair comparison
if os.environ.get("RE_WORK"):
    import saudi
    BY, _ = saudi.load(); print("\n== 2013-26 (Yahoo, price-only) growth a year with the five best (or five worst) trades taken out")
    for rn, r in RULES.items():
        eq, tk, _ = run(BY, r, "2013-01-01"); done = tk[tk.xo < BY.T].copy(); done["net"] = [BY.Of[o, j] / BY.Of[e, j] - 1 for e, o, j in zip(done.d1, done.xo, done.j)]
        out = {}
        for nm, drop in (("all trades", []), ("without the 5 best", list(done.nlargest(5, "net").index)), ("without the 5 worst", list(done.nsmallest(5, "net").index)),
                         ("without the 10 best", list(done.nlargest(10, "net").index))):
            e2 = BY.account(tk.drop(index=drop).assign(taken=True), side=.002, cash=False); out[nm] = perf(e2, "2013-01-01", "2026-12-31")
        print(f"{rn:18s} " + " | ".join(f"{k} {100 * v['cagr']:+.1f}% / {100 * v['dd']:.1f}%" for k, v in out.items()))
