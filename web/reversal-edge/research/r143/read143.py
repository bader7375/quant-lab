"""Round 143: what do option prices say about the share? Plan: PREREG.md.
R138_OPEN=1 R131_OPEN=1 python3 read143.py signs            the raw signs of every evening and share        -> <work>/../r143/signs.pkl
python3 read143.py look                                     2019 only: are the numbers sensible?
python3 read143.py rehearse                                 the exam's code on invented results with a known effect (no real result is read)
R143_OPEN=1 python3 read143.py exam                         2020-26, once                                    -> exam143.json"""
import os, sys, json, pickle, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../../fable", "../edge26", "../r106", "../r107", "../r108", "../r109", "../r111", "../r131", "../r136", "../r137", "../r138", "../r134", ".")]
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


# ---- signs as tables: evenings x shares of my list ----
FAKE = False; SIGN = dict(calls_against_puts=1, smirk=-1, change=1, against_past=1, jumpy=-1); LAG = 12; WIN = {"2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31")}


def matrices(last=None, raw="gap"):
    """the five signs. last: nothing later than this evening is used (cut-data test)."""
    import panel131 as P
    Z = pd.read_pickle(f"{OUT}/signs.pkl"); dates, cols, M = P.load("c"); Z = Z if last is None else Z[Z.day <= last]; O = json.load(open(f"{TOP}/r137/match.json")); col = {c: j for j, c in enumerate(cols)}; y = Z.day.dt.year.astype(str).values; s = Z.sym.astype(str).values; key = pd.Series(list(zip(s, y))).drop_duplicates(); mp = {k: col.get((O.get(k[0]) or {}).get(k[1]) or "", -1) for k in key}; j = np.array([mp[k] for k in zip(s, y)]); own = np.array([cols[q] == n if q >= 0 else False for q, n in zip(j, s)]); Z = Z.assign(j=j, own=own)[j >= 0].sort_values(["day", "j", "own"]).drop_duplicates(["day", "j"], keep="last")
    E = np.unique(Z.day.values.astype("datetime64[ns]")); e = np.searchsorted(E, Z.day.values.astype("datetime64[ns]")); T = dates.get_indexer(pd.DatetimeIndex(E)); N = len(cols); mk = lambda v: (lambda A: (A.__setitem__((e, Z.j.values), v), A)[1])(np.full((len(E), N), np.nan)); gap, at, low = mk(Z[raw].values), mk(Z["at"].values), mk(Z["low"].values); num = E.astype("datetime64[D]").astype(int); V = {"calls_against_puts": gap, "smirk": low - at}
    b = np.full(len(E), -1)
    for i in range(len(E)): g = np.flatnonzero((num[i] - num >= 26) & (num[i] - num <= 35)); b[i] = g[np.argmin(np.abs(num[i] - num[g] - 28))] if len(g) else -1
    V["change"] = np.where((b >= 0)[:, None], gap - gap[np.maximum(b, 0)], np.nan); a0 = max(T.min() - 60, 0); c = np.asarray(M["c"][a0:T.max() + 1], "float64"); lc = np.log(pd.DataFrame(c).ffill(limit=5).values); r = np.clip(np.diff(lc, axis=0, prepend=np.nan), -.5, .5); sw = np.sqrt(pd.DataFrame(r * r).rolling(21, min_periods=15).mean().values * 252)[T - a0]; V["against_past"] = np.log(at / np.maximum(sw, .03))
    J = np.full_like(at, np.nan)
    for i in range(len(E)):
        g = np.flatnonzero((num[i] - num >= 0) & (num[i] - num <= 28))
        if len(g) >= 6: x = at[g]; n = np.isfinite(x).sum(0); J[i] = np.where(n >= 6, np.nanstd(x, 0) / np.nanmean(x, 0), np.nan)
    V["jumpy"] = J; m20 = np.full((len(E), N), np.nan); k = T - a0 >= 20; m20[k] = lc[T[k] - a0] - lc[T[k] - a0 - 20]; return dict(E=E, T=T, V=V, m20=m20, dates=dates, cols=cols, at=at)


def places(x, g):
    """place 0 to 1 inside each evening; nan stays nan."""
    o = np.full(len(x), np.nan); k = np.isfinite(x)
    if k.any():
        from judge134 import pos
        o[k] = pos(x[k], np.unique(g[k], return_inverse=True)[1])
    return o


def listed(A, name):
    """the rows of one list on the evenings with quotes: signs, places, the mark, results."""
    d = np.load(f"{TOP}/r134/open/{name}.npz"); ti = d["ti"]; row = np.full(len(d["dates"]), -1); row[A["T"]] = np.arange(len(A["T"])); g = np.flatnonzero(row[ti] >= 0); ti, si = ti[g], d["si"][g]; i = row[ti]; Q = dict(ti=ti, si=si, i=i, Y=d["Y"][g], X=d["X"][g], rk=d["rk"][g], m20=A["m20"][i, si], dates=d["dates"]); L = []
    for s, w in SIGN.items(): Q[s] = places(w * A["V"][s][i, si], ti); L.append(Q[s])
    L = np.array(L); n = np.isfinite(L).sum(0); Q["O"] = np.where(n >= 4, np.nanmean(L, 0), np.nan); Q["n"] = n
    if FAKE: Q["Y"] = (np.random.default_rng(7).normal(0, .06, (len(ti), 5)) + .02 * (places(Q["O"], ti) - .5)[:, None]).astype("float32")   # invented: 2 points from the lowest to the highest place
    return Q


def nwt(x, lag=LAG):
    from judge131 import nw
    x = np.asarray(x, float); x = x[np.isfinite(x)]; return round(float(nw(x, lag)), 1) if len(x) > 60 else np.nan


def fav(Q, z, y, top=.9, key="fav"):
    """favourites (highest tenth) less the average share of the list with a mark; one line an evening."""
    from judge134 import cells
    c = cells(Q["ti"], z, y, top=top); d = Q["dates"][c.index.values]; return {w: [round(float(c[key][(d >= np.datetime64(a)) & (d <= np.datetime64(b))].mean()), 2), nwt(c[key][(d >= np.datetime64(a)) & (d <= np.datetime64(b))].values)] for w, (a, b) in WIN.items()}, c


def look():
    A = matrices(); V = A["V"]; y = pd.DatetimeIndex(A["E"]).year
    for q in (2019, 2022, 2026): k = y == q; print(q, "evenings", int(k.sum()), {s: [int(np.isfinite(v[k]).sum(1).mean()), *np.round(np.nanpercentile(v[k], [10, 50, 90]), 3)] for s, v in V.items()}, "swing charged", np.round(np.nanpercentile(A["at"][k], [10, 50, 90]), 2))
    for s, v in V.items(): r = [pd.Series(v[i]).corr(pd.Series(v[i - 3]), method="spearman") for i in range(200, len(v), 40)]; print("  how much of the order of", s, "is still there three evenings later:", round(float(np.nanmean(r)), 2))
    for n in ("us200", "us1000", "us2000"): Q = listed(A, n); u, c = np.unique(Q["ti"][np.isfinite(Q["O"])], return_counts=True); d = Q["dates"][u]; print(n, "shares with a mark on the middle evening:", int(np.median(c[d >= np.datetime64("2020-02-15")])), "| evenings", len(u))


def rehearse():
    global FAKE
    FAKE = True; exam()


def exam():
    if not FAKE and os.environ.get("R143_OPEN") != "1": raise SystemExit("closed: R143_OPEN is not set")
    for p in ("../r134",): sys.path.insert(0, os.path.join(HERE, p))
    A = matrices(); J = {}; w0, w1 = WIN; q = {n: listed(A, n) for n in ("us1000", "us200", "us2000")}; Q = q["us1000"]; Y = lambda Q, c=1: Q["Y"][:, c]; up = lambda r: all(r[w][0] > 0 for w in WIN)
    f, C = fav(Q, Q["O"], Y(Q)); l, _ = fav(Q, Q["O"], Y(Q), key="low"); J["1-1000"] = dict(fav=f, low=l, n=round(float(C.n.mean()))); print("1-1,000: favourites", f, "lowest tenth", l, "shares", J["1-1000"]["n"], "| rank link x100", round(float(C.link.mean()), 2), nwt(C.link.values), flush=True)
    d = pd.DatetimeIndex(Q["dates"][C.index.values]); J["years"] = {int(y): round(float(C.fav[d.year == y].mean()), 2) for y in range(2020, 2027)}; print("   by year", J["years"])
    f2, c2 = fav(q["us200"], q["us200"]["O"], Y(q["us200"])); l2, _ = fav(q["us200"], q["us200"]["O"], Y(q["us200"]), key="low"); J["200"] = dict(fav=f2, low=l2); print("the 200: favourites", f2, "lowest tenth", l2); f3, c3 = fav(q["us2000"], q["us2000"]["O"], Y(q["us2000"])); J["1001-2000"] = dict(fav=f3, n=round(float(c3.n.median()))); print("1,001-2,000: favourites", f3, "shares on the middle evening", J["1001-2000"]["n"], flush=True)
    J["signs"] = {s: fav(Q, Q[s], Y(Q))[0] for s in SIGN}; print("each sign alone:", J["signs"])
    J["signs 200"] = {s: fav(q["us200"], q["us200"][s], Y(q["us200"]))[0] for s in SIGN}; print("each sign alone, the 200 (information):", J["signs 200"], flush=True)
    # 5: against old acquaintances
    from facts134 import NAMES
    X = np.column_stack([Q["O"], places(Q["X"][:, NAMES.index("up120")], Q["ti"]), places(Q["m20"], Q["ti"]), places(Q["X"][:, NAMES.index("wild")], Q["ti"]), places(-Q["rk"].astype(float), Q["ti"])]); X[:, 0] = places(X[:, 0], Q["ti"]); y = Y(Q); k = np.isfinite(X).all(1) & np.isfinite(y); u, s = np.unique(Q["ti"][k], return_index=True); B = []
    for a, b in zip(s, np.r_[s[1:], k.sum()]): z = np.column_stack([np.ones(b - a), X[k][a:b] - .5]) if b - a > 60 else None; B.append(np.linalg.lstsq(z, y[k][a:b], rcond=None)[0][1:] * 100 if z is not None else np.full(5, np.nan))
    B = np.array(B); dt = Q["dates"][u]; g = {w: (dt >= np.datetime64(a)) & (dt <= np.datetime64(b)) for w, (a, b) in WIN.items()}; J["beside old facts"] = {n: {w: [round(float(np.nanmean(B[g[w], c])), 2), nwt(B[g[w], c])] for w in WIN} for c, n in enumerate(("O", "strength", "last 20 sessions", "own swing", "size"))}; print("from the lowest to the highest place, all in one comparison:", J["beside old facts"], flush=True)
    N = {}; N["highest 5%"] = fav(Q, Q["O"], Y(Q), top=.95)[0]; N["highest 20%"] = fav(Q, Q["O"], Y(Q), top=.8)[0]; N["5 sessions"] = fav(Q, Q["O"], Y(Q, 0))[0]; N["20 sessions"] = fav(Q, Q["O"], Y(Q, 2))[0]
    full = Q if FAKE else np.load(f"{TOP}/r134/open/us1000.npz"); kk = pd.Series(full["Y"][:, 1], pd.MultiIndex.from_arrays([full["ti"], full["si"]])); kk = kk[kk.index.get_level_values(0) >= Q["ti"].min()]; N["one open later"] = fav(Q, Q["O"], kk.reindex(pd.MultiIndex.from_arrays([Q["ti"] + 1, Q["si"]])).values)[0]
    m = np.full(A["at"].shape, np.nan); m[Q["i"], Q["si"]] = Q["O"]; num = A["E"].astype("datetime64[D]").astype(int); b = np.array([np.argmin(np.abs(num[i] - num - 7)) if i and num[i] - num[max(i - 5, 0)] >= 5 else -1 for i in range(len(num))]); b = np.where((b >= 0) & (num - num[np.maximum(b, 0)] >= 5) & (num - num[np.maximum(b, 0)] <= 9), b, -1); old = np.where(b[Q["i"]] >= 0, m[np.maximum(b[Q["i"]], 0), Q["si"]], np.nan); N["marks a week old"] = fav(Q, old, Y(Q))[0]; Q0 = listed(matrices(raw="gap0"), "us1000"); N["without the dividend"] = fav(Q0, Q0["O"], Y(Q0))[0]; J["neighbours"] = N; [print("  ", n, v) for n, v in N.items()]
    # 4: random marks with the same habits
    rng = np.random.default_rng(143); yy = np.full(m.shape, np.nan); yy[Q["i"], Q["si"]] = np.where(np.isfinite(Q["O"]), Y(Q), np.nan); use = np.flatnonzero(np.isfinite(m).mean(0) > .3); e = pd.DatetimeIndex(A["E"]); inn = np.asarray(e >= "2020-01-01"); yy, m2 = yy[inn][:, use], m[inn][:, use]
    def score(z): ok = np.isfinite(z) & np.isfinite(yy); q = np.where(ok, z, np.nan); r = pd.DataFrame(q).rank(axis=1, pct=True).values; a = np.where(ok, yy, np.nan); return 100 * float(np.nanmean(np.nanmean(np.where(r > .9, a, np.nan), 1) - np.nanmean(a, 1)))
    true = score(m2); D = np.array([score(m2[:, rng.permutation(len(use))]) for _ in range(200)]); J["random"] = dict(true=round(true, 2), beaten=round(100 * float((D < true).mean()), 1), middle=round(float(np.median(D)), 2), p95=round(float(np.percentile(D, 95)), 2)); print("against 200 random marks with the same habits:", J["random"], flush=True)
    # information: money, and the rule's own buys
    raw_ = C.fav + C.avg; J["as a trade"] = {w: round(float(raw_[g_].mean()) - .4, 2) for w, g_ in {w: (d >= a) & (d <= b) for w, (a, b) in WIN.items()}.items()}; J["average share"] = {w: round(float(C.avg[(d >= a) & (d <= b)].mean()), 2) for w, (a, b) in WIN.items()}; print("ten sessions, favourites after 0.4% costs", J["as a trade"], "| average share without costs", J["average share"])
    tr = pickle.load(open(f"{TOP}/r140/base.pkl", "rb"))["trades"]; tr = tr[(tr.buy >= "2020-02-15")]; cx = {c: j for j, c in enumerate(A["cols"])}; val = []
    for a in tr.itertuples(): i = int(np.searchsorted(A["E"], np.datetime64(a.buy))) - 1; j = cx.get(a.stock[3:], -1); val.append(m[i, j] if i >= 0 and j >= 0 and (pd.Timestamp(a.buy) - e[i]).days <= 6 else np.nan)
    v = np.array(val); net = np.random.default_rng(9).normal(1, 8, len(tr)) if FAKE else 100 * tr.net.values; hi, lo = net[v > .5], net[v <= .5]; J["rebound buys"] = dict(above=[len(hi), round(float(hi.mean()), 2)], below=[len(lo), round(float(lo.mean()), 2)], t=round(float((hi.mean() - lo.mean()) / np.sqrt(hi.var() / len(hi) + lo.var() / len(lo))), 1)); print("the rebound rule's buys with a mark above / below the middle:", J["rebound buys"])
    L = {"1 favourites, 1-1,000": f[w0][0] > 0 and f[w0][1] >= 2.5 and f[w1][0] > 0 and f[w1][1] >= 1, "2 the 200": up(f2) and l2[w0][0] < 0, "3 ranks 1,001-2,000": up(f3) if J["1001-2000"]["n"] >= 200 else None, "4 not luck": J["random"]["beaten"] >= 95, "5 no old acquaintance": J["beside old facts"]["O"][w0][0] > 0 and J["beside old facts"]["O"][w0][1] >= 2, "6 four of five signs": sum(J["signs"][s][w0][0] > 0 for s in SIGN) >= 4, "7 neighbours": sum(up(x) for x in N.values()) >= 6}; J["lines"] = L; print(L); json.dump(J, open(f"{OUT}/rehearsal143.json" if FAKE else f"{HERE}/exam143.json", "w"), indent=0, default=lambda x: bool(x) if isinstance(x, np.bool_) else float(x))


if __name__ == "__main__": t0 = time.time(); globals()[sys.argv[1]](*sys.argv[2:]); print(f"{time.time()-t0:.0f} s")
