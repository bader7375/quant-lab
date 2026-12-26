"""Round 144, step 1: what swing do option prices charge, per share, evening and end date? Only option quotes and that evening's close are read, no outcome.
R131_OPEN=1 R138_OPEN=1 RE_WORK=... python3 chainiv144.py <first year> <last year> <processes>      -> <work>/../r144/chain_<year>.pkl
One row per evening, share and end date (5 to 75 days away): days, F (the price that calls and puts together stand for), at (yearly swing charged at the price), s-15 .. s15 (swing charged 1.5, 1 and 0.5 expected moves
below and above), gap (bid to ask of call + put at the price, as a share of their middle), n (strikes used). Prices are the middle of bid and ask; the wing options are those out of the money (puts below, calls above)."""
import os, sys, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../../fable", "../edge26", "../r106", "../r107", "../r108", "../r109", "../r111", "../r131", "../r136", "../r137", "../r138", "../r134")]
OUT = os.path.join(os.path.dirname(os.environ["RE_WORK"].rstrip("/")), "r144"); Z = (-1.5, -1., -.5, .5, 1., 1.5)


def black(m, F, K, t, df, put):
    """yearly swing of a price (Black 1976 on the forward), by halving."""
    from scipy.special import ndtr
    c = m / df + np.where(put, F - K, 0.); low = np.maximum(F - K, 0.); a, b = np.full(len(m), .02), np.full(len(m), 6.); q = np.sqrt(t); lk = np.log(F / K)
    for _ in range(36): v = (a + b) / 2; d = lk / (v * q) + v * q / 2; up = F * ndtr(d) - K * ndtr(d - v * q) < c; a, b = np.where(up, v, a), np.where(up, b, v)
    return np.where((c > low + 1e-6) & (c < F), (a + b) / 2, np.nan)


def at(key, x, v, g, n, target):
    """value at `target` for each group, a straight line between its two neighbours; nan outside. key: group * 100 + x, sorted."""
    j = np.searchsorted(key, np.arange(n) * 100. + target); a, b = np.clip(j - 1, 0, len(x) - 1), np.clip(j, 0, len(x) - 1); me = np.arange(n); ok = (g[a] == me) & (g[b] == me) & (j > 0) & (j < len(x)); w = np.where(ok, (target - x[a]) / np.where(x[b] > x[a], x[b] - x[a], 1.), 0.); o = np.where(ok, v[a] * (1 - w) + v[b] * w, np.nan); return o


def one(a):
    import chain137 as Q
    from partb137 import daytime
    day, stamp, close, rate = a; q = Q.quotes(stamp); q = q[(q.bid > 0) & (q.ask >= q.bid)]; m = (q.bid + q.ask) / 2; q = q.assign(m=m, w=q.ask - q.bid)[(q.ask - q.bid) <= .5 * m]; q["days"] = (pd.to_datetime(q.exp) - pd.Timestamp(day)).dt.days; q = q[(q.days >= 5) & (q.days <= 75)]
    if not len(q): return None
    noon = daytime(stamp); G = q.sym + "|" + q.exp; code, names = pd.factorize(G); q["g"] = code; n = len(names); c, p = (q[q.put == s][["g", "k", "m", "w"]].rename(columns={"k": "K"}) for s in (False, True)); j = c.merge(p, on=["g", "K"], suffixes=("c", "p")); j["d"] = (j.mc - j.mp).abs(); j = j.sort_values(["g", "d"]).drop_duplicates("g").set_index("g")
    days = q.groupby("g").days.first().reindex(range(n)).values.astype(float); t = days / 365; df = np.exp(-rate * t); F = np.full(n, np.nan); i = j.index.values; F[i] = j.K.values + (j.mc.values - j.mp.values) / df[i]; gap = np.full(n, np.nan); gap[i] = (j.wc.values + j.wp.values) / (j.mc.values + j.mp.values); near = np.full(n, np.nan); near[i] = j.K.values
    sym = np.array([x.split("|")[0] for x in names]); S = np.array([close.get(s, np.nan) for s in sym]); fine = np.isfinite(F) & (np.abs(np.log(near / F)) < .12) & np.isfinite(S) & (np.abs(np.log(F / S)) < (.18 if noon else .08))
    g = q.g.values; f = F[g]; otm = fine[g] & (q.put.values == (q.k.values < f)); q, g, f = q[otm], g[otm], f[otm]; v = black(q.m.values, f, q.k.values, t[g], df[g], q.put.values); x = np.log(q.k.values / f); good = np.isfinite(v) & (np.abs(x) < 2); g, x, v = g[good], x[good], v[good]; o = np.lexsort((x, g)); g, x, v = g[o], x[o], v[o]; cnt = np.bincount(g, minlength=n)
    A = at(g * 100. + x, x, v, g, n, 0.); s = A * np.sqrt(t); y = np.clip(x / s[g], -40, 40); ok = np.isfinite(y); R = dict(sym=sym, days=days.astype("int16"), F=F, at=A, gap=gap, n=cnt.astype("int16"))
    for z in Z: R[f"s{int(10*z)}"] = at(g[ok] * 100. + y[ok], y[ok], v[ok], g[ok], n, z)
    R = pd.DataFrame(R); R = R[np.isfinite(R["at"])]; R["day"] = day; R["noon"] = noon; return R.astype({k: "float32" for k in ("F", "at", "gap", *[f"s{int(10*z)}" for z in Z])})


def main(y0, y1, procs):
    from concurrent.futures import ProcessPoolExecutor
    import chain137 as Q
    from fear138 import rd
    from spread138 import evenings
    os.makedirs(OUT, exist_ok=True); C = Q.raw()["close"]; r = np.maximum(rd("_IRX").c, 0) / 100; ev = evenings()
    for y in range(y0, y1 + 1):
        t0 = time.time(); J = []
        for d, st in ev.items():
            t = pd.Timestamp(d)
            if t.year == y and t in C.index: c = C.loc[t].dropna(); J.append((d, st, {s: float(v) for s, v in c.items() if v > 0}, float(r[:t].iloc[-1])))
        with ProcessPoolExecutor(procs) as ex: R = [x for x in ex.map(one, J, chunksize=4) if x is not None]
        D = pd.concat(R, ignore_index=True); D["sym"] = D.sym.astype("category"); D["day"] = pd.to_datetime(D.day); D.to_pickle(f"{OUT}/chain_{y}.pkl"); print(y, len(J), "evenings", len(D), "rows", D.sym.nunique(), "shares", f"{time.time()-t0:.0f} s", flush=True)


if __name__ == "__main__": main(int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]))
