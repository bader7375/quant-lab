"""The US favourites of the page (js/47-usfacts.js) against the same rule in Python, written apart from it and close to research/r135/partc135.py:
the 3-day move, the strength place, who may be a favourite, who is one on every evening, every purchase of the last year with its result, and the price needed tomorrow (found by trying prices).
python3 test_usmap.py              made-up prices: gaps, a wild day, a young share, a share that stops trading
python3 test_usmap.py <store>      the terminal's own documents, saved as files (<store>/us/latest.json, <store>/uschart/*.json)"""
import glob, json, os, subprocess, sys, tempfile, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); R3 = np.sqrt(3)


def madeup(d, T=380, n=60, seed=11):
    """documents like the terminal's, with prices nobody ever paid"""
    g = np.random.default_rng(seed); mk = g.normal(0, .011, T) + np.where(np.arange(T) > 300, -.004, .0008); mk[340:] = g.normal(.002, .012, T - 340); st = {}; days = pd.bdate_range("2025-06-02", periods=T).strftime("%Y%m%d").astype(int).tolist()
    for j in range(n):
        r = mk * g.uniform(.5, 1.6) + g.normal(0, g.uniform(.008, .05), T); c = g.uniform(5, 300) * np.exp(np.cumsum(r)); o = np.r_[c[0], c[:-1]] * np.exp(g.normal(0, .006, T)); c, o = [None if not np.isfinite(v) else round(float(v), 3) for v in c], [round(float(v), 3) for v in o]
        if j == 3: c[200:205] = [None] * 5; o[200:205] = [None] * 5
        if j == 4: c[350] = None; o[350] = None
        if j == 5: c = c[:300] + [round(v * 1.9, 3) for v in c[300:]]; o = o[:301] + [round(v * 1.9, 3) for v in o[301:]]
        if j == 6: c = [None] * 200 + c[200:]; o = [None] * 200 + o[200:]
        if j == 7: c = c[:330] + [None] * 50; o = o[:330] + [None] * 50
        if j == 8: c = [None] * 100 + c[100:]; o = [None] * 100 + o[100:]
        st[f"M{j:02d}"] = dict(c=c, o=o)
    C = pd.DataFrame({k: np.array(v["c"], dtype=float) for k, v in st.items()}); r = np.clip(np.log(C.ffill(limit=10)).diff(), -.25, .25); sd = r.rolling(60, min_periods=40).std(); z = sum(r.rolling(k, min_periods=int(.8 * k)).sum() / (sd.shift(k) * np.sqrt(k)) for k in (10, 20, 60)) / 3; m = r.mean(axis=1); w = m.rolling(60, min_periods=48).sum() / (m.rolling(60, min_periods=40).std().shift(60) * np.sqrt(60)); nn = lambda v: [None if not np.isfinite(x) else round(float(x), 2) for x in v]
    for k in st: st[k]["z"] = nn(z[k]); st[k].update(h=st[k]["c"], l=st[k]["c"], name="Made-up " + k)
    ks = list(st); os.makedirs(d + "/us"); os.makedirs(d + "/uschart"); json.dump(dict(asof=str(pd.Timestamp(str(days[-1])).date()), scan=[dict(sym=k, name="Made-up " + k, z=st[k]["z"][-1], c=st[k]["c"][-1], chg=0) for k in ks], weather=dict(ms=nn(w)[-1]), chart=dict(index={k: i % 3 for i, k in enumerate(ks)})), open(d + "/us/latest.json", "w"))
    json.dump(dict(asof="x", d=days, ms=nn(w), wx=[], idx=[]), open(d + "/uschart/market.json", "w")); [json.dump(dict(stocks={k: st[k] for i, k in enumerate(ks) if i % 3 == c}), open(f"{d}/uschart/c{c}.json", "w")) for c in range(3)]


def facts(c, o, Z, w):
    T, n = c.shape; cf = pd.DataFrame(c).ffill(limit=10).values; lc = np.log(cf); raw = np.diff(lc, axis=0, prepend=np.nan); r = np.clip(raw, -.25, .25); sd = pd.DataFrame(r).rolling(60, min_periods=40).std().values
    z3 = np.full_like(c, np.nan); z3[3:] = pd.DataFrame(r).rolling(3, min_periods=2).sum().values[3:] / (sd[:-3] * R3); jump = pd.DataFrame((np.abs(raw) > np.log(1.6)).astype(float)).rolling(250, min_periods=1).max().values > 0
    fin = np.isfinite(c); start = np.array([np.argmax(fin[:, j]) for j in range(n)]); can = fin & ~jump & ((np.arange(T)[:, None] - start + 1 >= 250) | (start == 0)); up = np.full_like(c, np.nan); up[120:] = cf[120:] / cf[:-120] - 1; pl = pd.DataFrame(np.where(can, up, np.nan)).rank(axis=1, pct=True).values; calm = w > -.59
    with np.errstate(invalid="ignore"): zone = np.where(calm[:, None], (pl >= .8) & (z3 <= -1.5), Z <= -2.22) & can & np.isfinite(w)[:, None]
    return dict(cf=cf, r=r, sd=sd, z3=z3, pl=pl, can=can, zone=zone, calm=calm, of=np.where(np.isfinite(o) & (o > 0), o, cf))


def trades(F):
    z3, zone, of, T = F["z3"], F["zone"], F["of"], len(F["z3"]); out = []; dr = of[1:] / of[:-1] - 1; g = F["can"][:-1] & (np.abs(dr) < 2); A = np.cumprod(np.r_[1., 1 + np.where(g, dr, 0.).sum(1) / np.maximum(g.sum(1), 1)])
    for j in range(z3.shape[1]):
        free = 0
        for i in range(120, T):
            if not (zone[i, j] and i >= free): continue
            a = i + 1
            if a >= T: out.append([i, j, "new", None, None, None]); break
            t = a
            while t < T and not (z3[t, j] > 1 or t - a + 1 >= 20): t += 1
            b = t + 1 if t < T else None; st = "open" if b is None else "done" if b < T else "due"; x = of[b, j] if st == "done" else F["cf"][T - 1, j]; e = b if st == "done" else T - 1
            out.append([i, j, st, b, x / of[a, j] * .998 / 1.002 - 1, A[e] / A[a] - 1])
            if st != "done": break
            free = b
    return out


def stretch(r, sd):
    """the stretch of the last evening from the daily moves, for the price needed tomorrow"""
    T = len(r); return sum(np.nansum(r[T - k:]) / (sd[T - 1 - k] * np.sqrt(k)) for k in (10, 20, 60)) / 3


def needed(F, c, bad):
    """the highest close tomorrow that makes a share a favourite, found by trying prices, not by a formula"""
    T, n = c.shape; cf = F["cf"]; can = F["can"][-1]; up = cf[-1] / cf[T - 120] - 1; res = []
    for j in range(n):
        if not can[j]: res.append(None); continue
        def ok(x):
            r = np.r_[F["r"][:, j], x]; sd = np.r_[F["sd"][:, j], np.nan]
            if bad: return stretch(r, sd) <= -2.22
            u = up.copy(); u[j] = cf[-1, j] * np.exp(x) / cf[T - 120, j] - 1; pl = pd.Series(np.where(can, u, np.nan)).rank(pct=True)[j]; return np.nansum(r[-3:]) / (sd[T - 3] * R3) <= -1.5 and pl >= .8
        g = np.linspace(-.25, .25, 1001); hit = [x for x in g if ok(x)]
        if not hit: res.append(None); continue
        a = max(hit); lo, hi = a, min(a + .0005, .25)
        for _ in range(40): m = (lo + hi) / 2; lo, hi = (m, hi) if ok(m) else (lo, m)
        res.append(float(cf[-1, j] * np.exp(lo)))
    return res


def main(store):
    u = json.load(open(store + "/us/latest.json")); m = json.load(open(store + "/uschart/market.json")); C = {}; [C.update(json.load(open(f))["stocks"]) for f in sorted(glob.glob(store + "/uschart/c*.json"))]; syms = [r["sym"] for r in u["scan"]]; tab = lambda k: np.array([C[s][k] for s in syms], dtype=float).T
    c, o, Z = tab("c"), tab("o"), tab("z"); w = np.array(m["ms"], dtype=float); F = facts(c, o, Z, w); tr = trades(F); need = [needed(F, c, False), needed(F, c, True)]
    out = subprocess.run(["node", os.path.join(HERE, "test_usmap.cjs"), store], capture_output=True, text=True); assert out.returncode == 0, out.stderr[-2000:]; P = json.loads(out.stdout); bad = 0; A = lambda k: np.array([[np.nan if v is None else v for v in q] for q in P[k]], dtype=float).T
    def same(name, a, b, tol):
        nonlocal bad; f = np.isfinite(a) != np.isfinite(b); d = np.nanmax(np.abs(a - b)) if np.isfinite(a).any() else 0; good = not f.any() and d <= tol; bad += not good; print(f"  {'same ' if good else 'WRONG'} {name}: {np.isfinite(a).sum():,} numbers, largest gap {d:.1e}" + (f", {f.sum()} known in one only" if f.any() else ""))
    same("the 3-day move", F["z3"], A("z3"), 1e-9); same("the strength place", F["pl"], np.where(F["can"], A("pl"), np.nan), 1e-12); same("may be a favourite", F["can"].astype(float), (A("can") == 1).astype(float), 0); same("is a favourite", F["zone"].astype(float), (A("nth") > 0).astype(float), 0)
    mine = sorted((int(i), syms[j], st, b) for i, j, st, b, _, _ in tr); page = sorted((e["t"], e["sym"], e["st"], e["b"]) for e in P["ev"]); good = mine == page; bad += not good; print(f"  {'same ' if good else 'WRONG'} every purchase of the last year: {len(mine)} here, {len(page)} on the page, " + ", ".join(f"{sum(q[2] == s for q in mine)} {s}" for s in ("done", "due", "open", "new")))
    a = {(int(i), syms[j]): (x, y) for i, j, st, b, x, y in tr if x is not None}; b = {(e["t"], e["sym"]): (np.nan if e["net"] is None else e["net"], e["avg"]) for e in P["ev"]}
    if good: same("its result and the average share's", np.array([a[k] for k in sorted(a)]), np.array([b[k] for k in sorted(a)]), 1e-9)
    for nm, x, y in (("calm weather", need[0], P["needC"]), ("bad weather", need[1], P["needB"])): x, y = np.array([np.nan if v is None else v for v in x]), np.array([np.nan if v is None else v for v in y]); same(f"the price needed tomorrow, {nm}", np.ones_like(x) * np.where(np.isfinite(x), 1, np.nan), y / np.where(np.isfinite(x), x, np.nan), 2e-6)
    print(f"  in the marked area now: {[syms[j] for j in np.flatnonzero(F['zone'][-1])]}, {'calm' if F['calm'][-1] else 'bad'} weather"); return bad


if __name__ == "__main__":
    if len(sys.argv) > 1: b = main(sys.argv[1])
    else:
        b = 0
        for seed in (11, 12, 13):
            with tempfile.TemporaryDirectory() as d: print(f"made-up prices, seed {seed}"); madeup(d, seed=seed); b += main(d)
    print(f"{b} wrong" if b else "all the same"); sys.exit(int(b > 0))
