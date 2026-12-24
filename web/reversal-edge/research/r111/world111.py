"""Round 111, step 3: the complete US list as a world for the frozen rule. My 956 files and the new ones together; only shares that were ever among the 200 most traded are loaded (the rest can never reach the 100).
python3 world111.py keep      -> <root>/keep111.json and counts (no rule, no result)"""
import os, sys; H = os.path.dirname(os.path.abspath(__file__))
for p in ("../r109", "../r108", "../r107", "../edge26"): sys.path.insert(0, os.path.join(H, p))
import data107 as D, strict107 as ST2, clean107 as CL, pool107 as P, numpy as np, pandas as pd, glob, json, pickle, re
from concurrent.futures import ProcessPoolExecutor
ROOT = D.ROOT; KEEP = os.path.join(ROOT, "keep111.json"); PICK = os.path.join(ROOT, "pick111.json"); END = "2026-12-23"; OLD, NEW = os.path.join(D.ST, "us"), os.path.join(D.ST, "us_more"); SECOND = D.DROP
NOT = {"ASA", "PPLI"}                       # a closed-end gold fund, and a double of MTCH's old history (check111.py, twins111.py); funds by name go too
PART = [("7", 2e5, "1970-01-01", "1979-12-31"), ("8", 1e6, "1970-01-01", "2003-12-31"), ("2", 20e6, "2002-01-01", END)]                       # the same money lines and first days as in rounds 108 and 109


def files():
    mine = {f[:-4]: os.path.join(OLD, f) for f in sorted(os.listdir(OLD)) if f[:-4] not in SECOND}; nm = json.load(open(PICK)); more = {f[:-4]: os.path.join(NEW, f) for f in sorted(os.listdir(NEW)) if f[:-4] not in mine and f[:-4] not in SECOND | NOT and not re.search(r"\bfunds?\b", nm.get(f[:-4], {}).get("name", "").lower())}; return mine, more
def read(a):
    s, f = a; d = CL.read(f).loc[:END]; return s, (d.loc[D.BAD[s]:] if s in D.BAD else d)
def val(a):
    s, d = read(a); return s, (d.volume * d.close).astype("float32")


def panel(minval, start, end, top=100, minage=250, wait=250, without=(), only=None):
    """round 108's panel (stress108.panel), line by line, for the complete list. without: symbols to leave out."""
    k0 = set(json.load(open(KEEP))); a, b = files(); F = [(s, f) for s, f in sorted({**a, **b}.items()) if s in k0 and s not in without and (only is None or s in only or s == "IBM")]; E = {}; B = {}
    for s, f in F:
        d = read((s, f))[1].loc[start:end]
        if len(d) < 60: continue
        k, _ = CL.fix(d); _, B[s] = ST2.jumps(d.close * k, clean=True); E[s] = pd.DataFrame(dict(o=d.open * k, h=d.high * k, l=d.low * k, c=d.close * k, v=d.volume, val=d.volume * d.close))
    idx = E["IBM"].index; al = lambda q: pd.DataFrame({s: E[s][q] for s in E}).reindex(idx).astype("float32" if q in "hlv" else float); C, O, H_, Lo, V, X = (al(q) for q in ("c", "o", "h", "l", "v", "val")); O = O.where((O > 0) & ((O / C - 1).abs() < .6), C)
    med = X.fillna(0).rolling(60, min_periods=40).median(); el = C.notna() & (C.notna().cumsum() >= minage) & (med >= minval) & (V > 0) & ~(pd.DataFrame(B).reindex(idx, fill_value=False).fillna(False).astype(float).rolling(wait, min_periods=1).max() > 0)
    if only is not None and "IBM" not in only: el["IBM"] = False
    if top: el = el & (med.where(el).rank(axis=1, ascending=False) <= top)
    return P.readings(C, O, pd.DataFrame(np.fmax(H_, np.fmax(O, C)), idx, C.columns), pd.DataFrame(np.fmin(Lo.where(Lo > 0), np.fmin(O, C)), idx, C.columns), V, el)


def join(a, b, cut="2003-06-01"):
    """guard108.long_us: the old files with the $1m line up to May 2003, then the $20m line."""
    cut = pd.Timestamp(cut); o = {}; day = pd.Timedelta(days=1)
    for k in a: o[k] = pd.concat([a[k].loc[:cut - day], b[k].loc[cut:]]) if a[k].ndim == 1 else pd.concat([a[k].loc[:cut - day], b[k].loc[cut:]]).reindex(columns=sorted(set(a[k].columns) | set(b[k].columns)))
    for k in ("el", "up"): o[k] = o[k].fillna(False).astype(bool)
    return o


def long(tag="all", **kw):
    """the world 1980-2026 (next close before June 2003, next open after), and 1972-79; kept in a file per variant."""
    f = os.path.join(ROOT, f"long111_{tag}.pkl")
    if os.path.exists(f): X8, X7 = pickle.load(open(f, "rb"))
    else:
        q = {t: panel(m, a, b, **kw) for t, m, a, b in PART}; X8, X7 = join(q["8"], q["2"]), q["7"]; pickle.dump((X8, X7), open(f, "wb"), protocol=4)
    W = P.World(["us"], {"us": X8}, start="1978-01-01"); i = int(np.searchsorted(W.dates.values, np.datetime64("2003-06-01"))); W.pan["Of"][:i] = W.pan["Cf"][:i]; W7 = P.World(["us"], {"us": X7}, start="1971-01-01"); W7.pan["Of"] = W7.pan["Cf"]; return W, W7


def pearl(n): return np.full((n, 1), 9.)


if __name__ == "__main__":
    a, b = files(); idx = read(("IBM", a["IBM"]))[1].loc["1970-01-01":].index
    with ProcessPoolExecutor(4) as ex: X = dict(ex.map(val, list({**a, **b}.items()), chunksize=40))
    keep = set(); hits = {}; S = sorted(X); M = np.full((len(idx), len(S)), 0, "float32")
    for j, s in enumerate(S): M[:, j] = X[s].reindex(idx).fillna(0).values
    med = pd.DataFrame(M, idx, S).rolling(60, min_periods=40).median(); r = med.rank(axis=1, ascending=False); r = r.where(med > 0); lo = r.min(); keep = sorted(lo.index[lo <= 200]); json.dump(keep, open(KEEP, "w"))
    print(f"files: {len(a)} mine, {len(b)} new; ever among the 200 most traded since 1970: {len(keep)}, of them new {sum(s in b for s in keep)}")
    for y in range(1972, 2027, 3): q = r.loc[f"{y}-07-01":].iloc[0]; t = q.index[q <= 100]; print(f"  July {y}: the 100 most traded hold {sum(s in b for s in t):3d} new shares" + (": " + " ".join(sorted((s for s in t if s in b), key=lambda s: q[s])[:14]) if any(s in b for s in t) else ""))
    q = r.iloc[-1]; t = q.index[q <= 100]; print(f"  {idx[-1].date()}: {sum(s in b for s in t)} new shares: " + " ".join(sorted((s for s in t if s in b), key=lambda s: q[s])))
