"""Round 131, step 1: 48 facts of every US share on every fifth evening, each made only from the sessions up to that evening, and what the next weeks brought.
The function `one` reads one share's own last 760 sessions: the same lines run for the history (numba) and for tonight (plain Python).
python3 facts131.py            -> <root>/<design|open>/facts.npz   (rows: share x evening, only shares that could be bought that evening)"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
import panel131 as P
try: from numba import njit, prange
except ImportError:
    prange = range
    def njit(*a, **k): return a[0] if a and callable(a[0]) else (lambda f: f)
# name: (family, direction the published research on complete databases gives: +1 more is better, -1 less is better, 0 not agreed)
FACTS = dict(mom12=("trend", 1), mom6=("trend", 1), echo=("trend", 1), mom3=("trend", 0), resmom=("trend", 1), high52=("trend", 1), hiage=("trend", 1), steady=("trend", 1), ma200=("trend", 1), ma50=("trend", 0), slope=("trend", 1),
             rev5=("dip", -1), rev20=("dip", -1), rev1=("dip", -1), longrev=("dip", -1), z20=("dip", 0), low20=("dip", 0),
             vol250=("calm", -1), vol60=("calm", -1), volratio=("calm", 0), ivol60=("calm", -1), beta=("calm", -1), max5=("calm", -1), skew=("calm", -1), downshare=("calm", 0), worst60=("calm", 0), range20=("calm", 0),
             volshock=("money", 1), voltrend=("money", 0), accum=("money", 0), clv20=("money", 0), pvcorr=("money", 0), volvol=("money", -1),
             ovn20=("night", 0), intra20=("night", 0), ovn250=("night", 0), intra250=("night", 0),
             evret=("news", 1), evage=("news", 0), evavg=("news", 1), evvol=("news", 0),
             season=("group", 1), secmom=("group", 1), secrev=("group", 0), peers5=("group", 1), peers20=("group", 1), peers120=("group", 1), relsec=("group", 0))
OWN = [k for k in FACTS if k not in ("season", "secmom", "secrev", "peers5", "peers20", "peers120", "relsec")]; HZ = (5, 20, 40, 60, 120); WARM = 755


@njit(cache=True, error_model="numpy")
def one(lc, r, m, o, h, l, v, val, t, out):
    """lc: log close, carried over missing days; r: its daily change; m: the market's daily change; o,h,l: open, high, low as logs (nan = unknown); v, val: shares and dollars traded. Fills out[0..40] for evening t (t >= 250)."""
    n0 = max(0, t - 249); nan = np.nan
    lag = lambda k: lc[t - k] if t - k >= 0 else nan
    out[0] = lag(21) - lag(250); out[1] = lag(21) - lag(125); out[2] = lag(125) - lag(250); out[3] = lag(5) - lag(63)
    sr = sm = srm = smm = srr = 0.0; k = 0
    for i in range(n0 + 1, t + 1):
        if r[i] == r[i]: sr += r[i]; sm += m[i]; srm += r[i] * m[i]; smm += m[i] * m[i]; srr += r[i] * r[i]; k += 1
    if k < 200: out[:] = nan; return
    ar, am = sr / k, sm / k; vm = smm / k - am * am; b = (srm / k - ar * am) / vm if vm > 0 else 1.0; vr = max(srr / k - ar * ar, 1e-12); sd = np.sqrt(vr); se = np.sqrt(max(vr - b * b * vm, 1e-12))
    e = 0.0; up = dn = 0; hi = -1e9; hk = t; c3 = 0.0; dd = 0.0
    for i in range(n0 + 1, t + 1):
        x = r[i]
        if x != x: continue
        if i <= t - 21: e += x - b * m[i]; up += x > 0; dn += x < 0
        c3 += (x - ar) ** 3
        if x < 0: dd += x * x
    for i in range(n0, t + 1):
        if lc[i] >= hi: hi = lc[i]; hk = i
    out[4] = e / (se * np.sqrt(229.0)); out[5] = lc[t] - hi; out[6] = -(t - hk); out[7] = (up - dn) / 229.0
    s2 = s5 = 0.0
    for i in range(t - 199, t + 1): s2 += np.exp(lc[i] - lc[t])
    for i in range(t - 49, t + 1): s5 += np.exp(lc[i] - lc[t])
    out[8] = -np.log(s2 / 200); out[9] = -np.log(s5 / 50)
    sx = sy = sxy = syy = 0.0
    for i in range(120): y = lc[t - 119 + i]; sx += i; sy += y; sxy += i * y; syy += y * y
    vx = (120.0 * 120 - 1) / 12; cxy = sxy / 120 - sx / 120 * sy / 120; vy = max(syy / 120 - (sy / 120) ** 2, 1e-12); sl = cxy / vx; out[10] = sl * (cxy * cxy / (vx * vy))
    e1 = r[t] - b * m[t]; e5 = e20 = 0.0
    for i in range(t - 4, t + 1): e5 += r[i] - b * m[i]
    for i in range(t - 19, t + 1): e20 += r[i] - b * m[i]
    out[11] = e5 / (se * np.sqrt(5.0)); out[12] = e20 / (se * np.sqrt(20.0)); out[13] = e1 / se; out[14] = lag(250) - lag(750) if t >= 750 else nan
    s = q = 0.0; lo = 1e9
    for i in range(t - 19, t + 1): s += lc[i]; q += lc[i] * lc[i]; lo = min(lo, lc[i])
    out[15] = (lc[t] - s / 20) / np.sqrt(max(q / 20 - (s / 20) ** 2, 1e-10)); out[16] = lc[t] - lo
    s = q = z = zz = 0.0; w = 1e9
    for i in range(t - 59, t + 1): x = r[i]; s += x; q += x * x; y = x - b * m[i]; z += y; zz += y * y; w = min(w, x)
    v60 = np.sqrt(max(q / 60 - (s / 60) ** 2, 1e-12)); iv = np.sqrt(max(zz / 60 - (z / 60) ** 2, 1e-12)); s = q = 0.0
    for i in range(t - 19, t + 1): s += r[i]; q += r[i] * r[i]
    v20 = np.sqrt(max(q / 20 - (s / 20) ** 2, 1e-12)); a = np.sort(r[t - 20:t + 1])
    out[17] = sd; out[18] = v60; out[19] = v20 / sd; out[20] = iv; out[21] = b; out[22] = (a[-1] + a[-2] + a[-3] + a[-4] + a[-5]) / 5; out[23] = c3 / k / sd ** 3; out[24] = dd / srr; out[25] = w / sd
    s = 0.0; k = 0; cl = 0.0; kc = 0
    for i in range(t - 19, t + 1):
        g = h[i] - l[i]
        if g == g: s += g; k += 1
        if g > 0: cl += (2 * lc[i] - h[i] - l[i]) / g; kc += 1
    out[26] = s / k / sd if k >= 12 else nan
    def mean(x, n):
        s = 0.0; k = 0
        for i in range(t - n + 1, t + 1):
            if x[i] > 0: s += x[i]
            k += 1
        return s / k
    a5, a60, d20, d250 = mean(v, 5), mean(v, 60), mean(val, 20), mean(val, 250); out[27] = np.log(a5 / a60) if a5 > 0 and a60 > 0 else nan; out[28] = np.log(d20 / d250) if d20 > 0 and d250 > 0 else nan
    s = q = 0.0
    for i in range(t - 59, t + 1):
        if val[i] > 0: q += val[i]; s += val[i] if r[i] > 0 else (0.5 * val[i] if r[i] == 0 else 0.0)
    out[29] = s / q if q > 0 else nan; out[30] = cl / kc if kc >= 12 else nan
    n = 0; x1 = y1 = xx = yy = xy = 0.0; z = zz = 0.0; k = 0
    for i in range(t - 59, t + 1):
        if v[i] > 0:
            y = np.log(v[i]); z += y; zz += y * y; k += 1
            if v[i - 1] > 0: g = y - np.log(v[i - 1]); x = r[i]; x1 += x; y1 += g; xx += x * x; yy += g * g; xy += x * g; n += 1
    out[31] = nan
    if n >= 40:
        a1 = xx / n - (x1 / n) ** 2; a2 = yy / n - (y1 / n) ** 2
        if a1 > 0 and a2 > 0: out[31] = (xy / n - x1 / n * y1 / n) / np.sqrt(a1 * a2)
    out[32] = np.sqrt(max(zz / k - (z / k) ** 2, 0)) if k >= 40 else nan
    for q_, n in ((0, 20), (1, 250)):
        g = d = 0.0; k = 0
        for i in range(t - n + 1, t + 1):
            if o[i] == o[i] and abs(o[i] - lc[i - 1]) < .5: g += o[i] - lc[i - 1]; d += lc[i] - o[i]; k += 1
        ok = k >= .8 * n; out[33 + 2 * q_] = g if ok else nan; out[34 + 2 * q_] = d if ok else nan
    tot = 0.0; nq = 0                                         # the busiest day of each quarter stands for the day of the results: what did the price do over that day and the next?
    for w_ in range(4):
        b1 = t - 1 - 63 * w_; b0 = b1 - 62
        if b0 < 61: break
        best = -1.0; bi = -1
        for i in range(b0, b1 + 1):
            if v[i] > 0:
                s = 0.0; k = 0
                for j in range(i - 20, i):
                    if v[j] > 0: s += v[j]
                    k += 1
                x = v[i] / (s / k) if s > 0 else 0.0
                if x > best: best = x; bi = i
        if bi < 0: continue
        y = lc[bi + 1] - lc[bi - 1] - b * (m[bi] + m[bi + 1]); y = y / (se * np.sqrt(2.0)); tot += y; nq += 1
        if w_ == 0: out[37] = y; out[38] = t - bi; out[40] = best
    if nq == 0: out[37] = out[38] = out[40] = nan
    out[39] = tot / nq if nq >= 3 else nan


@njit(cache=True, parallel=True, error_model="numpy")
def many(LC, R, m, O, H, L, V, X, ti, sj, nf):
    out = np.full((len(ti), nf), np.nan, np.float32)
    for k in prange(len(ti)):
        a = np.full(nf, np.nan); j = sj[k]; one(LC[j], R[j], m[j], O[j], H[j], L[j], V[j], X[j], ti[k], a); out[k] = a
    return out


def ffill(a, limit=10):
    x = pd.DataFrame(a).ffill(limit=limit).values; return x


def eligible(c, v, val, big, dates, line=2e6, minage=250, wait=250):
    """could it be bought that evening: 250 sessions of history, traded today, enough money a day (2 million dollars of today, 5% a year less going back), no move above 60% in one day in the last 250 sessions."""
    med = pd.DataFrame(np.where(val > 0, val, 0.)).rolling(60, min_periods=40).median().values.astype("float32"); age = np.isfinite(c).cumsum(0); jump = pd.DataFrame(big.astype("float32")).rolling(wait, min_periods=1).max().values > 0; need = line * .95 ** (2026 - dates.year.values)
    return np.isfinite(c) & (v > 0) & (age >= minage) & (med >= need[:, None]) & ~jump, med


def peers_of(r, el, dates, n=10, win=250, need=200, top=1500, med=None):
    """at every month's last close: the ten shares of the list that moved most like each share in the last 250 sessions (market taken out). Used from the next session on."""
    m = dates.to_period("M"); last = np.flatnonzero(np.r_[m[1:] != m[:-1], False]); out = []
    for t in last:
        if t < win: continue
        j = np.flatnonzero(el[t]); X = r[t - win + 1:t + 1][:, j]; ok = np.isfinite(X).sum(0) >= need; j, X = j[ok], X[:, ok]
        if len(j) < n + 5: continue
        X = np.nan_to_num(X - np.nanmean(X, 1)[:, None]); X = X - X.mean(0); X /= np.sqrt((X ** 2).sum(0)) + 1e-12; Q = (X.T @ X).astype("float32"); np.fill_diagonal(Q, -9); out.append((t, j, j[np.argpartition(-Q, n, axis=1)[:, :n]]))
    return out


def group_facts(lc, r, el, sec, dates, wk):
    """season, sector and look-alikes, on the evenings wk. sec: sector name per share ('?' = unknown)."""
    T, N = lc.shape; o = {}; m = np.nanmean(np.where(el, r, np.nan), 1); m = np.nan_to_num(m); X = np.cumsum(np.nan_to_num(r) - m[:, None], 0).astype("float32"); day = dates.values.astype("datetime64[D]"); have = np.isfinite(lc)
    tot = np.zeros((len(wk), N), "float32"); cnt = np.zeros((len(wk), N), "int16"); d = dates[wk]
    for y in range(1, 11):
        a = (d - pd.DateOffset(years=y)).values.astype("datetime64[D]"); ia = np.searchsorted(day, a, side="right") - 1; ib = np.searchsorted(day, a + np.timedelta64(30, "D"), side="right") - 1; ok = ia >= 0; g = ok[:, None] & have[np.maximum(ia, 0)]; tot += np.where(g, X[np.maximum(ib, 0)] - X[np.maximum(ia, 0)], 0); cnt += g
    o["season"] = np.where(cnt >= 3, tot / np.maximum(cnt, 1), np.nan).astype("float32")
    def back(n): q = np.full((len(wk), N), np.nan, "float32"); g = wk >= n; q[g] = lc[wk[g]] - lc[wk[g] - n]; return np.where(el[wk], q, np.nan)
    r5, r20, r120 = back(5), back(20), back(120); sm, sr = np.full_like(r5, np.nan), np.full_like(r5, np.nan)
    for s in sorted(set(sec) - {"?"}):
        j = np.flatnonzero(sec == s)
        for src, dst in ((r120, sm), (r5, sr)): x = src[:, j]; g = np.isfinite(x); n = g.sum(1)[:, None] - g; dst[:, j] = np.where(n >= 3, (np.nansum(x, 1)[:, None] - np.where(g, x, 0)) / np.maximum(n, 1), np.nan)
    o["secmom"], o["secrev"] = sm, sr; o["relsec"] = r20 - np.nan_to_num(sr) * 0 - np.where(np.isfinite(sm), 0, np.nan); pr = peers_of(r, el, dates); p5, p20, p120 = (np.full_like(r5, np.nan) for _ in range(3)); st = np.array([p[0] for p in pr]) if pr else np.array([], int)
    for i, t in enumerate(wk):
        k = np.searchsorted(st, t) - 1                                       # a list made at a month's last close is used from the next session on
        if k < 0: continue
        _, j, q = pr[k]; p5[i, j] = np.nanmean(r5[i][q], 1); p20[i, j] = np.nanmean(r20[i][q], 1); p120[i, j] = np.nanmean(r120[i][q], 1)
    o["peers5"], o["peers20"], o["peers120"] = p5, p20, p120
    x = np.full_like(r5, np.nan)                                              # 20-session change against the middle of the own sector
    for s in sorted(set(sec) - {"?"}):
        j = np.flatnonzero(sec == s); x[:, j] = r20[:, j] - np.nanmedian(r20[:, j], 1)[:, None]
    o["relsec"] = x; return o


def table(dates, M, sec, line=2e6, step=5, first=260, evenings=None, quiet=False):
    """M: o,h,l,c,v,val,big (sessions x shares) -> rows (evening ti, share si, rank by trading, facts), the list, results."""
    c = np.asarray(M["c"], "float32"); el, med = eligible(c, M["v"], M["val"], M["big"], dates, line); f = ffill(c); lc = np.log(f).astype("float32"); r = np.diff(lc, axis=0, prepend=np.full((1, lc.shape[1]), np.nan, "float32")); r[~np.isfinite(r)] = np.nan
    big = np.where(el, r, np.nan); mk = np.nan_to_num(np.nanmean(big, 1)).astype("float32"); wk = np.arange(first, len(dates), step) if evenings is None else np.asarray(evenings); ei, sj = np.nonzero(el[wk]); ti = wk[ei]
    lg = lambda k: np.log(np.where(np.asarray(M[k]) > 0, M[k], np.nan)).T.astype("float64"); r0 = np.nan_to_num(r)            # a day without a trade is a day without a change
    F = many(np.ascontiguousarray(lc.T.astype("float64")), np.ascontiguousarray(r0.T.astype("float64")), np.broadcast_to(mk.astype("float64"), (lc.shape[1], len(mk))).copy(), np.ascontiguousarray(lg("o")), np.ascontiguousarray(lg("h")), np.ascontiguousarray(lg("l")),
             np.ascontiguousarray(np.nan_to_num(np.asarray(M["v"], "float64")).T), np.ascontiguousarray(np.nan_to_num(np.asarray(M["val"], "float64")).T), ti.astype("int64"), sj.astype("int64"), len(OWN)); F[~np.isfinite(F)] = np.nan
    G = group_facts(lc, r, el, sec, dates, wk); D = {k: F[:, i] for i, k in enumerate(OWN)}; D.update({k: x[ei, sj] for k, x in G.items()}); rk = pd.DataFrame(np.where(el[wk], med[wk], np.nan)).rank(axis=1, ascending=False, method="first").values[ei, sj].astype("float32")
    return dict(ti=ti.astype("int32"), si=sj.astype("int32"), rk=rk, F=np.column_stack([D[k] for k in FACTS]).astype("float32"), wk=wk, mk=mk, el=el, med=med)


def results(dates, M, ti, si):
    """what followed: bought at the next open, sold at the open h sessions later (logs)."""
    o = np.asarray(M["o"], "float32"); c = ffill(np.asarray(M["c"], "float32"), 60); of = np.where(np.isfinite(o), o, c); of = pd.DataFrame(of).bfill(limit=3).values; T = len(dates); Y = np.full((len(ti), len(HZ)), np.nan, "float32"); b = ti + 1
    for q, h in enumerate(HZ): z = b + h; g = z < T; Y[g, q] = np.log(of[z[g], si[g]] / of[b[g], si[g]])
    return Y


def places(F, ti, only=None):
    """each fact as the share's place among the evening's list, -0.5 to 0.5; unknown = the middle (0)."""
    x = pd.DataFrame(F); g = x.groupby(ti); return np.nan_to_num((g.rank(pct=True) - .5 - .5 / g.transform("count").replace(0, np.nan)).values).astype("float32")


def sectors(cols):
    L = json.load(open(os.path.join(P.TOP, "r107", "list111.json"))); return np.array([(L.get(s) or {}).get("sector") or "?" for s in cols])


if __name__ == "__main__":
    t0 = time.time(); dates, cols, M = P.load(); M["big"] = np.load(f"{P.DIR}/big.npy"); sec = sectors(cols); X = table(dates, M, sec); t1 = time.time(); Y = results(dates, M, X["ti"], X["si"]); Q = places(X["F"], X["ti"])
    np.savez(f"{P.DIR}/facts.npz", ti=X["ti"], si=X["si"], rk=X["rk"], F=X["F"], P=Q, Y=Y, wk=X["wk"], mk=X["mk"]); yr = dates.year.values[X["ti"]]; n = pd.Series(1, [yr, X["ti"]]).groupby(level=[0, 1]).size().groupby(level=0).median()
    print(P.TAG, f"{len(X['ti'])} rows, {len(FACTS)} facts, {len(X['wk'])} evenings {dates[X['wk'][0]].date()} to {dates[X['wk'][-1]].date()} | facts {t1-t0:.0f} s, all {time.time()-t0:.0f} s"); print("shares on an evening:", {int(y): int(n[y]) for y in n.index if y % 5 == 0 or y == n.index[-1]})
    print("known share of each fact, 1990 / 2019:", {k: (round(float(np.isfinite(X['F'][yr == 1990, i]).mean()), 2), round(float(np.isfinite(X['F'][yr == 2019, i]).mean()), 2)) for i, k in enumerate(FACTS) if np.isfinite(X["F"][yr == 1990, i]).mean() < .97}); print("sector known:", round(float((sec != "?").mean()), 2))
