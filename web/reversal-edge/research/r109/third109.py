"""Round 109, after the exam: how much hangs on WHICH companies are in the list? (opened US data; nothing is chosen from this)
The list was written from memory in 2026. Here companies are taken away, the 100 most traded are chosen again from what is left, and the frozen rule runs again:
 - a random third of all companies removed, 40 times;
 - the 25, 50 and 100 companies that rose most a year over the whole period removed (nobody could have known them);
 - only the half of the companies that did worst; only the companies whose price ended lower than it started.
A second number keeps the depth of the list: after a third is removed, the 67 most traded are taken, not the 100 (the 100th of what is left is a smaller company than before).
A last table changes only the length of the list (40 to 300 most traded).
python3 third109.py new | old [100 | 67 | sizes]        new = 2004-26, next open; old = 1980 to May 2003, next close"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../r108"))
import lab108 as L, data107 as D, strict107 as ST2, clean107 as CL, pool107 as P, numpy as np, pandas as pd, glob, json, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
import sim106 as S
SET = {"new": dict(start="2002-01-01", end=None, minval=20e6, a="2004-01-01", b="2026-12-23", E=[("04-12", "2004-01-01", "2012-12-31"), ("13-19", "2013-01-01", "2019-12-31"), ("20-26", "2020-01-01", "2026-12-23"), ("all", "2004-01-01", "2026-12-23")]),
       "old": dict(start="1978-01-01", end="2003-05-31", minval=1e6, a="1980-01-01", b="2003-05-31", E=[("80-89", "1980-01-01", "1989-12-31"), ("90-99", "1990-01-01", "1999-12-31"), ("00-03", "2000-01-01", "2003-05-31"), ("all", "1980-01-01", "2003-05-31")])}


TAG = os.environ.get("REB", "109")


def FILES():
    """round 109: my list from memory. REB=111: the complete list of round 111 (every share that was ever among the 200 most traded)."""
    if TAG == "109": return sorted(glob.glob(os.path.join(D.ST, "us", "*.csv")))
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../r111")); import world111 as W1; a, b = W1.files(); k = set(json.load(open(W1.KEEP))); return [f for s, f in sorted({**a, **b}.items()) if s in k]


def raw(q):
    E, B = {}, {}
    for f in FILES():
        s = os.path.basename(f)[:-4]
        if s in D.DROP: continue
        d = CL.read(f).loc[q["start"]:q["end"]]; d = d.loc[D.BAD[s]:] if s in D.BAD else d
        if len(d) < 60: continue
        k, _ = CL.fix(d); _, B[s] = ST2.jumps(d.close * k, clean=True); E[s] = pd.DataFrame(dict(o=d.open * k, h=d.high * k, l=d.low * k, c=d.close * k, v=d.volume, val=d.volume * d.close))
    idx = E["IBM"].index; al = lambda z: pd.DataFrame({s: E[s][z] for s in E}).reindex(idx).astype("float32" if z in "hlv" else float); C, O, H, Lo, V, X = (al(z) for z in ("c", "o", "h", "l", "v", "val")); O = O.where((O > 0) & ((O / C - 1).abs() < .6), C)
    med = X.fillna(0).rolling(60, min_periods=40).median(); el = C.notna() & (C.notna().cumsum() >= 250) & (med >= q["minval"]) & (V > 0) & ~(pd.DataFrame(B).reindex(idx, fill_value=False).fillna(False).astype(float).rolling(250, min_periods=1).max() > 0)
    return C, O, pd.DataFrame(np.fmax(H, np.fmax(O, C)), idx, C.columns), pd.DataFrame(np.fmin(Lo.where(Lo > 0), np.fmin(O, C)), idx, C.columns), V, el, med


def go(a):
    nm, keep, n = a; C, O, H, Lo, V, el, med = _R; e = el[keep]; e = e & (med[keep].where(e).rank(axis=1, ascending=False) <= n)
    W = P.World(["us"], {"us": P.readings(C[keep], O[keep], H[keep], Lo[keep], V[keep], e)}, start=_Q["a"][:4] + "-01-01" if _K == "old" else "2003-06-01"); G = np.full((len(W.dates), 1), 9.)
    if _K == "old": W.pan["Of"] = W.pan["Cf"]
    o = []
    for kw in (dict(slots=8), dict(slots=8, w=.075, w2=.0375), dict(slots=8, w=.10, w2=.05)): eq, inv, tr = W.go(L.book(W, G, **kw), start=_Q["a"]); o += [[(100 * p["g"], 100 * p["dd"]) for p in (S.perf(eq, x, y) for _, x, y in _Q["E"])]]; q = eq / eq.cummax(); low = [str(q.loc[x:y].idxmin().date()) for _, x, y in _Q["E"][:3]]
    y = (pd.Timestamp(_Q["b"]) - pd.Timestamp(_Q["a"])).days / 365.25; return nm, len(keep), float(e.sum(1).loc[_Q["a"]:].mean()), o, len(tr) / y, 100 * (tr.net > 0).mean(), 100 * tr.net.mean(), low


if __name__ == "__main__":
    _K = sys.argv[1]; _M = sys.argv[2] if len(sys.argv) > 2 else "100"; _N = 100 if _M == "sizes" else int(_M); _Q = SET[_K]; _R = raw(_Q); C = _R[0]; X = C.loc[_Q["a"]:]; f = X.apply(lambda c: c.dropna().iloc[0] if c.notna().any() else np.nan); l = X.apply(lambda c: c.dropna().iloc[-1] if c.notna().any() else np.nan); n = X.notna().sum(); ever = [s for s in C.columns if _R[5][s].any()]
    g = ((l / f) ** (252 / n.clip(lower=250)) - 1)[ever].dropna().sort_values(ascending=False); names = list(C.columns); rng = np.random.default_rng(109); J = [(f"the list as it is, {_N} most traded", names)]
    for k in (25, 50, 100): J.append((f"without the {k} that rose most a year", [s for s in names if s not in set(g.index[:k])]))
    J.append(("only the worse half of the companies", list(g.index[len(g) // 2:]))); J.append(("only companies whose price ended lower", [s for s in ever if l[s] < f[s]])); J += [(f"random third removed {i+1}", sorted(rng.choice(names, size=len(names) * 2 // 3, replace=False))) for i in range(40)]
    J = [(f"the {n} most traded", names, n) for n in (40, 50, 67, 80, 100, 120, 150, 200, 300)] if _M == "sizes" else [(a, b, _N) for a, b in J]
    print(f"== {_K}: {len(names)} companies, {len(ever)} ever big enough; best a year: {', '.join(g.index[:12])}", flush=True)
    with ProcessPoolExecutor(3, mp_context=mp.get_context("fork")) as ex: R = list(ex.map(go, J))
    h = " ".join(f"{e[0]:>10s}" for e in _Q["E"]); print(f"{'':42s}{'left':>5s}{'a day':>6s} | normal size: {h} | twice: {h} | a year, won, mean")
    line = lambda r: f"{r[0]:42s}{r[1]:5d}{r[2]:6.0f} |              " + " ".join(f"{a:+5.1f}/{b:4.1f}" for a, b in r[3][0]) + " |        " + " ".join(f"{a:+5.1f}/{b:4.1f}" for a, b in r[3][2]) + f" | {r[4]:4.0f} {r[5]:3.0f}% {r[6]:+5.2f}% | lowest days {" ".join(r[7])}"
    for r in R[:6] if _M != "sizes" else R: print(line(r))
    if _M == "sizes": sys.exit()
    Z = R[6:]; A = np.array([r[3] for r in Z]); print(f"\na random third removed, {len(Z)} times: middle (worst to best) of growth a year / worst fall")
    for k, nm in ((0, "normal size"), (1, "1.5 times"), (2, "twice the size")): print(f"  {nm:16s}" + " | ".join(f"{e[0]}: {np.median(A[:, k, i, 0]):+.1f} ({A[:, k, i, 0].min():+.1f} to {A[:, k, i, 0].max():+.1f}) / {np.median(A[:, k, i, 1]):.1f} ({A[:, k, i, 1].min():.1f} to {A[:, k, i, 1].max():.1f})" for i, e in enumerate(_Q["E"])))
    q3 = lambda v: [round(float(x), 1) for x in (v.min(), np.median(v), v.max())]; json.dump({nm: {e[0]: dict(g=q3(A[:, k, i, 0]), dd=q3(A[:, k, i, 1]), asis=[round(x, 1) for x in R[0][3][k][i]]) for i, e in enumerate(_Q["E"])} for k, nm in ((0, "1"), (1, "1.5"), (2, "2"))}, open(os.path.join(D.ROOT, f"third{TAG}_{_K}_{_M}.json"), "w"))
    print("  trades a year {:.0f} ({:.0f} to {:.0f}), won {:.0f}% ({:.0f} to {:.0f})".format(np.median([r[4] for r in Z]), min(r[4] for r in Z), max(r[4] for r in Z), np.median([r[5] for r in Z]), min(r[5] for r in Z), max(r[5] for r in Z))); print("\nevery draw:"); [print(line(r)) for r in Z]
