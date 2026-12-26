"""Round 147, the exam version of "Money is back" as the head of research fixed it (plan: PREREG.md; tables and the first rebuild: back147.py).
Evening: the average liquid share rose 0.5% or more and all of them together traded at least 1.4 times their usual money (middle of the 20 sessions before).
No signal: (a) in the first 15 sessions after a closure of 6 or more calendar days; (b) on index-fund days (calendar alone); (c) while shares are held, except on the evening before the sale;
(d) on an evening after a missing weekday, when the move of 'one day' covers more than one day.
Next open: ten places of 5% of the account (half stays in cash), sold at the open five sessions later. The ten: back147.P.pick.
python3 exam147.py practice                    2004-19, nothing later is loaded -> practice147b.json
python3 exam147.py rehearse                    the exam's lines on 2013-19 (window 2 = 2017-19), and with evenings drawn by chance
R147_OPEN=1 python3 exam147.py exam            2020-26 once -> exam147.json
R147_OPEN=1 python3 exam147.py trunc           cut-data test at four dates -> trunc147.json"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from back147 import P, lim, OPEN, EPS, ERA, WORK
RULE = dict(up=.005, money=1.4, h=5, n=10, part=.5); WIN = {"2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31")}; SETS = 2000


# ---------- the evenings
def windows(d):
    """index-fund days from the calendar alone: the last five sessions of February, May, August, November; the last session up to the third Friday of March, June, September, December, and the next two."""
    s = pd.Series(range(len(d)), index=d); out = np.zeros(len(d), bool)
    for (y, m), g in s.groupby([d.year, d.month]):
        if m in (2, 5, 8, 11): out[g.values[-5:]] = True
        if m in (3, 6, 9, 12):
            f = [x for x in pd.date_range(f"{y}-{m:02d}-01", periods=31) if x.month == m and x.dayofweek == 4][2]; b = s[:f]
            if len(b): out[b.values[-1]:b.values[-1] + 3] = True
    return out


def planned(d, more=45):
    """the sessions known so far and the weekdays that follow (what a live page would use: holidays to come are not known to it)."""
    w = pd.date_range(d[-1] + pd.Timedelta(days=1), periods=more); return d.append(w[[x.dayofweek in ((6, 0, 1, 2, 3) if x >= pd.Timestamp("2013-06-29") else (5, 6, 0, 1, 2)) for x in w]])


def blocks(d):
    gap = np.r_[0, np.diff(d.values).astype("timedelta64[D]").astype(int)]; a = pd.Series(gap >= 6).rolling(15, min_periods=1).max().values > 0; b = windows(planned(d))[:len(d)]; c = np.zeros(len(d), bool)
    for t in range(1, len(d)):
        if gap[t] > 1: c[t] = any(x.dayofweek in ((6, 0, 1, 2, 3) if x >= pd.Timestamp("2013-06-29") else (5, 6, 0, 1, 2)) for x in pd.date_range(d[t - 1] + pd.Timedelta(days=1), d[t] - pd.Timedelta(days=1)))
    return a, b, c


def evenings(p, up=.005, money=1.4, block=True):
    if not hasattr(p, "blk"): p.blk = blocks(p.dates)
    a, b, c = p.blk; s = p.signal(up, money); return s & ~a & ~b & ~c if block else s & ~c


# ---------- the account, evening by evening
def account(p, sig, choose, a, b, h=5, side=.002, late=0, n=10, part=.5):
    """-> equity at every close, dates, trades (evening, bought, sold, share, net, raw). choose(d) = names in order; places of part/n of the account; three names in reserve."""
    i0, i1 = int(np.searchsorted(p.dates.values, np.datetime64(a))), int(np.searchsorted(p.dates.values, np.datetime64(b), side="right")) - 1; cash, pos, out, plan, eq, tr = 1., {}, None, None, [], []
    for t in range(i0, i1 + 1):
        up = lim(p.dates[t])
        if pos and t >= out:
            for j in list(pos):
                o = p.O[t, j]
                if (np.isfinite(o) and o > p.F[t - 1, j] * (1 - up * .94)) or t - out >= 10: q, px, t0, d0 = pos.pop(j); o = o if np.isfinite(o) else p.F[t, j]; cash += q * o * (1 - side); tr.append((d0, t0, t, j, o * (1 - side) / (px * (1 + side)) - 1, o / px - 1))
        if plan is not None and t == plan[0]:
            if not pos:
                js = [j for j in plan[1][:n + 3] if np.isfinite(p.O[t, j]) and p.O[t, j] < p.F[t - 1, j] * (1 + up * .94)][:n]; A = cash * part
                for j in js: q = A / n / (p.O[t, j] * (1 + side)); cash -= A / n; pos[j] = (q, p.O[t, j], t, plan[2])
                out = t + h
            plan = None
        eq.append(cash + sum(q * p.F[t, j] for j, (q, *_) in pos.items())); d = t - late
        if d >= i0 and sig[d] and (not pos or t + 1 >= out): plan = (t + 1, choose(d), d)
    return np.array(eq), p.dates[i0:i1 + 1], tr


def perf(eq, d): y = (d[-1] - d[0]).days / 365.25; e = np.r_[1., eq]; return 100 * (e[-1] ** (1 / y) - 1), 100 * (1 - e / np.maximum.accumulate(e)).max()


def by_evening(tr, k=4):
    """one number an evening: the average of its shares. Ten shares bought on one evening are one test."""
    return pd.Series([x[k] for x in tr], index=[x[0] for x in tr]).groupby(level=0).mean() if tr else pd.Series(dtype=float)


class Pick:                                                                      # the lists, made once per evening and setting
    def __init__(s, p, **kw): s.p, s.kw, s.m = p, kw, {}
    def __call__(s, t):
        if t not in s.m: s.m[t] = [int(j) for j in s.p.pick(t, **s.kw)]
        return s.m[t]


def result(p, t, js, h=5, n=10, late=0):
    """raw result of a list bought after evening t and sold h sessions later, by the same orders as the account; nan if not known yet."""
    e = t + 1 + late
    if e + h >= len(p.dates): return np.nan
    up = lim(p.dates[e]); js = [j for j in js if np.isfinite(p.O[e, j]) and p.O[e, j] < p.F[e - 1, j] * (1 + up * .94)][:n]; r = []
    for j in js:
        for x in range(e + h, min(e + h + 11, len(p.dates))):
            o = p.O[x, j]
            if (np.isfinite(o) and o > p.F[x - 1, j] * (1 - lim(p.dates[x]) * .94)) or x - e - h >= 10 or x == len(p.dates) - 1: r.append((o if np.isfinite(o) else p.F[x, j]) / p.O[e, j] - 1); break
    return float(np.mean(r)) if len(r) >= 5 else np.nan


net = lambda r, cost: (1 + r) * (1 - cost / 2) / (1 + cost / 2) - 1


def luck(p, ev, pick, a, b, seed=147):
    """(1) sets of random evenings: the same number in each year, 5 or more sessions apart, none of the blocked days, the same ten. (2) random tens from the same 60 on the same evenings."""
    rng = np.random.default_rng(seed); ok = ~(p.blk[0] | p.blk[1] | p.blk[2]) & (p.dates >= a) & (p.dates <= b); pool = [t for t in np.flatnonzero(ok) if p.el[t].sum() >= 20]; val = {t: result(p, t, pick(t)[:13]) for t in pool}; pool = np.array([t for t in pool if np.isfinite(val[t])]); yr = p.dates.year.values; need = pd.Series([yr[t] for t in ev]).value_counts().sort_index(); by = {y: pool[yr[pool] == y] for y in need.index}; S = []
    for _ in range(SETS):
        s = []
        for y, k in need.items():
            while True:
                c = np.sort(rng.choice(by[y], k, replace=False))
                if (k == 1 or np.diff(c).min() >= 5) and not (s and c[0] - s[-1] < 5): break
            s += list(c)
        S.append(s)
    ten = []
    for t in ev:
        e = np.flatnonzero(p.el[t]); e = e[np.argsort(-p.med[t][e])][:60]; v = np.array([result1(p, t, j) for j in e]); v = v[np.isfinite(v)]; ten.append(np.array([v[rng.choice(len(v), 10, replace=False)].mean() for _ in range(SETS)]))
    return S, val, np.array(ten), len(pool)


def result1(p, t, j, h=5):
    e = t + 1
    if e + h >= len(p.dates) or not np.isfinite(p.O[e, j]) or p.O[e, j] >= p.F[e - 1, j] * (1 + lim(p.dates[e]) * .94): return np.nan
    for x in range(e + h, min(e + h + 11, len(p.dates))):
        o = p.O[x, j]
        if (np.isfinite(o) and o > p.F[x - 1, j] * (1 - lim(p.dates[x]) * .94)) or x - e - h >= 10 or x == len(p.dates) - 1: return (o if np.isfinite(o) else p.F[x, j]) / p.O[e, j] - 1


def average(p, t, h=5):
    """the average share after evening t: all liquid shares in equal parts, open to open."""
    e = t + 1
    if e + h >= len(p.dates): return np.nan
    j = np.flatnonzero(p.el[t] & np.isfinite(p.O[e]) & (p.O[e] < p.F[e - 1] * (1 + .94 * lim(p.dates[e])))); o = p.O[e + h, j]; return float(np.nanmean(np.where(np.isfinite(o), o, p.F[e + h, j]) / p.O[e, j]) - 1)


def judge(p, win, tag="", quiet=False):
    """every line of the plan on two windows: win = {big: (a, b), late: (a, b)}"""
    big, late_ = list(win); sig = evenings(p); pick = Pick(p); O = dict(rule={}, lines={}); g = {}; T = {}
    for nm, kw in (("0.4%", {}), ("0.8%", dict(side=.004)), ("one session late", dict(late=1))):
        for k, (a, b) in win.items(): eq, d, tr = account(p, sig, pick, a, b, **kw); G, F = perf(eq, d); e = by_evening(tr); g[nm, k] = (G, F); T[nm, k] = (e, tr); O["rule"][f"{nm} {k}"] = dict(growth=round(G, 2), fall=round(F, 1), evenings=len(e), trades=len(tr), average=round(100 * float(e.mean()), 2) if len(e) else None, won=round(100 * float((e > 0).mean())) if len(e) else None)
    ev = list(T["0.4%", big][0].index); S, val, ten, npool = luck(p, ev, pick, *win[big]); yr = p.dates.year.values; y1 = int(win[late_][0][:4]); real = np.array([val.get(t, result(p, t, pick(t)[:13])) for t in ev]); L = np.array([yr[t] >= y1 for t in ev]); r1, r2 = float(np.nanmean(real)), float(np.nanmean(real[L])) if L.any() else np.nan
    m1 = np.array([np.mean([val[t] for t in s]) for s in S]); m2 = np.array([np.mean([val[t] for t in s if yr[t] >= y1]) for s in S]) if L.any() else np.full(len(S), np.nan); b1, b2 = 100 * float((m1 < r1).mean()), 100 * float((m2 < r2).mean()); t1, t2 = ten.mean(0), ten[L].mean(0) if L.any() else np.full(SETS, np.nan)
    O["luck"] = dict(evenings_to_draw_from=npool, average=[round(100 * r1, 2), round(100 * r2, 2)], random_evenings_middle=[round(100 * float(np.median(m1)), 2), round(100 * float(np.nanmedian(m2)), 2)], beats_random_evenings=[round(b1, 1), round(b2, 1)], random_ten_middle=[round(100 * float(np.median(t1)), 2), round(100 * float(np.nanmedian(t2)), 2)], beats_random_tens=[round(100 * float((t1 < r1).mean()), 1), round(100 * float((t2 < r2).mean()), 1)])
    e = np.sort(T["0.4%", big][0].values); rest = float(np.prod(1 + RULE["part"] * e[:-3]) - 1) if len(e) > 3 else -1.; O["without the best three"] = round(100 * rest, 2)
    c = O["lines"]; c["0 at least 20 evenings"] = len(ev) >= 20; c["1 growth above 0 at 0.4% and 0.8%, both windows"] = all(g[n, k][0] > 0 for n in ("0.4%", "0.8%") for k in win); c["2 average trade better than 97.5 of 100 random sets of evenings, and than 80 of 100 in the late window"] = b1 >= 97.5 and b2 >= 80; c["3 better than the middle random ten, both windows"] = r1 > np.median(t1) and r2 > np.nanmedian(t2)
    c["4 worst fall at most 12%"] = max(g["0.4%", k][1] for k in win) <= 12; c["5 one session late: above 0, both windows"] = all(g["one session late", k][0] > 0 for k in win); c["6 above 0 without its three best evenings"] = rest > 0; O["lines"] = {k: bool(v) for k, v in c.items()}; O["pass"] = all(O["lines"].values())
    O["evenings"] = [[str(p.dates[t].date()), round(100 * float(x), 2)] for t, x in T["0.4%", big][0].items()]
    if not quiet:
        print(f"\n== {tag}"); [print(f"  {k:28s} growth {v['growth']:+.2f} a year, worst fall {v['fall']:.1f}, {v['evenings']} evenings, average {v['average']}%, won {v['won']} of 100") for k, v in O["rule"].items()]; print("  luck:", O["luck"], "\n  without the three best evenings:", O["without the best three"], "%"); [print(f"  {'HOLDS' if v else 'FAILS'} {k}") for k, v in O["lines"].items()]; print("  PASS" if O["pass"] else "  FAIL", flush=True)
    return O, ev


def stress(p, win, ev):
    """reported, not judged."""
    pick = Pick(p); O = {}; liquid = lambda t: [int(j) for j in np.flatnonzero(p.el[t])[np.argsort(-p.med[t][np.flatnonzero(p.el[t])])][:13]]
    def row(nm, sig=None, choose=pick, **kw): O[nm] = r = {k: [round(x, 1) for x in perf(*account(p, evenings(p) if sig is None else sig, choose, a, b, **kw)[:2])] for k, (a, b) in win.items()}; print(f"  {nm:34s} " + " | ".join(f"{k}: {v[0]:+.1f} / {v[1]:.1f}" for k, v in r.items()), flush=True)
    for m in (1.3, 1.5): row(f"money {m}x", evenings(p, money=m))
    for u in (.003, .008): row(f"rise {100*u:.1f}%", evenings(p, up=u))
    for h in (3, 4, 7, 10): row(f"held {h} sessions", h=h)
    for n in (5, 20): row(f"{n} shares", n=n)
    row("the ten most traded", choose=liquid); row("blocked days let in", evenings(p, block=False)); big = np.nan_to_num(p.pct, nan=0) >= .015; row("without days up 1.5% or more", evenings(p) & ~big)
    a = np.array([average(p, t) for t in ev]); r = np.array([result(p, t, pick(t)[:13]) for t in ev]); g = np.isfinite(a) & np.isfinite(r); O["average share on these evenings, %"] = round(100 * float(a[g].mean()), 2); every = np.array([average(p, t) for t in range(int(np.searchsorted(p.dates.values, np.datetime64(list(win.values())[0][0]))), len(p.dates) - 7)]); O["average share over any five sessions, %"] = round(100 * float(np.nanmean(every)), 2)
    X = np.column_stack([np.ones(g.sum()), a[g]]); b, *_ = np.linalg.lstsq(X, r[g], rcond=None); e = r[g] - X @ b; se = np.sqrt(np.diag(np.linalg.inv(X.T @ X)) * (e @ e) / max(g.sum() - 2, 1)); O["left after the ten's bigger swing"] = dict(times=round(float(b[1]), 2), left=round(100 * float(b[0]), 2), t=round(float(b[0] / se[0]), 1)); print("  average share on these evenings", O["average share on these evenings, %"], "| over any five sessions", O["average share over any five sessions, %"], "| the ten move", O["left after the ten's bigger swing"])
    y0, y1 = int(list(win.values())[0][0][:4]), p.dates[-1].year; O["years"] = {y: round(100 * float(account(p, evenings(p), pick, f"{y}-01-01", f"{y}-12-31")[0][-1] - 1), 1) for y in range(y0, y1 + 1)}; print("  years:", O["years"]); return O


def choice(tabs, years):
    """honesty check: every January the setting with the best growth for its worst fall in all earlier years, then used for that year. tabs = {(kind): table}, earlier years = old file 2004-12, live file from August 2013."""
    W = [(u, m, h) for u in (.003, .005, .008) for m in (1.3, 1.4, 1.5) for h in (3, 5, 7)]; run = {}
    for w in W:
        r = []
        for k, (a, b) in {"old": ("2004-01-01", "2012-12-31"), "live": ("2013-08-13", "2026-12-31")}.items(): p = tabs[k]; eq, d, _ = account(p, evenings(p, w[0], w[1]), PK[k], a, b, h=w[2]); r.append(pd.Series(np.r_[eq[0], eq[1:] / eq[:-1]], d))
        run[w] = pd.concat(r)
    out, used = [], {}
    for y in years:
        best = max(W, key=lambda w: (lambda s: (s.iloc[-1] ** (1 / (len(s) / 250)) - 1) / max((1 - s / s.cummax()).max(), .02))(run[w][run[w].index.year < y].cumprod())); used[y] = best; out.append(run[best][run[best].index.year == y])
    s = pd.concat(out); return s, used


PK = {}


def pieces(tabs, win):
    global PK
    PK = {k: Pick(p) for k, p in tabs.items()}; first = int(list(win.values())[0][0][:4]); last = int(tabs["live"].dates[-1].year); s, used = choice(tabs, range(first, last + 1)); O = dict(used={y: list(w) for y, w in used.items()})
    for k, (a, b) in win.items(): x = s[a:b].cumprod(); O[k] = [round(v, 1) for v in perf(x.values, x.index)]
    print("  chosen anew every January (27 settings):", O, flush=True); return O


def practice():
    t0 = time.time(); T = {k: P(k) for k in ("old", "live")}; O = {}
    for er, (k, a, b) in ERA.items():
        p = T[k]; sig = evenings(p); pick = Pick(p); r = []
        for kw in ({}, dict(side=.004), dict(late=1)): eq, d, tr = account(p, sig, pick, a, b, **kw); e = by_evening(tr); r.append([round(v, 1) for v in perf(eq, d)] + [round(100 * float(e.mean()), 2), len(e)])
        O[er] = r; print(f"{er}: 0.4% {r[0][0]:+.1f} / {r[0][1]:.1f} (average {r[0][2]:+.2f}%, {r[0][3]} evenings) | 0.8% {r[1][0]:+.1f} / {r[1][1]:.1f} | late {r[2][0]:+.1f} / {r[2][1]:.1f}", flush=True)
    json.dump(O, open(os.path.join(HERE, "practice147b.json"), "w"), indent=1); print(f"{time.time()-t0:.0f} s")


def rehearse():
    """the exam's lines on practice years, once with the rule, once with evenings drawn by chance (must fail most of the time)."""
    p = P("live"); win = {"2013-19": ("2013-08-13", "2019-12-31"), "2017-19": ("2017-01-01", "2019-12-31")}; O, ev = judge(p, win, "the rule, practice years"); stress(p, win, ev); pieces({"old": P("old"), "live": p}, {"2017-19": win["2017-19"]}); rng = np.random.default_rng(7); n = 0; global SETS; SETS = 300; real = evenings(p); free = np.flatnonzero(~(p.blk[0] | p.blk[1] | p.blk[2]) & (p.dates >= "2013-08-13")); keep = p.signal
    for i in range(12): z = np.zeros(len(p.dates), bool); z[rng.choice(free, int(real[free].sum()), replace=False)] = True; p.signal = lambda up=0, money=0, z=z: z; n += judge(p, win, quiet=True)[0]["pass"]
    p.signal = keep; print(f"evenings drawn by chance: {n} of 12 passed all lines")


def exam():
    assert OPEN, "opens only with R147_OPEN=1, after the plan is pushed"; t0 = time.time(); p = P("live"); O, ev = judge(p, WIN, "Money is back, 2020-26"); print("\nreported, not judged"); O["stress"] = stress(p, WIN, ev); O["chosen every January"] = pieces({"old": P("old"), "live": p}, WIN); json.dump(O, open(os.path.join(HERE, "exam147.json"), "w"), indent=1, default=str); print(f"{time.time()-t0:.0f} s")


def trunc():
    assert OPEN; full = P("live"); s1 = evenings(full); O = {}
    for cut in ("2020-03-12", "2021-11-11", "2023-08-17", "2026-06-25"):
        q = P("live", last=cut); s2 = evenings(q); T = len(q.dates); m = np.flatnonzero(s1[:T] != s2); last = [t for t in np.flatnonzero(s2) if t > T - 260][-8:] + [T - 1]; same = all([int(j) for j in full.pick(t)] == [int(j) for j in q.pick(t)] for t in last); near = float(np.nanmax(np.abs(full.busy[T - 250:T] - q.busy[T - 250:T]))); O[cut] = dict(evenings=int(s2.sum()), different=[str(q.dates[t].date()) for t in m], same_lists=bool(same), largest_difference_of_the_money=near); print(cut, O[cut], "PASS" if not len(m) and same and near < 1e-9 else "LOOK", flush=True)
    json.dump(O, open(os.path.join(HERE, "trunc147.json"), "w"), indent=1)


if __name__ == "__main__": dict(practice=practice, rehearse=rehearse, exam=exam, trunc=trunc)[sys.argv[1]]()
