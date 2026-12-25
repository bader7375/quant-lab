"""Round 136, second attempt: the same formula, a repaired tail table (four levels of wildness, made anew every quarter).
python3 second136.py old               facts of 1985-2004 (no reports)     -> <root>/r136/old/rows.npz, then: python3 second136.py teachold
R131_OPEN=1 python3 second136.py choose     the six versions on 2010-19     -> choose136.json
R131_OPEN=1 python3 second136.py exam       the fresh exam 1994-2004, and 2020-26 marked "already seen"     -> second136.json"""
import os, sys, json, time, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", ".")]
import learn136 as N, judge136 as J, facts136 as F
HZ = N.HZ; NB, BINS, LOW = N.NB, N.BINS, N.LOW; LEVELS = np.log([.012, .022, .040, .070]); OLD = os.path.join(F.P.TOP, "r136", "old"); VERS = [(k, l) for k in (99, 4, 2) for l in ("all", "busy")]; HI = [(.8, .9), (.9, .95), (.95, .98), (.98, 1.0001)]


def hats(s):
    x = np.clip(s, LEVELS[0], LEVELS[-1]); W = np.zeros((len(LEVELS), len(x))); i = np.clip(np.searchsorted(LEVELS, x, side="right") - 1, 0, len(LEVELS) - 2); f = (x - LEVELS[i]) / (LEVELS[i + 1] - LEVELS[i]); n = np.arange(len(x)); W[i, n] = 1 - f; W[i + 1, n] = f; return W


def near(h):
    if h in HZ: return h, h, 0.
    h = min(max(h, HZ[0]), HZ[-1]); a = max(k for k in HZ if k <= h); b = min(k for k in HZ if k >= h); return a, b, float((np.log(h) - np.log(a)) / (np.log(b) - np.log(a))) if b > a else 0.


class Book:
    """everything the forecasts of a data set need: the formula of each year (taught on earlier years), its expected swings, and per evening the counts from which any tail table can be added up."""
    def __init__(s, D, years, m0=10.):
        s.D = D; s.cal = {}; s.b = {}; s.sig = {h: np.full(len(D.ti), np.nan) for h in F.TIMES}; s.p = {h: np.zeros(len(D.ti)) for h in F.TIMES}; s.ev = np.unique(D.ti); s.row = np.searchsorted(s.ev, D.ti)
        for y in years:
            G, m = N.calendar_table(D, y); m = m if np.isfinite(m) else m0; s.cal[y] = (G, m); tr = D.before(y); te = np.flatnonzero(D.year == y); ln = {}
            for h in HZ: A = N.matrix(D, "A", N.load_of(D, G, m, h)[0]); s.b[y, h] = N.line(A[tr], D.z[f"y{h}"].astype("float64")[tr]); ln[h] = A[te] @ s.b[y, h]
            for h in F.TIMES: a, b, w = near(h); s.sig[h][te] = ln[a] if not w else (1 - w) * (N.matrix(D, "A", N.load_of(D, G, m, h)[0])[te] @ s.b[y, a]) + w * (N.matrix(D, "A", N.load_of(D, G, m, h)[0])[te] @ s.b[y, b]); s.p[h][te] = N.inside(G, D.col("u").astype("float64")[te], h)
        s.H = {}

    def counts(s, h, lst, kind="R"):
        if (h, lst, kind) in s.H: return s.H[h, lst, kind]
        D = s.D; r = D.z[f"{kind}{h}"]; g = np.isfinite(s.sig[h]) & np.isfinite(r) & (r > -1) & (D.busy if lst == "busy" else True); z = np.log1p(r[g].astype("float64")) / (np.exp(s.sig[h][g]) * np.sqrt(h)); b = np.clip(((z - BINS[0]) / .05).astype(int), 0, NB - 1); W = hats(s.sig[h][g]); E = len(s.ev); O = np.zeros((E, 2, len(LEVELS), NB), "float32")
        for i, w in enumerate((1 - s.p[h][g], s.p[h][g])):
            for j in range(len(LEVELS)): O[:, i, j] = np.bincount(s.row[g] * NB + b, w * W[j], E * NB).reshape(E, NB)
        s.H[h, lst, kind] = O; return O

    def table(s, h, t0, k, lst, kind="R"):
        """the tail table made on session t0 from the forecasts of the k years before (their results known by then)."""
        O = s.counts(h, lst, kind); g = (s.ev <= t0 - N.GAP) & (s.ev > t0 - N.GAP - 252 * k); C = O[g].sum(0); every = C.sum((0, 1)); T = np.empty((2, len(LEVELS), NB + 1))
        for i in range(2):
            for j in range(len(LEVELS)):
                c = C[i, j] if C[i, j].sum() >= 500 else C[:, j].sum(0) if C[:, j].sum() >= 500 else every; T[i, j] = np.r_[0, np.cumsum(c)] / c.sum()
        return T


def below(T, z, p, s):
    x = np.clip((z - BINS[0]) / .05, 0, NB - 1e-9); i = x.astype(int); f = x - i; W = hats(s); o = 0.
    for a, w in enumerate((1 - p, p)):
        for j in range(len(LEVELS)): o = o + w * W[j] * (T[a, j][i] * (1 - f) + T[a, j][i + 1] * f)
    return o


def promises(B, rows, times, xs, k, lst, kind="R"):
    """-> cells, chance broken, broken or not. The table is made anew every quarter."""
    D = B.D; C = [(h, x, s) for h in times for x in xs for s in "du"]; Q = np.full((len(rows), len(C)), np.nan); Y = np.full_like(Q, np.nan); per = D.dates.to_period("Q"); first = {q: int(np.argmax(per == q)) for q in per.unique()}; qr = per[D.ti[rows]]
    for q in qr.unique():
        i = np.flatnonzero(qr == q); g = rows[i]; t0 = first[q]
        for h in times:
            a, b, w = near(h); s = B.sig[h][g]; p = B.p[h][g]; T = {(u, kd): B.table(u, t0, k, lst, kd) for u in {a, b} for kd in ({"R"} if kind == "R" else {"lo", "hi"})}
            for c, (hh, x, sd) in enumerate(C):
                if hh != h: continue
                kd = "R" if kind == "R" else "lo" if sd == "d" else "hi"; z = np.log(1 - x if sd == "d" else 1 + x) / (np.exp(s) * np.sqrt(h)); v = below(T[a, kd], z, p, s); v = v if not w else (1 - w) * v + w * below(T[b, kd], z, p, s); Q[i, c] = v if sd == "d" else 1 - v
    for c, (h, x, sd) in enumerate(C): r = D.z[f"R{h}" if kind == "R" else f"{'lo' if sd == 'd' else 'hi'}{h}"][rows]; Y[:, c] = np.where(np.isfinite(r), (r < -x) if sd == "d" else (r > x), np.nan)
    return C, np.clip(Q, LOW, 1 - LOW), Y


def distance(Q, Y, yr, years):
    """the choice's measure: per year and group of promises, both sides together: |came true - promised|, in points."""
    O = []
    for y in years:
        p, q = (1 - Q[yr == y]).ravel(), (1 - Y[yr == y]).ravel(); k = np.isfinite(q); p, q = p[k], q[k]
        for a, b in HI: g = (p >= a) & (p < b); O.append(abs(100 * float(q[g].mean() - p[g].mean())) if g.sum() >= 200 else np.nan)
    return float(np.nanmean(O))


def choose():
    t0 = time.time(); D = N.Data(); D.busy &= True; B = Book(D, range(2007, 2020)); print(f"formula taught, {time.time()-t0:.0f} s", flush=True); rows = np.flatnonzero(D.busy & (D.year >= 2010) & (D.year <= 2019)); yr = D.year[rows]; sig = np.load(f"{N.ROOT}/sig_A.npz")["s"]; O = {}
    Z = N.yardsticks(D, range(2010, 2020), N.CELLS)[0][2][rows]; P0 = N.chances(D, sig, range(2010, 2020), N.CELLS)[rows]; Y = N.broke(D, N.CELLS)[rows]; mark = lambda Q: float(np.mean(np.nanmean(J.loss(Q, Y), 0) / np.nanmean(J.loss(Z, Y), 0))); O["old table"] = [round(mark(P0), 4), round(distance(P0, Y, yr, range(2010, 2020)), 2)]; print("old table: mark %.4f, distance %.2f points" % tuple(O["old table"]))
    for k, l in VERS: _, Q, _ = promises(B, rows, HZ, F.XS, k, l); O[f"{k}|{l}"] = [round(mark(Q), 4), round(distance(Q, Y, yr, range(2010, 2020)), 2)]; print(f"last {k} years, {l:4s}: mark %.4f, distance %.2f points" % tuple(O[f"{k}|{l}"]), f"| {time.time()-t0:.0f} s", flush=True)
    ok = {v: O[v] for v in O if v != "old table" and O[v][0] <= O["old table"][0] + .002}; best = min(x[1] for x in ok.values()); pick = next(f"{k}|{l}" for k, l in VERS if f"{k}|{l}" in ok and ok[f"{k}|{l}"][1] <= best + .05); O["pick"] = pick; print("chosen:", pick); json.dump(O, open(os.path.join(HERE, "choose136.json"), "w"), indent=1)


def old():
    t0 = time.time(); dates, cols, M = F.P.load(); big = np.load(f"{F.P.DIR}/big.npy", mmap_mode="r"); a, b = (int(np.searchsorted(dates.values, np.datetime64(x))) for x in ("1983-06-01", "2005-04-15")); s = slice(a, b); d = dates[s]; ev = np.arange(int(np.searchsorted(d.values, np.datetime64("1985-01-02"))), len(d), 5)
    O, X, *_ = F.build(d, cols, {k: np.asarray(M[k][s]) for k in M}, ev, None, np.asarray(big[s])); os.makedirs(OLD, exist_ok=True); np.savez(f"{OLD}/rows.npz", dates=d.values.astype("datetime64[D]"), cols=np.array(cols), names=np.array(list(X)), X=np.column_stack([X[k] for k in X]).astype("float32"), **O); np.savez(f"{OLD}/reports.npz", err=np.zeros((0, 3), "int32"), worth=np.zeros((0, 2)))
    y = d.year.values[O["ti"]]; print(len(O["ti"]), "rows;", {int(k): int((y == k).sum() / 50) for k in (1986, 1990, 1994, 1998, 2004)}, "shares an evening;", f"{time.time()-t0:.0f} s")


def lines(B, k, lst, win, L=None, tag=""):
    """lines 1, 2, 3 and 5 on one data set. win: name -> (first year, last year), the whole window first."""
    D = B.D; big, late = list(win); yrs = range(win[big][0], win[big][1] + 1); O = {}; R = {}; rows = np.flatnonzero(D.busy & np.isin(D.year, yrs)); C, Q, Y = promises(B, rows, HZ, F.XS, k, lst); yr = D.year[rows]; w = {n: (yr >= a) & (yr <= b) for n, (a, b) in win.items()}
    def honest(C, Q, Y, g, limit, label):
        ok = {}
        for s in "du": c = np.array([x[2] == s for x in C]); r = J.honest(Q, Y, g, c, J.GROUPS); ok[s] = all(t >= q - limit for a, _, n, q, t in r if n >= 500 and a >= .8); O[f"{label}|{s}"] = r; print(f"      {'floors  ' if s == 'd' else 'ceilings'} {label}: " + J.say(r))
        return ok
    print(f"\n== {tag}: {len(rows)} cases, {len(np.unique(D.ti[rows]))} evenings"); a = {n: honest(C, Q, Y, g, 2., f"line 1, {n}") for n, g in w.items()}; R["1 floors"] = all(v["d"] for v in a.values()); R["1 ceilings"] = all(v["u"] for v in a.values())
    (Bq, Hq, Z), YY = N.yardsticks(D, yrs, N.CELLS); full = np.full((len(D.ti), len(C)), np.nan, "float32"); full[rows] = Q; g0 = {n: D.busy & (D.year >= a) & (D.year <= b) for n, (a, b) in win.items()}; ok = weak = True
    print("      marks: " + "   ".join(f"{nm} " + ", ".join(f"{n} {J.scores(D, g, P, YY, Z)[0]:.4f}" for n, g in g0.items()) for nm, P in (("repaired", full), ("bell curve", Bq), ("own past", Hq))))
    for nm, P in (("B", Bq), ("H", Hq)):
        for s in "du":
            r = {n: J.better(D, g, full, P, YY, Z, s) for n, g in g0.items()}; ok &= r[big][0] > 0 and r[big][1] >= 2 and r[late][0] > 0; weak &= all(x[0] > 0 for x in r.values()); c = J.DOWN if s == "d" else ~J.DOWN; d = np.nanmean((J.loss(P[g0[big]][:, c], YY[g0[big]][:, c]) - J.loss(full[g0[big]][:, c], YY[g0[big]][:, c])), 1); mon = pd.Series(d).groupby(D.dates.values[D.ti[g0[big]]].astype("datetime64[M]")).mean(); O[f"better {nm}{s}"] = {n: [round(a, 4), round(t, 1)] for n, (a, t) in r.items()} | {"months": [int((mon > 0).sum()), len(mon)]}; print(f"      line 2, better than {nm}, {'floors' if s == 'd' else 'ceilings'}: " + ", ".join(f"{n} {a:+.4f} (t {t:.1f})" for n, (a, t) in r.items()) + f"; in {(mon > 0).sum()} of {len(mon)} months")
    R["2 better than both"] = bool(ok); R["2 weak (above 0 everywhere)"] = bool(weak); ok = True
    for s in "du":
        c = C.index((21, .10, s)); f = pd.DataFrame(dict(t=D.ti[rows], q=Q[:, c], y=Y[:, c])).dropna(); f["k"] = f.groupby("t").q.rank(method="first"); f["yr"] = D.dates.year.values[f.t]
        for n, (a, b) in win.items(): g = (f.yr >= a) & (f.yr <= b); x, y, z = 100 * f.y[g & (f.k <= 20)].mean(), 100 * f.y[g].mean(), 100 * f.q[g & (f.k <= 20)].mean(); O[f"sort {s} {n}"] = [round(x, 1), round(y, 1), round(z, 1)]; ok &= x < .5 * y; print(f"      line 3, {'floor' if s == 'd' else 'ceiling'} 10%, 21 sessions, {n}: the 20 safest broke {x:.1f} of 100 (promised {z:.1f}), all {y:.1f}")
    R["3 it sorts"] = bool(ok); C5, Q5, Y5 = promises(B, rows, F.MORE, (.07, .12), k, lst); a = {n: honest(C5, Q5, Y5, g, 2., f"line 5, other times, {n}") for n, g in w.items()}; o = np.flatnonzero(~D.busy & (D.z["busy"] <= 1000) & np.isin(D.year, yrs)); o = o[(D.ti[o] - D.ti[o].min()) % 15 == 0]; C6, Q6, Y6 = promises(B, o, HZ, F.XS, k, lst); b = {n: honest(C6, Q6, Y6, (D.year[o] >= p) & (D.year[o] <= q), 2., f"line 5, other shares, {n}") for n, (p, q) in win.items()}
    R["5 floors"] = all(v["d"] for v in list(a.values()) + list(b.values())); R["5 ceilings"] = all(v["u"] for v in list(a.values()) + list(b.values())); O["years"] = {}
    for y in yrs:
        r = []
        for s in "du":
            c = np.array([x[2] == s for x in C]); p, q = (1 - Q[yr == y][:, c]).ravel(), (1 - Y[yr == y][:, c]).ravel(); v = np.isfinite(q)
            for a_, b_ in HI: g = v & (p >= a_) & (p < b_); r.append([int(g.sum()), round(100 * float(p[g].mean()), 1), round(100 * float(q[g].mean()), 1)] if g.sum() >= 200 else None)
        O["years"][int(y)] = r
    print("      by year, came true - promised, promises of 80-90 (floors, ceilings): " + "  ".join(f"{y} {(r[0][2]-r[0][1]) if r[0] else 0:+.0f}/{(r[4][2]-r[4][1]) if r[4] else 0:+.0f}" for y, r in O["years"].items())); print("      " + "  ".join(f"{'HOLDS' if v else 'FAILS'} {q}" for q, v in R.items())); O["lines"] = {q: bool(v) for q, v in R.items()}; return O


def exam():
    t0 = time.time(); k, l = json.load(open(os.path.join(HERE, "choose136.json")))["pick"].split("|"); k = int(k); O = dict(pick=[k, l]); D = N.Data(OLD); D.err = D.err.reshape(-1, 3); D.first = {y: int(np.searchsorted(D.dates.values, np.datetime64(f"{y}-01-01"))) for y in range(1985, 2006)}; B = Book(D, range(1988, 2005)); O["fresh"] = lines(B, k, l, {"1994-2004": (1994, 2004), "2000-04": (2000, 2004)}, tag="the fresh exam, 1994-2004"); del B, D
    D = N.Data(); B = Book(D, range(2007, 2027)); O["seen"] = lines(B, k, l, {"2020-26": (2020, 2026), "2023-26": (2023, 2026)}, tag="2020-26, already seen"); O["design"] = lines(B, k, l, {"2013-19": (2013, 2019), "2017-19": (2017, 2019)}, tag="2013-19, the choice was made here")
    f, s = O["fresh"]["lines"], O["seen"]["lines"]; O["class"] = f["2 better than both"] and f["3 it sorts"] and s["2 weak (above 0 everywhere)"]; O["promise"] = {sd: f[f"1 {sd}"] and s[f"1 {sd}"] for sd in ("floors", "ceilings")}; print("\nthe third class gets the forecast:", O["class"], "| the promise itself may stand on the page:", O["promise"], f"| {time.time()-t0:.0f} s"); json.dump(O, open(os.path.join(HERE, "second136.json"), "w"), indent=1, default=float)


if __name__ == "__main__": dict(old=old, choose=choose, exam=exam)[sys.argv[1]]()
