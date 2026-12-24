"""Round 107: every one-day move above 60% in the foreign price files after the dividend repair, since 2003-06 (prices only: no rule, no result). A share must have at least 250 sessions before it to matter."""
import data107 as D, clean107 as CL, resid107 as R7, os, glob, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
def one(a):
    g, f = a; d = CL.read(f); k, _ = CL.fix(d); a_ = d.close * k; r = np.log(a_).diff(); x = np.flatnonzero((r.abs() > np.log(1.6)).values & (d.index >= "2003-06-01")); o = []
    for i in x:
        if i < 250: continue
        n = r.iloc[i + 1:i + 6].sum(); gap = (d.index[i] - d.index[i - 1]).days; o.append((g, os.path.basename(f)[:-4], str(d.index[i].date()), round(float(np.exp(r.iloc[i])), 3), round(float(np.exp(n)), 2), gap, int(d.volume.iloc[i] or 0), int(d.volume.iloc[max(0, i - 20):i].median() or 0), round(float(d.close.iloc[i - 1]), 3), round(float(d.open.iloc[i]), 3), round(float(d.close.iloc[i]), 3)))
    return o
if __name__ == "__main__":
    G = {m: os.path.join(D.ST, "new", m) for m in D.NEW}; G.update({os.path.basename(p): p for p in sorted(glob.glob(f"{R7.W}/*")) if os.path.isdir(p)}); J = [(g, f) for g, p in G.items() for f in sorted(glob.glob(p + "/*.csv"))]
    with ProcessPoolExecutor(4) as ex: R = [z for y in ex.map(one, J, chunksize=40) for z in y]
    print(len(J), "files;", len(R), "one-day moves above 60% | market share day: x today / x over the next 5 days, days since the last price, volume (usual), last close -> open, close")
    for z in R: print(f"{z[0]:11s} {z[1]:14s} {z[2]}: x{z[3]:g} / x{z[4]:g}, {z[5]}d, vol {z[6]} ({z[7]}), {z[8]:g} -> {z[9]:g}, {z[10]:g}")
