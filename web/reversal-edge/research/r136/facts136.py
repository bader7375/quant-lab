"""Round 136, step 1: what is known about a share's swings in the evening, and how far it went afterwards.
R131_OPEN=1 is needed for prices after 2019 (r131/open); without it only r131/design (to 31 December 2019) is read.
python3 facts136.py            -> <root>/r136/<design|open>/rows.npz (evening x share, the 1,000 most traded, every fifth evening from 2005) and reports.npz (how far the reports came from the expected day)
python3 facts136.py cut        the cut-data test: five evenings rebuilt from tables cut at that evening must be the same"""
import os, sys, json, time, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", "../r132", "../r133")]
import panel131 as P
from facts131 import eligible, ffill
ROOT = os.path.join(P.TOP, "r136", P.TAG); START, FIRST = "2001-06-01", "2005-01-03"; WIN = (5, 10, 21, 63, 250); HZ = (5, 10, 21, 42); MORE = (7, 15, 30); TIMES = tuple(sorted(HZ + MORE)); XS = (.05, .10, .15, .20); CAP = .35; LOOK, LATE, FIFTY = 400, 110, 100.
GK = 2 * np.log(2) - 1
SHUT = "2026-12-25 2027-01-01 2027-01-18 2027-02-15 2027-03-26 2027-05-31 2027-06-18 2027-07-05 2027-09-06 2027-11-25 2027-12-24".split()


def cum(x): return np.vstack([np.zeros((1,) + x.shape[1:], x.dtype), np.cumsum(x, 0)])


def back(C, k):
    """sum of the last k sessions from a running total; the first rows use what there is."""
    T = len(C) - 1; a = np.maximum(np.arange(1, T + 1) - k, 0); return C[1:] - C[a]


def dayvar(o, h, l, c, lc):
    """the swing of one day: (overnight move)^2 + the part of the session from open, high, low, close (Garman-Klass). Without an open or a range: the move from close to close, squared."""
    pc = np.vstack([np.full((1, lc.shape[1]), np.nan), lc[:-1]]); f = lambda x: np.log(np.where(x > 0, x, np.nan)); lo, lh, ll = f(o), f(h), f(l); lk = np.where(np.isfinite(c), lc, np.nan)
    g = lo - pc; r = lk - pc; s = np.maximum(.5 * (lh - ll) ** 2 - GK * (lk - lo) ** 2, 0.); v = np.where(np.isfinite(g + s), g * g + s, r * r); return np.minimum(v, CAP ** 2), np.minimum(np.where(np.isfinite(g), g * g, 0.), CAP ** 2), r


def calendar(dates):
    d = pd.bdate_range(dates[-1] + pd.Timedelta(days=1), dates[-1] + pd.Timedelta(days=420)); d = d[~d.isin(pd.to_datetime(SHUT))]; return np.r_[dates.values, d.values].astype("datetime64[D]")


def reports(dates, cols, ext=None):
    """per share the sessions of its results (first close after the arrival), and for every evening the session on which the next one is expected: last year's report of the same quarter + 52 weeks."""
    from facts133 import sessions; import filings132 as R
    D = pickle.load(open(f"{P.TOP}/r133/reports.pkl", "rb")); C = R.mine(); T = len(dates); ext = calendar(dates) if ext is None else ext; O = {}
    for j, s in enumerate(cols):
        x = D.get(C.get(s))
        if x is None: continue
        k = np.unique(sessions(dates, x[0][x[2]])); k = k[k < T]
        if len(k): O[j] = k
    return O, ext


def expected(k, dates, ext):
    """for the reports k of one share: the expected session of the report that follows each of them (known on the evening of report i)."""
    d = ext[k]; A = d + np.timedelta64(364, "D"); out = np.empty(len(k), "int64")
    for i in range(len(k)):
        c = A[:i + 1]; c = c[(c > d[i] + np.timedelta64(40, "D")) & (c <= d[i] + np.timedelta64(150, "D"))]; out[i] = np.searchsorted(ext, c.min() if len(c) else d[i] + np.timedelta64(91, "D"))
    return out


def splitfactor(dates, cols):
    """true price of an evening = price in today's shares x the splits that came later."""
    S = json.load(open(f"{P.TOP}/r132/splits.json")); F = np.ones((len(dates), len(cols)), "float32"); d = dates.values.astype("datetime64[D]")
    for j, s in enumerate(cols):
        for day, a, b in S.get(s) or []:
            if a and b: F[d < np.datetime64(day), j] *= a / b
    return F


def z60(r, k, sd):
    x = pd.DataFrame(r).rolling(k, min_periods=max(1, int(.8 * k))).sum().values; l = np.full_like(sd, np.nan); l[k:] = sd[:-k]; return x / (l * np.sqrt(k))


def build(dates, cols, M, evenings, rep=None, big=None, outcomes=True, step_list=None):
    """all facts of the given evenings (positions in dates). Nothing after an evening is used for its facts."""
    o, h, l, c = (np.asarray(M[k], "float64") for k in ("o", "h", "l", "c")); T, N = c.shape; lc = np.log(ffill(c, 10)); v, g2, r = dayvar(o, h, l, c, lc); ok = np.isfinite(v); v0 = np.where(ok, v, 0.)
    if step_list is None: el, med = eligible(np.asarray(M["c"]), np.asarray(M["v"]), np.asarray(M["val"]), big, dates)
    else: el, med = step_list
    rc = np.clip(np.where(np.isfinite(c), np.diff(lc, axis=0, prepend=np.full((1, N), np.nan)), np.nan), -.25, .25); sd = pd.DataFrame(rc).rolling(60, min_periods=40).std().values
    rk = pd.DataFrame(np.where(el, med, np.nan)).rank(axis=1, ascending=False, method="first").values; busy = pd.DataFrame(np.where(rk <= 1000, np.log(np.where(med > 0, med, np.nan)) + .5 * np.log(np.where(sd > 0, sd, np.nan)), np.nan)).rank(axis=1, ascending=False, method="first").values
    pos = np.full(T, -1); pos[evenings] = np.arange(len(evenings)); ei, si = np.nonzero(rk[evenings] <= 1000); ti = np.asarray(evenings)[ei]; X = {}; pick = lambda A: A[ti, si].astype("float32"); L = busy <= 200
    # days of results
    G = np.zeros((T, N), bool); n4 = np.zeros((T, N), "int16"); e4 = np.zeros((T, N), "float32"); last = np.full((T, N), -10 ** 6, "int32"); exp = np.full((T, N), -10 ** 6, "int32"); err = []; Cv, Cn = cum(v0), cum(ok.astype("float32")); known_rep, ext = rep if rep is not None else ({}, None)
    for j, k in known_rep.items():
        G[k, j] = True; G[np.minimum(k + 1, T - 1), j] = True
    CQ, NQ = cum(np.where(G, 0., v0)), cum((ok & ~G).astype("float32")); q63 = np.sqrt(np.where(back(NQ, 63) >= 30, back(CQ, 63) / np.maximum(back(NQ, 63), 1), np.nan))
    allrep = []
    for j, k in known_rep.items():
        x = expected(k, dates, ext); prev = np.maximum(k - 1, 0); b = q63[prev, j]; done = k + 1 < T; w = np.where(done & (k > 0) & np.isfinite(b) & (b > 0), (v0[k, j] + v0[np.minimum(k + 1, T - 1), j]) / np.where(b > 0, b, 1.) ** 2, np.nan); w = np.minimum(w, FIFTY); g = np.isfinite(w); a, y = np.zeros(T), np.zeros(T); np.add.at(a, (k + 1)[g], 1); np.add.at(y, (k + 1)[g], w[g])
        A, Y = np.r_[0, np.cumsum(a)], np.r_[0, np.cumsum(y)]; f = np.maximum(np.arange(1, T + 1) - LOOK, 0); n4[:, j] = A[1:] - A[f]; e4[:, j] = Y[1:] - Y[f]; last[k, j] = k; last[:, j] = np.maximum.accumulate(last[:, j]); exp[k, j] = x
        q = np.where(exp[:, j] > -10 ** 6, np.arange(T), 0); exp[:, j] = exp[np.maximum.accumulate(q), j]
        for i in range(1, len(k)):
            if k[i] - k[i - 1] <= LATE: err.append((k[i], k[i] - x[i - 1], j))
        allrep += [(t + 1, z) for t, z in zip(k[g], w[g])]
    kn = (n4 >= 2) & (np.arange(T)[:, None] - last <= LATE) & (exp > -10 ** 6); X["known"] = pick(kn); X["u"] = np.where(kn[ti, si], exp[ti, si] - ti, np.nan).astype("float32"); X["n4"] = pick(n4); X["e4"] = pick(e4)
    # swings: q = quiet days only, p = every day; m, mp = the middle share of the busy list
    for nm, C, K in (("q", CQ, NQ), ("p", Cv, Cn)):
        for k in WIN:
            n = back(K, k); a = np.sqrt(np.where(n >= max(2, .6 * k), back(C, k) / np.maximum(n, 1), np.nan)); a = np.log(np.maximum(a, 1e-4)); X[f"{nm}{k}"] = pick(a); m = np.nanmedian(np.where(L[evenings], a[evenings], np.nan), 1); X[("m" if nm == "q" else "mp") + str(k)] = m[ei].astype("float32")
    # ten more facts
    z = [z60(rc, k, sd) for k in (3, 10, 20, 60)]; S = (z[1] + z[2] + z[3]) / 3; X["z3"], X["S"], X["absS"] = pick(z[0]), pick(S), np.abs(pick(S)); X["sd60"] = pick(np.log(np.maximum(sd, 1e-4))); X["dd"] = pick(lc - pd.DataFrame(lc).rolling(250, min_periods=200).max().values); del z, S
    X["price"] = np.log(np.maximum(pick(np.exp(lc)) * splitfactor(dates, cols)[ti, si], .1)).astype("float32"); mm = np.nanmedian(np.where(L[evenings], np.log(np.where(med[evenings] > 0, med[evenings], np.nan)), np.nan), 1); X["money"] = (np.log(np.maximum(pick(med), 1.)) - mm[ei]).astype("float32")
    r1 = np.where(np.isfinite(rc), rc, 0.); n = np.maximum(back(cum(np.isfinite(rc).astype("float32")), 250), 1); X["jump"] = pick(np.log(np.maximum(np.sqrt(back(cum(r1 * r1), 250) / n), 1e-5) / np.maximum(1.2533 * back(cum(np.abs(r1)), 250) / n, 1e-5))); X["night"] = pick(back(cum(np.where(ok, g2, 0.)), 63) / np.maximum(back(Cv, 63), 1e-9))
    av = np.where(L & np.isfinite(rc), rc, 0.).sum(1) / np.maximum((L & np.isfinite(rc)).sum(1), 1)
    for k in (21, 63): X[f"i{k}"] = np.log(np.maximum(pd.Series(av).rolling(k, min_periods=int(.8 * k)).std().values, 1e-4))[ti].astype("float32")
    O = dict(ti=ti.astype("int32"), si=si.astype("int32"), busy=np.where(np.isfinite(busy[ti, si]), busy[ti, si], 9999).astype("int16"))
    if outcomes:
        lf = np.log(ffill(c, 60)); Ch = np.where(np.isfinite(h) & (h > 0), np.log(np.where(h > 0, h, 1.)), lf); Cl = np.where(np.isfinite(l) & (l > 0), np.log(np.where(l > 0, l, 1.)), lf); lk = lc[ti, si]
        for k in TIMES:
            e = ti + k; w = e < T; a = np.full(len(ti), np.nan, "float32"); a[w] = np.exp(lf[e[w], si[w]] - lk[w]) - 1; O[f"R{k}"] = a; lo = pd.DataFrame(Cl).rolling(k, min_periods=1).min().values; hi = pd.DataFrame(Ch).rolling(k, min_periods=1).max().values; a = np.full(len(ti), np.nan, "float32"); a[w] = np.exp(np.minimum(lo[e[w], si[w]], lf[e[w], si[w]]) - lk[w]) - 1; O[f"lo{k}"] = a; a = np.full(len(ti), np.nan, "float32"); a[w] = np.exp(np.maximum(hi[e[w], si[w]], lf[e[w], si[w]]) - lk[w]) - 1; O[f"hi{k}"] = a
            a = np.full(len(ti), np.nan, "float32"); n = Cn[np.minimum(e + 1, T), si] - Cn[ti + 1, si]; y = Cv[np.minimum(e + 1, T), si] - Cv[ti + 1, si]; w2 = w & (n >= .6 * k); a[w2] = .5 * np.log(np.maximum(y[w2] / n[w2], 1e-8)); O[f"y{k}"] = a
            gc = cum(np.where(G, 1, 0).astype("int16")); O[f"rep{k}"] = np.where(w, gc[np.minimum(e + 1, T), si] - gc[np.minimum(ti + 1, T), si], 0).astype("int8")
        for k in HZ:                                                                          # yardstick H: how often it broke the level in its last 500 finished windows
            R = np.full((T, N), np.nan); R[k:] = np.exp(lf[k:] - lf[:-k]) - 1; fin = np.isfinite(R); n = back(cum(fin.astype("float32")), 500); X[f"hn{k}"] = pick(n)
            for x in XS:
                for sd_, B in (("d", R < -x), ("u", R > x)): X[f"h{sd_}{k}_{int(100*x)}"] = pick(back(cum((B & fin).astype("float32")), 500))
    return O, X, np.array(sorted(err), "int32").reshape(-1, 3), np.array(sorted(allrep), "float64").reshape(-1, 2)


def tables(last=None):
    dates, cols, M = P.load(); big = np.load(f"{P.DIR}/big.npy", mmap_mode="r"); a = int(np.searchsorted(dates.values, np.datetime64(START))); b = len(dates) if last is None else last + 1; return dates[a:b], cols, {k: np.asarray(M[k][a:b]) for k in M}, np.asarray(big[a:b]), a


def main():
    t0 = time.time(); dates, cols, M, big, a = tables(); rep = reports(dates, cols); f = int(np.searchsorted(dates.values, np.datetime64(FIRST))); ev = np.arange(f, len(dates), 5); print(f"tables {time.time()-t0:.0f} s, {len(rep[0])} shares with reports", flush=True)
    O, X, err, w = build(dates, cols, M, ev, rep, big); os.makedirs(ROOT, exist_ok=True); np.savez(f"{ROOT}/rows.npz", dates=dates.values.astype("datetime64[D]"), cols=np.array(cols), names=np.array(list(X)), X=np.column_stack([X[k] for k in X]).astype("float32"), **O); np.savez(f"{ROOT}/reports.npz", err=err, worth=w)
    d = dates.values[O["ti"]]; b = O["busy"] <= 200; print(P.TAG, len(O["ti"]), "rows,", len(ev), "evenings,", f"{b.sum()} on the busy list; report dates known for {np.mean(X['known'][b]):.0%} of them; a normal day of the middle busy share {100*np.exp(np.median(X['p63'][b])):.1f}% | {time.time()-t0:.0f} s")
    e = err[:, 1]; print("reports:", len(err), "| came within 1 session of the expected day", f"{np.mean(np.abs(e) <= 1):.0%}, within 3 {np.mean(np.abs(e) <= 3):.0%}, within 5 {np.mean(np.abs(e) <= 5):.0%}, more than 10 away {np.mean(np.abs(e) > 10):.0%}; two report days are worth {np.median(w[:, 1]):.1f} (middle) and {w[:, 1].mean():.1f} (mean) normal days")


def cut(n=5):
    t0 = time.time(); z = np.load(f"{ROOT}/rows.npz"); dates, cols, M, big, a = tables(); names = list(z["names"]); ev = np.unique(z["ti"]); rng = np.random.default_rng(136); bad = 0; worst = 0.; seen = 0
    for t in sorted(rng.choice(ev[100:], n, replace=False)):
        g0 = max(0, t - 900); s = slice(g0, t + 1); d = dates[s]; m = {k: M[k][s] for k in M}; dd, cc, MM, BB, _ = dates[:t + 1], cols, {k: M[k][:t + 1] for k in M}, big[:t + 1], 0; el, med = eligible(MM["c"], MM["v"], MM["val"], BB, dd)
        rep = reports(d, cols, ext=np.r_[calendar(dates)[g0:]]); O, X, *_ = build(d, cols, m, np.array([len(d) - 1]), rep, None, outcomes=False, step_list=(el[s], med[s])); w = z["ti"] == t; A = z["X"][w]; assert (z["si"][w] == O["si"]).all() and (z["busy"][w] == O["busy"]).all()
        for q, k in enumerate(names):
            if k[0] == "h": continue
            x, y = A[:, q], X[k]; e = np.isfinite(x) != np.isfinite(y); dlt = np.where(np.isfinite(x) & np.isfinite(y), np.abs(x - y), 0.); bad += int(e.sum() + (dlt > 1e-3).sum()); worst = max(worst, float(dlt.max())); seen += len(x)
            if e.sum() + (dlt > 1e-3).sum(): print(str(d[-1])[:10], k, int(e.sum()), int((dlt > 1e-3).sum()), float(dlt.max()))
    print(f"cut-data test: {n} evenings, {seen} figures, {bad} different, largest difference {worst:.1e} | {time.time()-t0:.0f} s"); sys.exit(int(bad > 0))


if __name__ == "__main__": cut() if sys.argv[1:] == ["cut"] else main()
