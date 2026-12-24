"""Round 107 (design years only): how much are the foreign lists flattered? The list's own average (equal weights, rebalanced daily) against the market's index (Yahoo, price only)."""
import lib107 as M, two107 as T, numpy as np, pandas as pd, os
IX = dict(australia="^AXJO", brazil="^BVSP", canada="^GSPTSE", china="000001.SS", egypt="^CASE30", france="^FCHI", germany="^GDAXI", hongkong="^HSI", india="^NSEI", indonesia="^JKSE", japan="^N225", korea="^KS11", malaysia="^KLSE", mexico="^MXX", switzerland="^SSMI", taiwan="^TWII", thailand="^SET.BK", turkey="XU100.IS", uk="^FTSE")
R = pd.read_pickle(os.path.join(os.path.dirname(M.DATA), "two.pkl")); g = {}
for a, b, m in R:
    if a not in IX: continue
    f = os.path.join(M.DATA, "index", IX[a].replace("^", "") + ".csv")
    if not os.path.exists(f): print("no index file", a); continue
    x = pd.read_csv(f, index_col=0, parse_dates=True).close.loc["2004":M.CUT]; x = x[x > 0]
    if len(x) < 500: print("short index history", a, len(x)); continue
    r = np.log(x).diff(); r = r[r.abs() < .25]; y0 = x.index[0]; ml = m.loc[y0:M.CUT]; yrs = len(ml) / 250
    g[a] = (ml.sum() / yrs, r.sum() / (len(r) / 250), len(r) / 250)
G = pd.DataFrame(g, index=["list", "index", "years"]).T; G["gap"] = G.list - G["index"]; print((100 * G[["list", "index", "gap"]]).round(1).assign(years=G.years.round(0)).to_string()); print("average gap a year:", round(100 * G.gap.mean(), 1), "% (dividends of about 3% a year are in the list's prices and not in the index)")
