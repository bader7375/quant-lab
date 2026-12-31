"""Round 151, the exam (PREREG.md). Every part is opened once; needs R151_OPEN=1.
python3 exam151.py A [cost|late|old]    the walk-forward of Strategy A's own settings (old = price-only rule on the library, 2004-19)
python3 exam151.py B vwap|plain         the VWAP walk, choices of January 2020 to 2026
python3 exam151.py C sa | C world       the footprint mark, Saudi and 40 other countries"""
import os, sys, json, time, itertools, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("", "../r147", "../r152", "../tadawul", "../../fable")]
from concurrent.futures import ProcessPoolExecutor
import live151 as LV
REH = os.environ.get("R151_REHEARSE") == "1"                                    # rehearsal: the same program on 2013-19, nothing later is loaded
if os.environ.get("R151_OPEN") != "1" and not REH and __name__ == "__main__": raise SystemExit("closed: set R151_OPEN=1 (once, after PREREG.md is pushed)")
WINS = (("2013-19", "2013-01-01"), ("2016-19", "2016-01-01")) if REH else (("2020-26", "2020-01-01"), ("2023-26", "2023-01-01")); BIG, SMALL = WINS[0][0], WINS[1][0]; START = WINS[0][1]; YEARS = range(2013, 2020) if REH else range(2020, 2027)
T0 = time.time(); say = lambda *a: print(*a, flush=True)
def save(name, o): json.dump(o, open(os.path.join(os.environ["RE_WORK"] if REH else HERE, f"exam151_{name}.json"), "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))


# ------------------------------------------------------------------ A
def acc(a): part, mode = a; return _acc(part, mode)
def _acc(part, mode):
    if mode == "old":
        import library as LB; from engine import Book
        D = LB.panel(start="2001-01-01", end="2019-12-31"); B = Book(C=D["C"], O=D["O"], elig=D["elig"], week="W-THU"); S_ = [s for s in LV.settings() if s["order"] != "ranker"]; st = "2004-01-01"; r = LV.accounts(B, S_, st, gated=False, part=(part, 3))
    else: B = LV.book(); S_ = LV.settings(); st = "2013-01-01"; r = LV.accounts(B, S_, st, side=.004 if mode == "cost" else .002, late=1 if mode == "late" else 0, part=(part, 3))
    return r, [str(x.date()) for x in B.dates[B.dates >= pd.Timestamp(st)]]


def near(S_):
    """for every setting: the numbers of the settings one step away (the order of the shares has no steps)"""
    ix = {tuple(map(str, s.values())): i for i, s in enumerate(S_)}; o = []
    for s in S_:
        q = []
        for k in ("lines", "gate", "hold", "places", "day"):
            m = LV.MENU[k]; p = m.index(s[k]); q += [ix[tuple(map(str, dict(s, **{k: m[z]}).values()))] for z in (p - 1, p + 1) if 0 <= z < len(m)]
        o.append(q)
    return o


def walkA(R, d, S_, first, start, how="all"):
    out = np.zeros(len(d)); said = []; nb = near(S_)
    for y in range(first, d[-1].year + 1):
        a = max(pd.Timestamp(start), pd.Timestamp(f"{y - 5}-01-01")) if how == "five" else pd.Timestamp(start); g, dd, q = LV.perf(R, d, a, f"{y - 1}-12-31"); q = np.where(dd < .002, 0, q)          # an account that hardly traded has no record
        if how == "near": q = np.array([.5 * q[i] + .5 * np.mean(q[n]) for i, n in enumerate(nb)])
        i = int(np.argmax(q)); m = d.year == y; out[m] = R[i][m] if q[i] > 0 else 0.; said.append(dict(year=y, setting=i, **{k: S_[i][k] for k in LV.KEYS}, promised=round(float(q[i]), 2), g=round(100 * float(g[i]), 2), dd=round(100 * float(dd[i]), 2)))
    return out, said


def partA(mode="run"):
    with ProcessPoolExecutor(3) as ex: P = list(ex.map(acc, [(p, mode) for p in range(3)]))
    M = {}; [M.update(p[0]) for p in P]; d = pd.DatetimeIndex(P[0][1]); S_ = LV.settings() if mode != "old" else [s for s in LV.settings() if s["order"] != "ranker"]; R = np.array([M[i] for i in range(len(S_))]); L = S_.index(LV.LIVE); say(mode, R.shape, d[0].date(), d[-1].date(), round(time.time() - T0), "s"); O = dict(mode=mode, settings=len(S_), last=str(d[-1].date())); st = str(d[0].date()); first = 2016 if mode != "old" else 2007; W_ = LV.WIN if mode != "old" else {"2007-12": ("2007-01-01", "2012-12-31"), "2013-19": ("2013-01-01", "2019-12-31"), "2007-19": ("2007-01-01", "2019-12-31")}
    p = lambda r: {k: [round(100 * float(x), 2) if i < 2 else round(float(x), 2) for i, x in enumerate(LV.perf(r, d, a, b))] for k, (a, b) in W_.items()}; O["today"] = p(R[L]); run = {}
    for how in ("all", "five", "near"): w, said = walkA(R, d, S_, first, st, how); run[how] = w; O["walk_" + how] = p(w); O["choices_" + how] = said
    allw = {k: LV.perf(R, d, a, b) for k, (a, b) in W_.items()}; O["middle_of_menu"] = {k: [round(100 * float(np.median(v[0])), 2), round(100 * float(np.median(v[1])), 2), round(float(np.median(v[2])), 2)] for k, v in allw.items()}; O["today_better_than"] = {k: round(100 * float((v[2] < v[2][L]).mean())) for k, v in allw.items()}; O["best_with_hindsight"] = {k: dict(setting={q: S_[int(np.argmax(v[2]))][q] for q in LV.KEYS}, g=round(100 * float(v[0][np.argmax(v[2])]), 2), dd=round(100 * float(v[1][np.argmax(v[2])]), 2)) for k, v in allw.items()}
    Y = d.year.values; ys = np.unique(Y); s1 = np.array([R[:, Y == y].sum(1) for y in ys]); s2 = np.array([(R[:, Y == y] ** 2).sum(1) for y in ys]); n = np.array([(Y == y).sum() for y in ys]); h = len(ys) // 2; below = []; both = []
    for c in itertools.combinations(range(len(ys)), h):
        a = np.zeros(len(ys), bool); a[list(c)] = True; sh = lambda m: (lambda mu, v: np.where(v > 1e-14, mu / np.sqrt(np.maximum(v, 1e-14)), 0.))(s1[m].sum(0) / n[m].sum(), s2[m].sum(0) / n[m].sum() - (s1[m].sum(0) / n[m].sum()) ** 2); i, o = sh(a), sh(~a); k = int(np.argmax(i)); rk = float((o < o[k]).mean()); below.append(rk < .5); both.append(rk)
    O["splits"] = len(below); O["below_middle"] = round(100 * float(np.mean(below)), 1); O["middle_place_of_the_best"] = round(100 * float(np.median(both)))
    cum = lambda r, a: [round(float(x), 4) for x in np.cumprod(1 + r[d >= pd.Timestamp(a)])[::5]]; a0 = f"{first}-01-01"; O["path"] = dict(dates=[str(x.date()) for x in d[d >= pd.Timestamp(a0)][::5]], today=cum(R[L], a0), walk=cum(run["all"], a0), best=cum(R[int(np.argmax(LV.perf(R, d, a0, str(d[-1].date()))[2]))], a0), middle=[round(float(x), 4) for x in np.median(np.cumprod(1 + R[:, d >= pd.Timestamp(a0)], 1), 0)[::5]])
    yr = lambda r: {int(y): round(100 * float(np.prod(1 + r[Y == y]) - 1), 2) for y in ys if y >= first}; O["by_year"] = dict(today=yr(R[L]), walk=yr(run["all"]))
    near_ = lambda s: sum(abs(LV.MENU[k].index(s[k]) - LV.MENU[k].index(LV.LIVE[k])) <= 1 for k in ("lines", "gate", "hold", "places", "day")); O["close_to_today"] = sum(s["order"] == "vol" and near_(s) >= 3 for s in O["choices_all"])
    if mode == "run": z = O["walk_all"]; O["lines"] = {"1 makes money in all three": all(z[k][0] > 0 for k in ("2016-26", "2020-26", "2023-26")), "2 keeps half of today's growth per fall": z["2016-26"][2] >= .5 * O["today"]["2016-26"][2], "3 choices close to today's in 6 of 11": O["close_to_today"] >= 6, "4 below the middle in under 40%": O["below_middle"] < 40}
    save("A_" + mode, O); [say(k, json.dumps(O[k])) for k in ("today", "walk_all", "walk_five", "walk_near", "middle_of_menu", "today_better_than", "below_middle", "middle_place_of_the_best", "close_to_today", "by_year")]; [say(c) for c in O["choices_all"]]; say(O.get("lines")); say(round(time.time() - T0), "s")


# ------------------------------------------------------------------ B
W = None
def yearB(y):
    import walk151 as K, family151 as F
    V = F.names(); a, b = f"{y-5}-01-01", f"{y-1}-12-31"; lev = W.levels(a, b); M = K.marks(W, V, lev, a, b); g = []; keep = {}
    top = M.mark[M.mark > 0].nlargest(20).index
    for i, v in enumerate(V):
        x = W.rule(v, lev, f"{y}-01-01", f"{y}-12-31", tail=80); r = F.net(x.raw.values) if len(x) else np.zeros(0); g.append((len(x), r.sum(), (r - x.avg.values).sum() if len(x) else 0.))
        if i in top: x["v"] = i; x["y"] = y; keep[i] = x
    M[["n1", "s1", "o1"]] = g; M["y"] = y; M["v"] = range(len(V)); return M, [int(i) for i in top], keep


def saudi_world(weight=True, which=None):
    os.environ["R147_OPEN"] = "0" if REH else "1"; from back147 import P, lim; import family151 as F, lines151 as L
    D = P("live"); return F.World(D.O, D.H, D.L, D.C, D.V, D.el, D.dates, np.array([lim(d) for d in D.dates]), weight=weight, which=which or L.LINES), D


def partB(kind):
    global W
    import family151 as F, multiprocessing as mp
    W, D = saudi_world(kind != "plain"); V = F.names(); mon = W.dates.year.values * 12 + W.dates.month.values; say(kind, W.C.shape, W.dates[-1].date(), round(time.time() - T0), "s")
    with ProcessPoolExecutor(3, mp_context=mp.get_context("fork")) as ex: Q = list(ex.map(yearB, YEARS))
    R = pd.concat([q[0] for q in Q], ignore_index=True); O = dict(kind=kind, last=str(W.dates[-1].date())); 
    for n in (1, 5, 20):
        X = [x for q in Q for i, x in q[2].items() if i in q[1][:n] and len(x)]; X = pd.concat(X, ignore_index=True); r = F.net(X.raw.values); m = mon[X.i.values.astype(int)]
        for nm, k in ((BIG, X.y.values >= int(START[:4])), (SMALL, X.y.values >= int(WINS[1][1][:4]))): a, t = F.tmonth(r[k], m[k]); b, u = F.tmonth((r - X.avg.values)[k], m[k]); O[f"best{n} {nm}"] = dict(trades=int(k.sum()), net=round(100 * a, 2), t=round(t, 1), over=round(100 * b, 2), t_over=round(u, 1), won=round(100 * float((r[k] > 0).mean())))
    O["choices"] = [dict(year=YEARS[z], rule=list(V[q[1][0]]), promised=round(100 * float(q[0].on[q[1][0]]), 2), paid=round(100 * float(q[0].o1[q[1][0]] / q[0].n1[q[1][0]]), 2) if q[0].n1[q[1][0]] else None, trades=int(q[0].n1[q[1][0]])) if q[1] else dict(year=YEARS[z]) for z, q in enumerate(Q)]
    O["link_of_mark_with_next_year"] = {int(y): round(float(g[g.n1 >= 5].mark.corr((g.o1 / g.n1)[g.n1 >= 5], method="spearman")), 2) for y, g in R.groupby("y")}; O["all_rules_over"] = {int(y): round(100 * float(g.o1.sum() / g.n1.sum()), 2) for y, g in R.groupby("y")}; O["by_behaviour"] = {b: {int(y): round(100 * float(g.o1.sum() / g.n1.sum()), 2) for y, g in R[R.v.map(lambda i: V[i][0]) == b].groupby("y")} for b in "riatx"}
    save("B_" + kind, O); [say(k, json.dumps(v)) for k, v in O.items()]; say(round(time.time() - T0), "s")


# ------------------------------------------------------------------ C
def windows(J, h=20, step=5):
    import feet151 as FT; o = {}
    for nm, a in WINS: o[nm] = {k: [round(float(v[0]), 2), round(float(v[1]), 1)] for k, v in FT.tell(J.loc[a:], h, step).items()}; o[nm]["evenings"] = len(J.loc[a:])
    return o


def partC_sa():
    import feet151 as FT, family151 as F
    W, D = saudi_world(which=["m", "b"]); X, U = FT.feet(W), FT.usual(W); O = dict(last=str(W.dates[-1].date())); T, N = W.C.shape; JJ = {h: FT.judge(W, h, 5, START, None, X, U) for h in (5, 20, 40, 60)}; [O.__setitem__(f"{h} sessions", windows(J, h)) for h, J in JJ.items()]; O["shares"] = int(JJ[20].n.mean()); O["by_year"] = {int(y): round(100 * float(g.ic.mean()), 1) for y, g in JJ[20].groupby(JJ[20].index.year)}
    i0 = int(np.searchsorted(W.dates, pd.Timestamp(START))); M = np.full((T, N), np.nan); _ = None
    for t in range(i0 - 2, T): e, m, _, _ = FT.evening(X, None, W.el, t); M[t, e] = FT.place(m)
    ev = np.arange(i0, T - 21, 5); r = np.where(np.isfinite(W.O), W.O, np.nan); res = np.array([r[t + 21] / r[t + 1] - 1 for t in ev]); res = np.where(np.abs(res) < .8, res, np.nan); mk = M[ev]
    def link(m, z):
        o = []
        for a, b in zip(m, z):
            g = np.isfinite(a) & np.isfinite(b)
            if g.sum() >= 30: o.append(np.corrcoef(FT.place(np.where(g, a, np.nan))[g], FT.place(np.where(g, b, np.nan))[g])[0, 1])
        return np.array(o)
    real = 100 * link(mk, res).mean(); rng = np.random.default_rng(151); mix = []
    zr = np.array([FT.place(np.where(np.isfinite(a), b, np.nan)) for a, b in zip(mk, res)])
    for _ in range(200):
        p = rng.permutation(N); q = mk[:, p]; g = np.isfinite(q) & np.isfinite(zr); a = np.where(g, q, 0); b = np.where(g, zr, 0); n = g.sum(1); a = np.where(g, a - (a.sum(1) / n)[:, None], 0); b = np.where(g, b - (b.sum(1) / n)[:, None], 0); mix.append(100 * np.nanmean(np.where(n >= 30, (a * b).sum(1) / np.sqrt((a * a).sum(1) * (b * b).sum(1)), np.nan)))          # an evening with too few pairs counts for nobody
    O["luck"] = dict(real=round(real, 2), beats=int((np.array(mix) < real).sum()), of=200, highest_mix=round(max(mix), 2))
    late = np.array([r[t + 22] / r[t + 2] - 1 for t in ev[:-1]]); late = np.where(np.abs(late) < .8, late, np.nan); z = 100 * link(mk[:-1], late); k = len(z) // 4; g = z[:k * 4].reshape(k, 4).mean(1); O["one evening late"] = [round(float(z.mean()), 2), round(float(g.mean() / g.std(ddof=1) * np.sqrt(k)), 1)]
    # information: beyond the live ranker, and the book of 20 places
    import saudi; B, _ = saudi.load(); PC = pd.DataFrame(np.asarray(B.PCT, float), index=B.dates, columns=[str(c) for c in B.cols]).reindex(index=W.dates, columns=D.cols).values; o = []
    for t in ev:
        z = np.where(np.isfinite(r[t + 21] / r[t + 1]) & (np.abs(r[t + 21] / r[t + 1] - 1) < .8), r[t + 21] / r[t + 1] - 1, np.nan); g = np.isfinite(M[t]) & np.isfinite(PC[t]) & np.isfinite(z)
        if g.sum() < 40: continue
        a, b, c = (FT.place(np.where(g, x, np.nan))[g] for x in (M[t], PC[t], z)); rest = a - np.polyval(np.polyfit(b, a, 1), b); o.append((W.dates[t], np.corrcoef(b, c)[0, 1], np.corrcoef(rest, c)[0, 1], np.corrcoef(.5 * a + b, c)[0, 1]))
    Q = pd.DataFrame(o, columns=["date", "ranker", "footprints beyond the ranker", "ranker + half a vote"]).set_index("date"); O["next to the ranker"] = {nm: {c: [round(100 * float(Q.loc[a:][c].mean()), 1), round((lambda x: float(x.mean() / x.std(ddof=1) * np.sqrt(len(x))))(Q.loc[a:][c].values[:len(Q.loc[a:]) // 4 * 4].reshape(-1, 4).mean(1)), 1)] for c in Q.columns} for nm, a in WINS}
    def book(n, step, buf, a, cost, off):
        held = set(); q = []
        for t in range(int(np.searchsorted(W.dates, pd.Timestamp(a))) + off, T - step - 1, step):
            m = M[t]; e = np.flatnonzero(np.isfinite(m) & np.isfinite(r[t + 1])); rk = (-m[e]).argsort().argsort() / len(e); pos = dict(zip(e, rk)); keep = {j for j in held if pos.get(j, 1) < buf}; new = [j for j in e[np.argsort(-m[e])] if j not in keep][:max(0, n - len(keep))]; now = list(keep | set(new)); z = np.where(np.isfinite(r[t + 1 + step]), r[t + 1 + step], W.F[t + 1 + step]) / r[t + 1] - 1; z = np.where(np.abs(z) < .8, z, np.nan); q.append(np.nanmean(z[now]) - cost * len(new) / n - np.nanmean(z[e])); held = set(now)
        q = np.array(q); return 100 * q.mean() * 250 / step, q.mean() / q.std(ddof=1) * np.sqrt(len(q))
    O["book of 20, points a year over holding every share (t)"] = {f"{nm} at {100*c:.1f}%": [round(float(x), 1) for x in np.mean([book(20, 20, .4, a, c, f) for f in (0, 5, 10, 15)], 0)] for nm, a in WINS for c in (.004, .008)}
    a, b = O["20 sessions"][BIG], O["20 sessions"][SMALL]; O["lines"] = {"1 rank link": a["ic"][1] >= 2 and a["ic"][0] > 0 and b["ic"][0] > 0, "2 beyond the usual signs": a["beyond"][1] >= 1.65 and a["beyond"][0] > 0 and b["beyond"][0] > 0, "3 best and worst fifth": all(x["best"][0] > 0 > x["worst"][0] for x in (a, b)), "5 luck": O["luck"]["beats"] >= 190, "6 one evening late": O["one evening late"][0] > 0 and O["one evening late"][1] >= 1.65}
    save("C_sa", O); [say(k, json.dumps(v)) for k, v in O.items()]; say(round(time.time() - T0), "s")


def countryC(mk):
    import world152 as W2, family151 as F, feet151 as FT
    try: W = W2.world(mk); W = F.World(W.O, W.H, W.L, W.C, W.V, W.el, W.dates, None, which=["m", "b"]); return mk, FT.judge(W, 20, 20, START, None, need=12)
    except Exception as e: return mk, repr(e)


def partC_world():
    os.environ["R152_OPEN"] = "0" if REH else "1"; import world152 as W2
    with ProcessPoolExecutor(3) as ex: R = dict(ex.map(countryC, W2.FOLD))
    A = {k: v for k, v in R.items() if not isinstance(v, str) and len(v) > 20}; O = dict(countries=len(A), left_out=[k for k in R if k not in A])
    for nm, a in WINS:
        Z = pd.DataFrame({k: v.loc[a:].mean() for k, v in A.items()}).T; O[nm] = {}
        for c in Z.columns[1:]: x = 100 * Z[c].dropna(); O[nm][c] = [round(float(x.mean()), 2), round(float(x.mean() / x.std() * np.sqrt(len(x))), 1), int((x > 0).sum()), len(x)]
        if nm == BIG: O["by_country"] = {k: round(100 * float(v), 1) for k, v in Z.ic.items()}
    z = O[BIG]["ic"]; O["lines"] = {"4 forty countries": z[0] > 0 and z[1] >= 2 and z[2] >= 24}; save("C_world", O); [say(k, json.dumps(v)) for k, v in O.items()]; say(round(time.time() - T0), "s")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "A": partA(a[1] if len(a) > 1 else "run")
    elif a[0] == "B": partB(a[1])
    elif a[1] == "sa": partC_sa()
    else: partC_world()
