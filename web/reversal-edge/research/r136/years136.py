"""Round 136, for the page: the promises of the final version year by year (all judged times and percentages, busy list), so that the worst single year can stand beside a promise.
Nothing is chosen here. R131_OPEN=1 python3 years136.py old|new   -> <root>/years_<old|new>.json"""
import os, sys, json, time, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", ".")]
import record136 as R; from second136 import promises
GR = ((.5, .7), (.7, .8), (.8, .9), (.9, .95), (.95, .98), (.98, 1.01))

def main(kind):
    t0 = time.time(); B = R.restored(kind); D = B.D; yrs = range(1994, 2005) if kind == "old" else range(2008, 2027); rows = np.flatnonzero(D.busy & np.isin(D.year, yrs)); C, Q, Y = promises(B, rows, (5, 10, 21, 42), (.05, .10, .15, .20), R.K, R.LST); yr = D.year[rows]; O = {}
    print(f"{time.time()-t0:.0f} s", flush=True)
    for s in "du":
        k = [i for i, c in enumerate(C) if c[2] == s]; q, y = Q[:, k], Y[:, k]
        for u in yrs: g = yr == u; a, b = 1 - q[g], y[g]; f = np.isfinite(a) & np.isfinite(b); O[f"{s}|{u}"] = [[int((f & (a >= l) & (a < h)).sum()), round(100 * float(a[f & (a >= l) & (a < h)].mean()), 1), round(100 * float(1 - b[f & (a >= l) & (a < h)].mean()), 1)] for l, h in GR]
    json.dump(O, open(f"{R.N.ROOT}/years_{kind}.json", "w")); print({k: v for k, v in O.items() if k[-4:] in ("2020", "2022", "2000", "2002")}, f"{time.time()-t0:.0f} s")

if __name__ == "__main__": main(sys.argv[1])
