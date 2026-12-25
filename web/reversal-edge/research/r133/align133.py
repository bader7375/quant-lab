"""Round 133, a check of the input (not of a result): do the report sessions still sit on the days of the big moves, year by year? Average size of the move (in the share's usual swings) around results announcements.
python3 align133.py        (R131_OPEN=1 for the years after 2019)"""
import os, sys, pickle, numpy as np, pandas as pd; HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", "../r132")]
import panel131 as P, facts133 as W, filings132 as R
dates, cols, M = P.load("c"); f = int(np.searchsorted(dates.values, np.datetime64("2004-06-01"))); c = np.asarray(M["c"][f:], "float64"); dt = dates[f:]; T = len(dt); r = np.diff(np.log(c), axis=0, prepend=np.nan); s = pd.DataFrame(np.clip(np.abs(r), 0, .3)).rolling(60, min_periods=40).median().shift(3).values; q = np.abs(r) / s; C = R.mine(); D = pickle.load(open(f"{P.TOP}/r133/reports.pkl", "rb")); H = {}; n = {}; share = {}
for j, k in enumerate(cols):
    x = D.get(C.get(k))
    if x is None: continue
    e = W.sessions(dt, x[0]); g = (e > 65) & (e < T - 4) & x[2]
    for o in range(-3, 4):
        v = q[e[g] + o, j]; y = dt.year.values[e[g]]
        for a in np.unique(y): z = v[y == a]; z = z[np.isfinite(z)]; H[a, o] = H.get((a, o), 0.) + np.minimum(z, 20).sum(); n[a, o] = n.get((a, o), 0) + len(z)
    h = x[0][x[2]]; ny = pd.DatetimeIndex(h).tz_localize("UTC").tz_convert("America/New_York"); 
    for a, m in zip(ny.year, ny.hour * 60 + ny.minute): b = share.setdefault(a, [0, 0, 0]); b[0 if m < 570 else 1 if m < 960 else 2] += 1
print("size of the move, in usual swings, by session around the results (0 = the session whose close comes first after the arrival)\nyear   " + "".join(f"{o:+7d}" for o in range(-3, 4)) + "   results   arrived before the open / during the session / after the close")
for a in sorted({k[0] for k in H}): b = share.get(a, [0, 0, 0]); print(a, "  " + "".join(f"{H[a, o]/max(n[a, o], 1):7.2f}" for o in range(-3, 4)) + f"   {n[a, 0]:6d}    " + " / ".join(f"{100*x/max(sum(b), 1):.0f}%" for x in b))
