"""Round 92 description: year by year account change of the three rules and the basket, 2004-2012, and when the worst drawdown happened."""
import os, sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0], "none"]
exec(open(os.path.join(HERE, "r92.py")).read().split('if MODE == "main":')[0])
B, P = library_book(); cur = {rn: run(B, r, "2004-01-01")[0] for rn, r in RULES.items()}; cur["basket"] = basket(B)
Y = pd.DataFrame({k: (v.loc["2003-12-31":"2012-12-31"].groupby(v.loc["2003-12-31":"2012-12-31"].index.year).last().pct_change().dropna()) for k, v in cur.items()})
print((100 * Y).round(1).to_string())
for k, v in cur.items():
    x = v.loc["2004-01-01":"2012-12-31"]; dd = x / x.cummax() - 1; t = dd.idxmin(); p = x.loc[:t].idxmax()
    print(f"{k:18s} worst drawdown {100 * dd.min():.1f}% from {p.date()} to {t.date()}")
