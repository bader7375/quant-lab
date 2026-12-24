"""Round 107: wrong dividend and spin-off corrections in Yahoo's adjusted prices. A true one makes the adjusted move SMALLER than the raw move; a wrong one makes it bigger.
Prints days where the adjusted move is more than 8 points bigger than the raw one. Prices only: no rule, no result."""
import data107 as D, resid107 as R7, os, sys, glob, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
def one(f):
    d = pd.read_csv(f, index_col=0, parse_dates=True); d = d[~d.index.duplicated(keep="last")].sort_index(); d = d[(d.close > 0) & (d.adjclose > 0)]; a = d.adjclose.pct_change(); r = d.close.pct_change(); x = (a.abs() > r.abs() + .08) & (d.index >= "2003-06-01"); return os.path.basename(f)[:-4], [(str(t.date()), round(100 * r[t], 1), round(100 * a[t], 1)) for t in d.index[x]]
if __name__ == "__main__":
    G = {"us": os.path.join(D.ST, "us")}; G.update({m: os.path.join(D.ST, "new", m) for m in D.NEW}); G.update({os.path.basename(p): p for p in sorted(glob.glob(f"{R7.W}/*")) if os.path.isdir(p)})
    J = [(g, f) for g, p in G.items() for f in sorted(glob.glob(p + "/*.csv"))]
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(one, [f for _, f in J], chunksize=40))
    for g in G:
        x = [(s, v) for (gg, _), (s, v) in zip(J, R) if gg == g and v]; n = sum(len(v) for _, v in x); up = sum(1 for _, v in x for t in v if t[2] > 0); print(f"{g:12s} shares {sum(1 for gg, _ in J if gg == g):4d} | with a wrong correction {len(x):3d} | days {n:4d}, of them upward {up:4d} | " + "; ".join(f"{s} " + ",".join(f"{t[0]} raw{t[1]:+.0f} adj{t[2]:+.0f}" for t in v[:3]) + ("…" if len(v) > 3 else "") for s, v in x[:40]))
