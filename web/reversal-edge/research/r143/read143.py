"""Round 143: what do option prices say about the share? Plan: PREREG.md.
R138_OPEN=1 R131_OPEN=1 python3 read143.py signs            the raw signs of every evening and share        -> <work>/../r143/signs.pkl
python3 read143.py look                                     2019 only: are the numbers sensible?
R143_OPEN=1 python3 read143.py exam                         2020-26, once                                    -> exam143.json"""
import os, sys, json, pickle, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../../fable", "../edge26", "../r106", "../r107", "../r108", "../r109", "../r111", "../r131", "../r136", "../r137", "../r138", ".")]
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(os.environ["RE_WORK"].rstrip("/")); OUT = f"{TOP}/r143"


def iv(m, S, K, t, r, put):
    """the yearly swing a price stands for (European formula), found by halving; nan outside what a price can be."""
    from scipy.special import ndtr
    c = np.where(put, m + S - K * np.exp(-r * t), m); low = np.maximum(S - K * np.exp(-r * t), 0); a, b = np.full(len(m), .02), np.full(len(m), 5.); q = np.sqrt(t); D = K * np.exp(-r * t)
    for _ in range(40): v = (a + b) / 2; d = (np.log(S / D)) / (v * q) + v * q / 2; p = S * ndtr(d) - D * ndtr(d - v * q); up = p < c; a, b = np.where(up, v, a), np.where(up, b, v)
    return np.where((c > low + 1e-6) & (c < S), (a + b) / 2, np.nan)


def expected(E, A, t, days):
    """dividend expected in the days after t from what was paid until t: the last amount, repeated at the company's own rhythm (days as numbers)."""
    n = int(np.searchsorted(E, t, side="right"))
    if n < 2: return 0.
    gap = E[n - 1] - E[n - 2]; step = 30.4 if 24 <= gap <= 38 else 91 if 75 <= gap <= 106 else 182 if 160 <= gap <= 205 else 364 if 330 <= gap <= 400 else 0
    if not step or t - E[n - 1] > 1.6 * step: return 0.
    o, k = 0., 1
    while E[n - 1] + k * step <= t + days:
        if E[n - 1] + k * step > t: o += A[n - 1]
        k += 1
    return o


def one(a):
    """the signs of one evening: symbol, price, days, calls against puts (with and without the dividend), swing charged at the price, put 7.5% below."""
    import chain137 as Q
    from partb137 import daytime
    day, stamp, raw, rate = a; q = Q.quotes(stamp); q = q[(q.bid > 0) & (q.ask >= q.bid)]; m = (q.bid + q.ask) / 2; q = q.assign(m=m)[(q.ask - q.bid) <= .5 * m]; noon = daytime(stamp); im = Q.implied(q, day); S = {s: (float(im[s]) if noon else raw.get(s, np.nan)) for s in im.index if s in raw and abs(np.log(im[s] / raw[s])) < (.15 if noon else .05)}
    q = q[q.sym.isin(S)]; q["S"] = q.sym.map(S); q["days"] = (pd.to_datetime(q.exp) - pd.Timestamp(day)).dt.days; q = q[(q.days >= 15) & (q.days <= 60)]; x = np.log(q.k / q.S); q = q[(x > -.13) & (x < .05 + 1e-9)]; c, p = (q[q.put == s][["sym", "exp", "k", "m"]] for s in (False, True)); j = c.merge(p, on=["sym", "exp", "k"], suffixes=("c", "p")).drop_duplicates(["sym", "exp", "k"]); j["S"] = j.sym.map(S); j["days"] = (pd.to_datetime(j.exp) - pd.Timestamp(day)).dt.days; j = j[np.abs(np.log(j.k / j.S)) <= .05]
    if not len(j): return None
    e = j[["sym", "exp", "days"]].drop_duplicates(); e["far"] = (e.days - 30).abs(); e = e.sort_values(["sym", "far", "days"]).drop_duplicates("sym"); j = j.merge(e[["sym", "exp"]], on=["sym", "exp"]); t0 = int(np.datetime64(day).astype("datetime64[D]").astype(int)); sp = {s: expected(*DIV[s], t0, d) if s in DIV else 0. for s, d in zip(e.sym, e.days)}
    j["d"] = j.sym.map(sp); t = j.days.values / 365; f = lambda s, d: iv(j["m" + s].values, j.S.values - d, j.k.values, t, rate, s == "p"); j["c"], j["p"], j["c0"], j["p0"] = f("c", j.d.values), f("p", j.d.values), f("c", 0.), f("p", 0.); j["gap"], j["gap0"], j["dist"], j["mid"] = j.c - j.p, j.c0 - j.p0, np.abs(np.log(j.k / j.S)), (j.c + j.p) / 2; g = j.groupby("sym"); o = pd.DataFrame(dict(S=g.S.first(), days=g.days.first(), gap=g.gap.mean(), gap0=g.gap0.mean(), n=g.gap.count(), div=g.d.first())); o["at"] = j.sort_values(["sym", "dist", "k"]).drop_duplicates("sym").set_index("sym").mid
    u = p.merge(e[["sym", "exp", "days"]], on=["sym", "exp"]); u["S"] = u.sym.map(S); y = u.k / u.S - 1; u = u[(y >= -.12 - 1e-9) & (y <= -.04 + 1e-9)]; u["far"] = (u.k / u.S - .925).abs().round(6); u = u.sort_values(["sym", "far", "k"]).drop_duplicates("sym"); u["v"] = iv(u.m.values, u.S.values - u.sym.map(sp).values, u.k.values, u.days.values / 365, rate, True); o["low"] = u.set_index("sym").v; o["day"] = day; o["noon"] = noon; return o.reset_index().rename(columns={"index": "sym"})


def dividends():
    d = pd.read_csv(f"{TOP}/r137/stocks/dividend.csv", dtype={"act_symbol": str}, keep_default_na=False); d["e"] = pd.to_datetime(d.ex_date).values.astype("datetime64[D]").astype(int); d = d[d.amount.astype(float) > 0].sort_values(["act_symbol", "e"]); return {s: (g.e.values, g.amount.astype(float).values) for s, g in d.groupby("act_symbol")}


def signs():
    """split shares: the dividend table is in dollars of its day, as the prices are."""
    global DIV
    from concurrent.futures import ProcessPoolExecutor
    import chain137 as Q
    from fear138 import rd
    from spread138 import evenings
    os.makedirs(OUT, exist_ok=True); DIV = dividends(); C = Q.raw()["close"]; ev = evenings(); r = np.maximum(rd("_IRX").c, 0) / 100; J = []
    for d, st in ev.items():
        t = pd.Timestamp(d)
        if t not in C.index: continue
        c = C.loc[t].dropna(); J.append((d, st, {s: float(v) for s, v in c.items() if v > 0}, float(r[:t].iloc[-1])))
    t0 = time.time()
    with ProcessPoolExecutor(4) as ex: R = [x for x in ex.map(one, J, chunksize=6) if x is not None]
    D = pd.concat(R, ignore_index=True); D["sym"] = D.sym.astype("category"); D["day"] = pd.to_datetime(D.day); D.to_pickle(f"{OUT}/signs.pkl"); print(len(J), "evenings,", len(D), "rows,", round(len(D) / len(J)), f"shares an evening | {time.time()-t0:.0f} s")


if __name__ == "__main__": t0 = time.time(); globals()[sys.argv[1]](*sys.argv[2:]); print(f"{time.time()-t0:.0f} s")
