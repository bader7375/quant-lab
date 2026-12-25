"""Round 132, step 1: 16 facts from the companies' own filings, on the rows (evening x share) of round 131, each known the evening before.
python3 facts132.py         -> <root>/r132/<design|open>/company.npz      (nothing after 2019 without R131_OPEN=1)"""
import os, sys, json, time, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r131"))
import panel131 as P, facts131 as F, filings132 as R
FACTS = dict(gpa=("quality", 1), cash=("quality", 1), roe=("quality", 1), accr=("quality", -1), dmargin=("quality", 1), sue=("news", 1), sur=("news", 1), react=("news", 1), react4=("news", 1), dshares=("shares", -1), payout=("shares", 1), growth=("shares", -1),
             ep=("price", 1), fcfp=("price", 1), sp=("price", 1), rdp=("price", 1)); ROOT = os.path.join(P.TOP, "r132", P.TAG); D1 = np.timedelta64(1, "D"); LONG = 230      # an account older than about seven and a half months is no longer used
days = lambda a, b: int((b - a) / D1)


def near(D, s0, e0, tol=12):
    """the value whose first and last day lie within `tol` days of the wanted ones (s0 may be None)."""
    b = None
    for (s, e), v in D.items():
        if abs(days(e, e0)) <= tol and (s0 is None or abs(days(s, s0)) <= tol): k = abs(days(e, e0)) + (0 if s0 is None else abs(days(s, s0))); b = (k, v) if b is None or k < b[0] else b
    return None if b is None else b[1]


def ttm(D, E):
    """the last four quarters to E: a full year if filed as such, else last full year + this year so far - the same months of last year."""
    best = None
    for (s, e), v in D.items():
        if abs(days(e, E)) > 3: continue
        n = days(s, e)
        if 350 <= n <= 380: return v
        if 80 <= n <= 290 and (best is None or n > best[0]): best = (n, s, e, v)
    if best is None: return None
    n, s, e, v = best; y = 365 * D1; fy = near({k: x for k, x in D.items() if 350 <= days(*k) <= 380}, s - y, s - D1); p = near({k: x for k, x in D.items() if abs(days(*k) - n) <= 12}, s - y, e - y); return None if fy is None or p is None else fy + v - p


def quarters(D):
    """single quarters: filed as such, or the difference of two running totals of the same year."""
    q = {}; by = {}
    for (s, e), v in D.items():
        n = days(s, e)
        if 80 <= n <= 100: q[e] = v
        if 80 <= n <= 380: by.setdefault(s, []).append((e, v))
    for s, L in by.items():
        L.sort()
        for (e0, v0), (e1, v1) in zip(L, L[1:]):
            if 80 <= days(e0, e1) <= 100 and e1 not in q: q[e1] = v1 - v0
    return q


def surprise(q, E):
    """change against the same quarter a year before, less its usual size, in its usual swings (at least five earlier changes)."""
    e = sorted(q); g = []
    for x in e:
        p = [z for z in e if abs(days(z, x) - 365) <= 12]
        if p: g.append((x, q[x] - q[p[0]]))
    if len(g) < 6 or abs(days(g[-1][0], E)) > 12: return None
    v = np.array([b for _, b in g[-9:]]); s = v[:-1].std(ddof=1); return None if not s > 0 else float(np.clip((v[-1] - v[:-1].mean()) / s, -8, 8))


def company(a):
    """one line per filing day: what an investor could work out that evening."""
    cik, d = a; d = d[d.filed.notna()].sort_values(["filed", "accn"], kind="stable")
    if not len(d): return cik, []
    cur = {}; out = []; top = np.datetime64('1900-01-01'); y = 365 * D1; tags = {**R.FLOW, **R.STOCK}
    filed = d.filed.values.astype("datetime64[D]"); S, E_ = d.start.values.astype("datetime64[D]"), d.end.values.astype("datetime64[D]"); nm, pr, vl = d["name"].values, d.p.values, d.val.values; u = np.flatnonzero(np.r_[True, filed[1:] != filed[:-1], True])
    for i, j in zip(u, u[1:]):
        if np.isnat(filed[i]): continue
        ends = []
        for k in range(i, j):
            if np.isnat(E_[k]) or E_[k] > filed[k] or (nm[k] in R.FLOW and np.isnat(S[k])): continue
            cur.setdefault((nm[k], pr[k]), {})[(S[k], E_[k])] = vl[k]
            if nm[k] in ("assets", "ni", "rev"): ends.append(E_[k])
        if not ends: continue
        E = max(ends); top = max(top, E)
        for D in cur.values():
            for k in [k for k in D if k[1] < top - 1400 * D1]: del D[k]
        if E < top - 3 * D1: continue                                              # a late correction of an older period: noted, but the newest accounts stay the newest
        G = lambda n: [cur[n, p] for p in range(len(tags[n])) if cur.get((n, p))]
        def J(n):                                                              # companies rename their lines (most did in 2018): when no single name gives an answer, the names are joined, the first name first
            L = G(n); o = {}
            for D in L[::-1]: o.update(D)
            return L + [o] if len(L) > 1 else L
        def T(n, e):
            for D in J(n):
                v = ttm(D, e)
                if v is not None: return v
            return None
        def B(n, e):
            for D in G(n):
                v = near(D, None, e)
                if v is not None: return v
            return None
        def SQ(n):
            for D in J(n):
                v = surprise(quarters(D), E)
                if v is not None: return v
            return None
        z = {}; at, a0, eq, e0 = B("assets", E), B("assets", E - y), B("equity", E), B("equity", E - y); rev, rev0 = T("rev", E), T("rev", E - y); gp, gp0 = T("gp", E), T("gp", E - y)
        if gp is None and rev is not None: c = T("cogs", E); gp = None if c is None else rev - c
        if gp0 is None and rev0 is not None: c = T("cogs", E - y); gp0 = None if c is None else rev0 - c
        ni, cfo = T("ni", E), T("cfo", E); cx, rd, bu, is_, dv = (T(n, E) or 0. for n in ("capex", "rd", "buy", "iss", "div"))
        if at and at > 0:
            if gp is not None: z["gpa"] = gp / at
            if cfo is not None: z["cash"] = cfo / at
            if cfo is not None and ni is not None: z["accr"] = (ni - cfo) / at
            if a0 and a0 > 0: z["growth"] = at / a0 - 1
        if ni is not None and eq and eq > 0: z["roe"] = ni / (eq if not e0 or e0 <= 0 else (eq + e0) / 2)
        if None not in (gp, gp0, rev, rev0) and rev > 0 and rev0 > 0: z["dmargin"] = gp / rev - gp0 / rev0
        z["sue"], z["sur"] = SQ("ni"), SQ("rev"); sh = None
        for D in G("shd"):
            for n0, n1 in ((80, 100), (350, 380)):
                X = {k: v for k, v in D.items() if n0 <= days(*k) <= n1 and v > 0}; v1, v0 = near(X, None, E, 5), near(X, None, E - y)
                if v1 and sh is None: sh = v1
                if v1 and v0 and "dshares" not in z: z["dshares"] = v1 / v0 - 1
        cov = None
        for n in ("cover", "out"):
            for D in G(n):
                k = max(D, key=lambda q: q[1])
                if cov is None and D[k] > 0 and days(k[1], filed[i]) < 200: cov = D[k]
        z["n"] = cov if cov and (sh is None or .5 < cov / sh < 2) else sh; z.update(ni=ni, fcf=None if cfo is None else cfo - cx, rev=rev, rd=rd, pay=None if cfo is None else bu + dv - is_); out.append((filed[i], E, z))
    return cik, out


def table():
    from concurrent.futures import ProcessPoolExecutor
    t0 = time.time(); dates, cols, M = P.load("c", "v", "val"); z = np.load(f"{P.DIR}/facts.npz"); ti, si, rk, wk, mk = (z[k] for k in ("ti", "si", "rk", "wk", "mk")); day = dates.values.astype("datetime64[D]"); W = day[wk]; C = R.mine(); A = pickle.load(open(f"{P.TOP}/r132/accounts.pkl", "rb")); SP = json.load(open(f"{P.TOP}/r132/splits.json")); last = np.datetime64(P.END)
    jobs = [(c, A[c][A[c].filed <= P.END]) for c in sorted({C[s] for s in cols if s in C}) if c in A]
    with ProcessPoolExecutor(4) as ex: Z = dict(ex.map(company, jobs, chunksize=8))
    print(len(Z), "companies read,", f"{time.time()-t0:.0f} s", flush=True); N, K = len(cols), len(FACTS); X = np.full((len(wk), N, K), np.nan, "float32"); ix = {k: i for i, k in enumerate(FACTS)}; val, v = M["val"], M["v"]; med = pd.DataFrame(np.where(np.asarray(val) > 0, val, 0.)).rolling(60, min_periods=40).median().values; px = np.asarray(val[wk], "float64") / np.where(np.asarray(v[wk]) > 0, v[wk], np.nan)
    lc = np.log(F.ffill(np.asarray(M["c"], "float32"))); r = np.diff(lc, axis=0, prepend=np.nan); sd = pd.DataFrame(r).rolling(250, min_periods=200).std().values; cm = np.cumsum(mk); Y = pickle.load(open(f"{P.TOP}/r132/days.pkl", "rb"))["days"]; close = (pd.DatetimeIndex(dates).tz_localize("America/New_York") + pd.Timedelta(hours=16)).tz_convert("UTC").tz_localize(None).values
    for j, s in enumerate(cols):
        c = C.get(s)
        if c in Z and Z[c]:
            L = Z[c]; f = np.array([x[0] for x in L]); k = np.searchsorted(f, W, side="left") - 1                          # filed before the evening's day
            for i in np.flatnonzero(k >= 0):
                fd, E, q = L[k[i]]
                if days(E, W[i]) > LONG: continue
                for n in ("gpa", "cash", "roe", "accr", "dmargin", "sue", "sur", "dshares", "growth"):
                    if q.get(n) is not None: X[i, j, ix[n]] = q[n]
                if q["n"] and np.isfinite(px[i, j]):
                    cap = px[i, j] * q["n"] * np.prod([a / b for d0, a, b in SP.get(s, []) if np.datetime64(d0) > fd and b])
                    if not cap > 3 * med[wk[i], j]: continue                               # a company cannot trade a third of itself every day: wrong share count (another class of share), so unknown
                    for n, o in (("ep", "ni"), ("fcfp", "fcf"), ("sp", "rev"), ("rdp", "rd"), ("payout", "pay")):
                        if q[o] is not None and cap > 0: X[i, j, ix[n]] = q[o] / cap
        if Y.get(c):
            t = pd.to_datetime(pd.Series(Y[c]), utc=True).dt.tz_localize(None).values; b = np.searchsorted(close, t, side="right") - 1; b = np.unique(b[(b >= 250) & (b + 2 < len(dates))]); b = b[np.r_[True, np.diff(b) > 30]] if len(b) else b      # last close before the news
            if len(b):
                e = np.clip((lc[b + 2, j] - lc[b, j] - (cm[b + 2] - cm[b])) / (sd[b, j] * np.sqrt(2)), -10, 10); k = np.searchsorted(b + 2, wk, side="right") - 1
                for i in np.flatnonzero(k >= 0):
                    if wk[i] - b[k[i]] <= 75: X[i, j, ix["react"]] = e[k[i]]; g = e[max(0, k[i] - 3):k[i] + 1]; X[i, j, ix["react4"]] = np.nanmean(g) if len(g) >= 3 else np.nan
    os.makedirs(ROOT, exist_ok=True); e = np.searchsorted(wk, ti); T = X[e, si]; np.savez(f"{ROOT}/company.npz", F=T); yr = dates.year.values[ti]; print(f"{time.time()-t0:.0f} s; known share among the 1,000 most traded:"); print(" " * 9 + " ".join(f"{y:5d}" for y in range(2009, dates[-1].year + 1)))
    for k, n in enumerate(FACTS): print(f"{n:9s}" + " ".join(f"{100*np.isfinite(T[(yr == y) & (rk <= 1000), k]).mean():4.0f}%" for y in range(2009, dates[-1].year + 1)))


if __name__ == "__main__": table()
