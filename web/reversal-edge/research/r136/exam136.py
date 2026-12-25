"""Round 136, step 4: the exam of the chosen version (A), opened once.
python3 exam136.py rehearse                      the same code on 2013-19 (window 2017-19 instead of 2023-26), to find mistakes before anything is opened
R131_OPEN=1 python3 exam136.py                   2020-26 with the check on 2023-26 -> exam136.json
(first: facts136.py, learn136.py A SH; both with R131_OPEN=1 for the exam)"""
import os, sys, json, time, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", "../r134", ".")]
import learn136 as N, judge136 as J, facts136 as F
HZ, ROOT = N.HZ, N.ROOT; OPEN = F.P.OPEN; YEARS = range(2020, 2027) if OPEN else range(2013, 2020); W = {"2020-26": (2020, 2026), "2023-26": (2023, 2026)} if OPEN else {"2013-19": (2013, 2019), "2017-19": (2017, 2019)}; BIG, LATE = list(W); PRICE0 = 3.63


class Taught:
    """what a formula taught before year y knows: the weights, the calendar of reports, the tail tables (end of the time, lowest and highest price on the way)."""
    def __init__(s, D, y, ver="A", sig=None):
        s.y = y; s.G, s.m = N.calendar_table(D, y); tr = D.before(y); s.b = {}; s.T = {}; s.lo = {}; s.hi = {}; s.ver = ver
        for h in HZ:
            RL, _ = N.load_of(D, s.G, s.m, h); s.b[h] = N.line(N.matrix(D, ver, RL)[tr], D.z[f"y{h}"].astype("float64")[tr])
            for nm, k in (("T", "R"), ("lo", "lo"), ("hi", "hi")): getattr(s, nm)[h] = N.tail(D, sig, y, h, D.z[f"{k}{h}"], s.G)

    def swing(s, D, g, h):
        """ln of the expected swing of one day until the date, any time: straight lines between the four taught times (in ln of the time)."""
        def one(k): return N.matrix(D, s.ver, N.load_of(D, s.G, s.m, k)[0])[g] @ s.b[k]
        a, b, w = near(h); return one(a) if w == 0 else (1 - w) * one(a) + w * one(b)

    def broken(s, D, g, h, x, side, sig, kind="T"):
        a, b, w = near(h); T = getattr(s, kind); p = N.inside(s.G, D.col("u").astype("float64")[g], h); z = np.log(1 - x if side == "d" else 1 + x) / (np.exp(sig) * np.sqrt(h)); q = N.below(T[a], z, p, sig) * (1 - w) + (N.below(T[b], z, p, sig) * w if w else 0.); return np.clip(q if side == "d" else 1 - q, N.LOW, 1 - N.LOW)


def near(h):
    if h in HZ: return h, h, 0.
    h = min(max(h, HZ[0]), HZ[-1]); a = max(k for k in HZ if k <= h); b = min(k for k in HZ if k >= h); return a, b, float((np.log(h) - np.log(a)) / (np.log(b) - np.log(a))) if b > a else 0.


def promises(D, K, rows, times, xs, kind="T", sides="du"):
    """-> cells, chance broken (rows x cells), broken or not. K: year -> Taught"""
    C = [(h, x, s) for h in times for x in xs for s in sides]; Q = np.full((len(rows), len(C)), np.nan); Y = np.full_like(Q, np.nan); yr = D.year[rows]
    for y in np.unique(yr):
        i = np.flatnonzero(yr == y); g = rows[i]
        for h in times:
            s = K[y].swing(D, g, h)
            for k, (hh, x, sd) in enumerate(C):
                if hh == h: Q[i, k] = K[y].broken(D, g, h, x, sd, s, {"T": "T", "way": "lo" if sd == "d" else "hi"}[kind])
    for k, (h, x, sd) in enumerate(C): r = D.z[f"R{h}" if kind == "T" else f"{'lo' if sd == 'd' else 'hi'}{h}"][rows]; Y[:, k] = np.where(np.isfinite(r), (r < -x) if sd == "d" else (r > x), np.nan)
    return C, Q, Y


HI = [(.8, .9), (.9, .95), (.95, .98), (.98, 1.0001)]


def table(C, Q, Y, g, limit, show=True, label="", groups=HI):
    """line: no group of promises from 80 upwards comes true more than `limit` points less often than promised."""
    O = {}; ok = True
    for s in "du":
        c = np.array([x[2] == s for x in C]); R = J.honest(Q, Y, g, c, groups); O[s] = R; ok &= all(t >= q - limit for _, _, n, q, t in R if n >= 500)
        if show: print(f"      {label}{'floors  ' if s == 'd' else 'ceilings'} promised -> came true: " + J.say(R))
    return ok, O


class World:
    """one other market in the shape of learn136.Data; no reports are known there and prices are in other money: the middle price of the US list is used."""
    def __init__(s, mk, dates, O, X): s.z = O; s.names = list(X); s.X = np.column_stack([X[k] for k in X]).astype("float32"); s.dates = dates; s.ti = O["ti"]; s.year = dates.year.values[s.ti]; s.busy = O["busy"] <= 200; s.X[:, s.names.index("price")] = PRICE0
    col = N.Data.col


def one_market(a):
    mk, folder = a; import facts134 as F4; q = F4.tables(mk, folder)
    if q is None: return mk, None
    dates, cols, M = q; f = int(np.searchsorted(dates.values, np.datetime64(f"{YEARS[0]}-01-01"))); f = max(f, 320)
    if f >= len(dates) - 60: return mk, None
    a = max(0, f - 700); el, med = F.eligible(M["c"], M["v"], M["val"], M["big"], dates, 0.); sl = slice(a, None); ev = np.arange(f - a, len(dates) - a, 5); el = el & (el.sum(1) >= 15)[:, None]
    keep = F.splitfactor; F.splitfactor = lambda d, c: np.ones((len(d), len(c)), "float32"); O, X, *_ = F.build(dates[sl], cols, {k: M[k][sl] for k in M}, ev, None, None, True, (el[sl], med[sl])); F.splitfactor = keep
    return (mk, (dates[sl], O, X)) if len(O["ti"]) > 300 else (mk, None)


def main():
    t0 = time.time(); D = N.Data(); sig = np.load(f"{ROOT}/sig_A.npz")["s"]; K = {y: Taught(D, y, "A", sig) for y in YEARS}; pickle.dump(K, open(f"{ROOT}/taught.pkl", "wb")); O = {}; L = {}; print(f"taught {len(K)} years, {time.time()-t0:.0f} s", flush=True)
    rows = np.flatnonzero(D.busy & np.isin(D.year, YEARS)); C, Q, Y = promises(D, K, rows, HZ, F.XS); yr = D.year[rows]; win = {k: (yr >= a) & (yr <= b) for k, (a, b) in W.items()}; print(f"{len(rows)} cases on the busy list, {len(np.unique(D.ti[rows]))} evenings to {D.dates[D.ti[rows].max()].date()}")
    # 1 honest
    ok = True; O["honest"] = {}
    for k in W: print(f"  line 1, {k}"); a, r = table(C, Q, Y, win[k], 2., groups=J.GROUPS); ok &= table(C, Q, Y, win[k], 2., show=False)[0]; O["honest"][k] = r
    L["1 honest: promises of 80 and more, at most 2 points short"] = ok
    # 2 better than the yardsticks
    (B, H, Z), YY = N.yardsticks(D, YEARS, N.CELLS); g0 = {k: D.busy & (D.year >= a) & (D.year <= b) for k, (a, b) in W.items()}; full = np.full((len(D.ti), len(C)), np.nan, "float32"); assert C == N.CELLS; full[rows] = Q; ok = True; O["marks"] = {}
    for nm, P in (("A", full), ("B", B), ("H", H)): O["marks"][nm] = {k: [round(x, 4) for x in J.scores(D, g, P, YY, Z)] for k, g in g0.items()}; print(f"  line 2  {nm}: " + "   ".join(f"{k} {v[0]:.4f} (floors {v[1]:.4f}, ceilings {v[2]:.4f})" for k, v in O["marks"][nm].items()))
    for nm, P in (("B", B), ("H", H)):
        for s in "du":
            r = {k: J.better(D, g, full, P, YY, Z, s) for k, g in g0.items()}; O["marks"][nm + s] = {k: [round(a, 4), round(t, 1)] for k, (a, t) in r.items()}; ok &= r[BIG][0] > 0 and r[BIG][1] >= 2 and r[LATE][0] > 0; print(f"     better than {nm}, {'floors' if s == 'd' else 'ceilings'}: " + ", ".join(f"{k} {a:+.4f} (t {t:.1f})" for k, (a, t) in r.items()))
    L["2 better than both yardsticks, floors and ceilings"] = bool(ok)
    # 3 sorting, 10% and 21 sessions
    ok = True; O["sort"] = {}; O["months"] = {}
    for s in "du":
        c = C.index((21, .10, s)); f = pd.DataFrame(dict(t=D.ti[rows], q=Q[:, c], y=Y[:, c], j=D.z["si"][rows])).dropna(); f["k"] = f.groupby("t").q.rank(method="first"); f["yr"] = D.dates.year.values[f.t]; f["m"] = D.dates.values[f.t].astype("datetime64[M]"); top = f.k <= 20; n = f.groupby("t").q.transform("count"); wild = f.k > n - 20
        for k, (a, b) in W.items(): g = (f.yr >= a) & (f.yr <= b); r = [100 * float(f.y[g & q].mean()) for q in (top, top | True, wild)] + [100 * float(f.q[g & top].mean())]; O["sort"][s + k] = [round(x, 1) for x in r]; ok &= r[0] < .5 * r[1]; print(f"  line 3  {'floor' if s == 'd' else 'ceiling'} 10%, 21 sessions, {k}: the 20 safest broke {r[0]:.1f} of 100 (promised {r[3]:.1f}), all shares {r[1]:.1f}, the 20 wildest {r[2]:.1f}")
        g = f[top].groupby("m").agg(broke=("y", "mean"), promised=("q", "mean"), n=("y", "size")); g["all"] = f.groupby("m").y.mean(); w = g.sort_values("broke", ascending=False).head(10); O["months"][s] = [[str(i)[:7], round(100 * r_.broke), round(100 * r_["all"]), round(100 * r_.promised, 1)] for i, r_ in w.iterrows()]; print("     worst months, 20 safest (all shares): " + ", ".join(f"{a} {b} ({c_})" for a, b, c_, _ in O["months"][s])); O["months"][s + "_none"] = round(100 * float((g.broke == 0).mean()))
    L["3 it sorts: the 20 safest break less than half as often"] = bool(ok)
    # 4 with a report inside
    ok = True; O["report"] = {}; pin = np.stack([N.inside(K[YEARS[0]].G, D.col("u").astype("float64")[rows], h) for h in HZ], 1); real = np.stack([D.z[f"rep{h}"][rows] > 0 for h in HZ], 1)
    for k in W:
        for lab, G in (("expected inside", pin >= .5), ("not expected", pin < .5), ("really inside", real)):
            q = Q.copy()
            for i, h in enumerate(HZ): j = np.array([x[0] == h for x in C]); q[np.ix_(~G[:, i], j)] = np.nan
            print(f"  line 4, {k}, report {lab}"); a, r = table(C, q, Y, win[k], 3.); O["report"][k + " " + lab] = r
            if lab == "expected inside": ok &= a
    L["4 honest with a report inside the time (3 points)"] = bool(ok)
    # 5 never taught times and percentages, other shares
    ok = True; O["never"] = {}; C5, Q5, Y5 = promises(D, K, rows, F.MORE, (.07, .12))
    for k in W: print(f"  line 5, {k}, times of 7, 15, 30 sessions, 7% and 12%"); a, r = table(C5, Q5, Y5, win[k], 2.); ok &= a; O["never"][k] = r
    o = np.flatnonzero(~D.busy & (D.z["busy"] <= 1000) & np.isin(D.year, YEARS)); o = o[(D.ti[o] - D.ti[o].min()) % 15 == 0]; C6, Q6, Y6 = promises(D, K, o, HZ, F.XS)
    for k, (a_, b_) in W.items(): g = (D.year[o] >= a_) & (D.year[o] <= b_); print(f"  line 5, {k}, shares ranked 201 to 1,000"); a, r = table(C6, Q6, Y6, g, 2.); ok &= a; O["never"][k + " others"] = r
    L["5 honest where it was never taught: other times, percentages, shares"] = bool(ok); print(f"{time.time()-t0:.0f} s", flush=True)
    # for information: the way
    Cw, Qw, Yw = promises(D, K, rows, HZ, F.XS, "way"); O["way"] = {}
    for k in W: print(f"  for information, {k}: the level is not even touched on the way"); O["way"][k] = table(Cw, Qw, Yw, win[k], 9.)[1]
    d = {}
    for h in HZ:
        for x in F.XS: r = D.z[f"R{h}"][rows]; g = r < -x; u = r > x; d[f"{h}_{int(100*x)}"] = [round(100 * float(g.mean()), 1), round(100 * float((1 - (1 + r[g]) / (1 - x)).mean()), 1), round(100 * float(u.mean()), 1), round(100 * float(((1 + r[u]) / (1 + x) - 1).mean()), 1)]
    O["depth"] = d; print("  when it broke (share broken, average distance beyond the level in %): " + "  ".join(f"{k}: floor {a}/{b} ceiling {c_}/{e}" for k, (a, b, c_, e) in d.items() if k in ("5_5", "21_10", "42_20")))
    # 6 other countries
    import world131 as W1; from concurrent.futures import ProcessPoolExecutor; from scipy.special import ndtr
    with ProcessPoolExecutor(3) as ex: R = [x for x in ex.map(one_market, sorted(W1.markets().items())) if x[1]]
    tot = {k: [] for k in W}; res = {}; QQ, YA, YR = [], [], []
    for mk, (dt, o_, x_) in R:
        w = World(mk, dt, o_, x_); g = np.flatnonzero(np.isin(w.year, YEARS) & w.busy)
        if len(g) < 300: continue
        c, q, y = promises(w, K, g, HZ, F.XS); sd = np.exp(w.col("sd60").astype("float64"))[g]; b = np.clip(np.stack([ndtr(np.log(1 - x) / (sd * np.sqrt(h))) if s == "d" else ndtr(-np.log(1 + x) / (sd * np.sqrt(h))) for h, x, s in c], 1), N.LOW, 1 - N.LOW); la, lb = J.loss(q, y), J.loss(b, y); bs = np.nanmean(y, 0); base = np.nanmean(J.loss(np.clip(np.tile(bs, (len(g), 1)), N.LOW, 1 - N.LOW), y), 0); v = np.nanmean((lb - la) / np.maximum(base, 1e-3), 1); res[mk] = [round(float(np.nanmean(v[w.year[g] >= a])), 4) for a, _ in W.values()]; QQ.append(q); YA.append(y); YR.append(w.year[g])
    QQ, YA, YR = np.concatenate(QQ), np.concatenate(YA), np.concatenate(YR); up = sum(v[0] > 0 for v in res.values()); print(f"  line 6: {len(res)} other markets, {len(YR)} cases; better than the bell curve in {up} (late window {sum(v[1] > 0 for v in res.values())}); mean {np.mean([v[0] for v in res.values()]):+.4f}"); a1, r1 = table(c, QQ, YA, YR >= W[BIG][0], 3., label="all countries, "); a2, r2 = table(c, QQ, YA, YR >= W[LATE][0], 3., label=f"{LATE}, "); O["world"] = dict(markets=res, honest={BIG: r1, LATE: r2}); L["6 other countries: better than the bell curve in most, honest within 3 points"] = bool(up > len(res) / 2 and np.mean([v[0] for v in res.values()]) > 0 and a1)
    print(); [print(f"  {'HOLDS' if v else 'FAILS'}  {k}") for k, v in L.items()]; O["lines"] = {k: bool(v) for k, v in L.items()}; json.dump(O, open(os.path.join(HERE, "exam136.json" if OPEN else "exam136_rehearsal.json"), "w"), indent=1, default=float); print(f"{time.time()-t0:.0f} s")


if __name__ == "__main__": assert OPEN != (sys.argv[1:] == ["rehearse"]); main()
