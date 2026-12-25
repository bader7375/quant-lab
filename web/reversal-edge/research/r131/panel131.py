"""Round 131, step 0: every US share on the disk (lists of rounds 107 and 111, cleaned as in round 111) as tables sessions x shares.
Nothing after 2019-12-31 is read unless R131_OPEN=1 (set only by the registered exam). 1962-1969 stays closed.
python3 panel131.py            -> <work>/../r131/<design|open>/{o,h,l,c,v,val,big}.npy + axes.json"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.environ["RE_WORK"].rstrip("/"); TOP = os.path.dirname(WORK); ROOT = os.path.join(TOP, "r131")
for p in ("../../fable", "../r111", "../r109", "../r108", "../r107", "../r106", "../edge26"): sys.path.insert(0, os.path.join(HERE, p))
OPEN = os.environ.get("R131_OPEN") == "1"; END = "2026-12-23" if OPEN else "2019-12-31"; END = min(END, os.environ.get("R131_END", END)); START = "1970-01-01"      # R131_END can only cut earlier (the cut-data test)
TAG = ("open" if OPEN else "design") if "R131_END" not in os.environ else "cut" + END.replace("-", ""); DIR = os.path.join(ROOT, TAG); KEYS = ("o", "h", "l", "c", "v", "val")


def one(a):
    import world111 as W1
    s, f = a; d = W1.read((s, f))[1].loc[START:END]
    if len(d) < 260: return None
    k, _ = W1.CL.fix(d); c = d.close * k; _, b = W1.ST2.jumps(c, clean=True); f0 = lambda x: x.where(x > 0)
    return s, d.index.values.astype("datetime64[D]"), np.array([(f0(d.open) * k).values, (f0(d.high) * k).values, (f0(d.low) * k).values, c.values, d.volume.values, (d.volume * d.close).values], "float32"), b.values


def build():
    import world111 as W1
    from concurrent.futures import ProcessPoolExecutor
    t0 = time.time(); a, b = W1.files(); F = sorted({**a, **b}.items()); os.makedirs(DIR, exist_ok=True)
    with ProcessPoolExecutor(4) as ex: R = [x for x in ex.map(one, F, chunksize=24) if x]
    idx = next(d for s, d, *_ in R if s == "IBM"); S = [r[0] for r in R]; T, N = len(idx), len(S); M = {k: np.full((T, N), np.nan, "float32") for k in KEYS}; B = np.zeros((T, N), bool)
    for j, (s, d, x, g) in enumerate(R):
        p = np.searchsorted(idx, d); ok = (p < T) & (idx[np.minimum(p, T - 1)] == d); p = p[ok]
        for q, k in enumerate(KEYS): M[k][p, j] = x[q][ok]
        B[p, j] = g[ok]
    c, o = M["c"], M["o"]; bad = ~(o > 0) | (np.abs(o / c - 1) >= .6); M["o"] = np.where(bad, np.nan, o).astype("float32"); oc = np.where(bad, c, o); M["h"] = np.fmax(M["h"], np.fmax(oc, c)); M["l"] = np.fmin(M["l"], np.fmin(oc, c))
    for k in KEYS: np.save(f"{DIR}/{k}.npy", M[k])
    np.save(f"{DIR}/big.npy", B); json.dump(dict(dates=[str(x) for x in idx], cols=S), open(f"{DIR}/axes.json", "w")); print(TAG, f"{T} sessions {idx[0]} to {idx[-1]}, {N} shares, {time.time()-t0:.0f} s")


def load(*keys, d=None):
    d = d or DIR; ax = json.load(open(f"{d}/axes.json")); return pd.DatetimeIndex(ax["dates"]), ax["cols"], {k: np.load(f"{d}/{k}.npy", mmap_mode="r") for k in (keys or KEYS)}


if __name__ == "__main__": build()
