"""Round 146: how far will a Saudi share move in 5, 10 or 21 sessions, and how often does it break a floor or a ceiling on the way?
The recipe of round 136 (facts136.build), without report dates, taught every January on Saudi shares alone ("own"), was meant to be judged. In practice it was not clearly better at chances than a plain mix, half the swing of the last 20 closes and half that of the last 250 ("mix"). So the plain mix is the judged one. Beside it: the swing of the last 60 closes ("simple"), the recipe ("own") and the US formula as it stands ("us"), all with the same kind of chance table.
python3 chance146.py rehearse                2007-2019, nothing later is loaded -> rehearsal146.json
R146_OPEN=1 python3 chance146.py exam        2020-26 with the check on 2023-26, once -> exam146.json   (plan: PREREG.md)
R146_OPEN=1 python3 chance146.py trunc       cut-data test (forecasts only)"""
import os, sys, json, time, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", "../r136", "../r100", "../tadawul", "../../fable")]
import facts136 as F, learn136 as N, judge136 as J, second136 as S2
from scipy.special import ndtr
WORK = os.environ["RE_WORK"].rstrip("/"); TOP = os.path.dirname(WORK); OPEN = os.environ.get("R146_OPEN") == "1"; HZ = (5, 10, 21); XS = (.03, .05, .10, .15); CELLS = [(h, x, s) for h in HZ for x in XS for s in "du"]; PRICE0 = 3.63; BINS, NB = S2.BINS, S2.NB; HI = J.GROUPS
F.splitfactor = lambda d, c: np.ones((len(d), len(c)), "float32"); LEV = np.log([.010, .016, .025, .045])                     # Saudi shares are calmer: four levels of their own


def panels(last=None):
    """the two Saudi price tables: the library 2001-2012 and the live table from 2010; cut at `last`."""
    S = pickle.load(open(f"{WORK}/r100_snapshot.pkl", "rb")); ix = S["dates"]; end = pd.Timestamp("2019-12-31") if not OPEN else ix[-1]; end = min(end, pd.Timestamp(last)) if last else end
    import library as LB
    P = LB.panel(start="2001-01-01", end="2012-12-31"); T = [("old", P["C"], P["O"], P["H"], P["L"], P["V"] if "V" in P else P["VAL"] / P["C"], P["VAL"], P["elig"], "2003-06-01", "2012-12-31"), ("live", S["PC"], S["O"], S["H"], S["L"], S["V"], S["VAL"], S["elig"], "2013-01-01", "2099-01-01")]; O = []
    for nm, C, o, h, l, v, val, el, a, b in T:
        k = int(np.searchsorted(C.index.values, np.datetime64(end), side="right")); cut = lambda x: x.reindex(index=C.index, columns=C.columns).iloc[:k]
        C_, o, h, l, v, val, el = C.iloc[:k], cut(o), cut(h), cut(l), cut(v), cut(val), cut(el).fillna(False).astype(bool); O.append((nm, C_, o, h, l, v, val, el, a, b))
    return O


def rows(last=None, step=5):
    """every fifth evening x liquid share: facts, what came."""
    W = []
    for nm, C, o, h, l, v, val, el, a, b in panels(last):
        d = C.index; V = val.values.astype(float); med = pd.DataFrame(V).rolling(60, min_periods=20).median().values; e = el.values & (med >= 3e6) & np.isfinite(C.values); M = dict(o=o.values.astype("float32"), h=h.values.astype("float32"), l=l.values.astype("float32"), c=C.values.astype("float32"), v=v.values.astype("float32"), val=V)
        f = max(300, int(np.searchsorted(d.values, np.datetime64(a)))); ev = np.arange(f, len(d), step); ev = ev[d[ev] <= pd.Timestamp(b)]
        if len(ev): O, X, *_ = F.build(d, [str(c) for c in C.columns], M, ev, None, None, True, (e, np.where(e, med, np.nan))); W.append((d, [str(c) for c in C.columns], O, X))
    names = list(W[0][3]); D = type("D", (), {})(); D.names = names; D.day = np.concatenate([d.values[O["ti"]] for d, _, O, _ in W]); D.sym = np.concatenate([np.array(c)[O["si"]] for _, c, O, _ in W]); D.X = np.column_stack([np.concatenate([x[k] for *_, x in W]) for k in names]).astype("float32"); D.X[:, names.index("price")] = PRICE0
    D.z = {k: np.concatenate([O[k] for _, _, O, _ in W]) for k in W[0][2]}; D.col = lambda k: D.X[:, names.index(k)]; D.year = pd.DatetimeIndex(D.day).year.values
    sw = lambda C, k: np.log(np.log(C.where(C > 0)).diff().where(lambda x: x.abs() <= .25).rolling(k, min_periods=int(.7 * k)).std().clip(lower=1e-4)).values          # ln of the plain swing of the last k closes
    P_ = {nm: C for nm, C, *_ in panels(last)}; W2 = [(P_["old"] if str(d[-1])[:4] == "2012" or d[0].year < 2009 else P_["live"], O) for d, _, O, _ in W]; D.mix = np.concatenate([(.5 * sw(C, 20) + .5 * sw(C, 250))[O["ti"], O["si"]] for C, O in W2]); D.age = np.concatenate([np.cumsum(np.isfinite(C.values), 0)[O["ti"], O["si"]] for C, O in W2])
    lim_ = lambda C: (np.log(C.where(C > 0)).diff().abs() >= np.log(1.094)).values; D.limit = np.concatenate([lim_(C)[O["ti"], O["si"]] for C, O in W2])
    for h in HZ:                                                                 # the day on which the result is known
        D.z[f"end{h}"] = np.concatenate([d.values[np.minimum(O["ti"] + h, len(d) - 1)] for d, _, O, _ in W])
        if last or not OPEN: pass
    return D


def swings(D, years):
    """ln of the expected swing of a day: 'us' = the US formula of that year, 'own' = taught each January on Saudi shares alone, 'simple' = the last 60 closes."""
    A = N.matrix(D, "A", np.zeros(len(D.year))); U = {}; S = {k: {h: np.full(len(D.year), np.nan) for h in HZ} for k in ("us", "own", "simple", "mix")}; tag = "open_2007_2026" if OPEN else "design_2007_2019"; b = pickle.load(open(f"{TOP}/r144/bookA_{tag}.pkl", "rb"))["b"]
    for h in HZ:
        S["simple"][h] = D.col("sd60").astype(float); S["mix"][h] = np.where(np.isfinite(D.mix), D.mix, S["simple"][h]); y = D.z[f"y{h}"].astype(float)
        for q in years:
            te = D.year == q; S["us"][h][te] = A[te] @ b[max(q, 2007), h]; tr = D.z[f"end{h}"] < np.datetime64(f"{q}-01-01")
            if (tr & np.isfinite(y)).sum() > 5000: S["own"][h][te] = A[te] @ N.line(A[tr], y[tr])
    return S


def hats(s):
    x = np.clip(s, LEV[0], LEV[-1]); W = np.zeros((len(LEV), len(x))); i = np.clip(np.searchsorted(LEV, x, side="right") - 1, 0, len(LEV) - 2); f = (x - LEV[i]) / (LEV[i + 1] - LEV[i]); n = np.arange(len(x)); W[i, n] = 1 - f; W[i + 1, n] = f; return W


def table(D, s, h, day0, kind="R"):
    """share of cases below each number of expected swings, for four levels of wildness, from Saudi results known before day0."""
    r = D.z[f"{kind}{h}"].astype(float); g = (D.z[f"end{h}"] < day0) & np.isfinite(s) & np.isfinite(r) & (r > -1); z = np.log1p(r[g]) / (np.exp(s[g]) * np.sqrt(h)); b = np.clip(((z - BINS[0]) / .05).astype(int), 0, NB - 1); W = hats(s[g]); every = np.bincount(b, minlength=NB).astype(float); T = np.empty((len(LEV), NB + 1))
    for j in range(len(LEV)): c = np.bincount(b, W[j], NB); c = c if c.sum() >= 500 else every; T[j] = np.r_[0, np.cumsum(c)] / c.sum()
    return T


def chances(D, S, years, cells=CELLS, kind="R"):
    P = np.full((len(D.year), len(cells)), np.nan); q = pd.DatetimeIndex(D.day).to_period("Q"); K = {"d": "lo", "u": "hi"} if kind == "way" else {"d": "R", "u": "R"}
    for p in q[np.isin(D.year, list(years))].unique():
        te = np.flatnonzero(q == p); day0 = np.datetime64(p.start_time.date())
        for h in HZ:
            s = S[h][te]; T = {k: table(D, S[h], h, day0, k) for k in set(K.values())}; W = hats(np.where(np.isfinite(s), s, LEV[1]))
            for c, (hh, x, sd) in enumerate(cells):
                if hh != h: continue
                z = np.log(1 - x if sd == "d" else 1 + x) / (np.exp(s) * np.sqrt(h)); w = np.clip((z - BINS[0]) / .05, 0, NB - 1e-9); w = np.where(np.isfinite(w), w, 0.); i = w.astype(int); f = w - i; t = T[K[sd]]; v = sum(W[j] * (t[j][i] * (1 - f) + t[j][i + 1] * f) for j in range(len(LEV))); P[te, c] = np.where(np.isfinite(s), v if sd == "d" else 1 - v, np.nan)
    return np.clip(P, N.LOW, 1 - N.LOW)


def broke(D, cells=CELLS, kind="R"):
    Y = np.full((len(D.year), len(cells)), np.nan)
    for c, (h, x, s) in enumerate(cells): r = D.z[f"R{h}" if kind == "R" else f"{'lo' if s == 'd' else 'hi'}{h}"].astype(float); Y[:, c] = np.where(np.isfinite(r), (r < -x) if s == "d" else (r > x), np.nan)
    return Y


def bell(D, cells=CELLS):
    sd = np.exp(D.col("sd60").astype(float)); return np.clip(np.stack([ndtr(np.log(1 - x) / (sd * np.sqrt(h))) if s == "d" else ndtr(-np.log(1 + x) / (sd * np.sqrt(h))) for h, x, s in cells], 1), N.LOW, 1 - N.LOW)


def gain(D, g, P, Q, Y, side=None):
    c = np.ones(len(CELLS), bool) if side is None else np.array([x[2] == side for x in CELLS]); m = np.nanmean(Y[g][:, c], 0); z = -(m * np.log(m) + (1 - m) * np.log(1 - m)); d = np.nanmean((J.loss(Q[g][:, c], Y[g][:, c]) - J.loss(P[g][:, c], Y[g][:, c])) / z, 1); e = pd.Series(d).groupby(D.day[g]).mean().values; return round(100 * float(np.nanmean(e)), 2), round(J.nw(e, 5), 1)


def practice(): rehearse()


def one_in_20(D, S, win):
    """the price below which one case in 20 should end: how often did it end lower? (of 100), and the same for one in 20 above"""
    P = {}
    for h in HZ:
        s, r, yrs = S[h], D.z[f"R{h}"].astype(float), range(min(a for a, _ in win.values()), max(b for _, b in win.values()) + 1); q = pd.DatetimeIndex(D.day).to_period("Q"); lo, hi = np.full(len(s), np.nan), np.full(len(s), np.nan)
        for p in q[np.isin(D.year, list(yrs))].unique():
            te = np.flatnonzero((q == p) & np.isfinite(s)); T = table(D, s, h, np.datetime64(p.start_time.date())); W = hats(s[te]); C = sum(W[j][:, None] * T[j][None] for j in range(len(LEV))); e = np.arange(NB + 1) * 1e-12; sc = np.exp(s[te]) * np.sqrt(h); z = np.array([np.interp([.05, .95], c + e, BINS) for c in C]); lo[te], hi[te] = np.expm1(z[:, 0] * sc), np.expm1(z[:, 1] * sc)
        for k, (a, b) in win.items(): g = (D.year >= a) & (D.year <= b) & np.isfinite(lo) & np.isfinite(r); P[f"{h}|{k}"] = [round(100 * float((r[g] < lo[g]).mean()), 1), round(100 * float((r[g] > hi[g]).mean()), 1), round(100 * float(lo[g].mean()), 1), round(100 * float(hi[g].mean()), 1)]
    return P


def gain2(D, g, P, Q, Y, side=None):
    """how much smaller the penalty of P is than that of Q, in % of the loss of always saying the average; evening by evening."""
    return gain(D, g, P, Q, Y, side)


def fell(D, h):
    """what the average share of the list did until the end, evening by evening."""
    r = D.z[f"R{h}"].astype(float); f = pd.Series(np.where(r > -1, r, np.nan)).groupby(D.day).transform("mean"); return f.values


JUDGED = "mix"


def play(D, S, win, name):
    """the four lines of the plan for the judged version, beside it everything that is only reported."""
    W0 = JUDGED
    big, late = list(win); yrs = range(min(a for a, _ in win.values()), max(b for _, b in win.values()) + 1); Y = broke(D); P = {w: chances(D, S[w], yrs) for w in S}; every = np.all([np.isfinite(P[w]).all(1) for w in P], 0); g = {k: every & (D.year >= a) & (D.year <= b) for k, (a, b) in win.items()}; O = dict(cases={k: [int(w.sum()), int(len(np.unique(D.day[w])))] for k, w in g.items()}); L = {}; print("cases, evenings:", O["cases"])
    O["honest"] = {}; good = {}
    for way in P:
        for k, w in g.items():
            for s_ in "du":
                for h in HZ: c = np.array([x[0] == h and x[2] == s_ for x in CELLS]); r = J.honest(P[way], Y, w, c); O["honest"][f"{way} {s_} {h} {k}"] = r; good[way, s_, h, k] = all(t >= q - 2 for a, b, n, q, t in r if n >= 500 and .8 <= a < .98)
    for k in win: [print(f"  {'floors  ' if s_ == 'd' else 'ceilings'} {h:2d} sessions {k}: {J.say(O['honest'][f'{W0} {s_} {h} {k}'])}") for s_ in "du" for h in HZ]
    O["size"] = {k: {h: {v: round(float(np.sqrt(np.nanmean((D.z[f"y{h}"][w].astype(float) - S[v][h][w]) ** 2))), 4) for v in S} for h in HZ} for k, w in g.items()}; print("  error of the size:", O["size"])
    O["gain"] = {f"{W0} against {q}": {k: {n: gain(D, w, P[W0], P[q], Y, s_) for n, s_ in (("all", None), ("floors", "d"), ("ceilings", "u"))} for k, w in g.items()} for q in P if q != W0}; [print("  smaller penalty,", k, v) for k, v in O["gain"].items()]; O["sort"] = {}
    for s_ in "du":
        c = CELLS.index((10, .05, s_)); f = pd.DataFrame(dict(t=D.day, p=P[W0][:, c], y=Y[:, c], yr=D.year))[every].dropna(); f["r"] = f.groupby("t").p.rank(pct=True)
        for k, (a, b) in win.items(): x = f[(f.yr >= a) & (f.yr <= b)]; O["sort"][f"{s_} {k}"] = [round(100 * float(v), 1) for v in (x.y[x.r <= .2].mean(), x.y.mean(), x.y[x.r > .8].mean(), x.p[x.r <= .2].mean())]
    print("  5% within 10 sessions, broke of 100 [calmest fifth, all, wildest fifth, said for the calmest]:", O["sort"])
    L["1 honest: promises of 80 to 98 come true at most 2 points less often than said, floors and ceilings, each time, both windows"] = all(good[W0, s_, h, k] for s_ in "du" for h in HZ for k in win)
    L["2 error of the size at least 5% smaller than with 'the last 60 closes', each time, both windows"] = all(O["size"][k][h][W0] <= .95 * O["size"][k][h]["simple"] for k in win for h in HZ)
    L["3 smaller penalty for wrong chances than with 'the last 60 closes', t of 2.5 in the big window, smaller in the late one"] = O["gain"][f"{W0} against simple"][big]["all"][1] >= 2.5 and O["gain"][f"{W0} against simple"][late]["all"][0] > 0
    L["4 the calmest fifth breaks a 5% floor within 10 sessions at most three quarters as often as all shares, both windows"] = all(O["sort"][f"d {k}"][0] <= .75 * O["sort"][f"d {k}"][1] for k in win); O["lines"] = {k: bool(v) for k, v in L.items()}; [print(f"  {'HOLDS' if v else 'FAILS'} {k}") for k, v in O["lines"].items()]
    O["honest, version by version"] = {w: {k: [f"{s_}{h}" for s_ in "du" for h in HZ if not good[w, s_, h, k]] for k in win} for w in P}; print("  not honest within 2 points:", O["honest, version by version"]); O["one in 20"] = one_in_20(D, S[W0], win); print("  one in 20 [ended lower, higher, of 100; the two prices, %]:", O["one in 20"])
    # storms, new shares, limit days, quarters
    O["storm"] = {}
    for h in HZ:
        m = fell(D, h); c = [i for i, x in enumerate(CELLS) if x[0] == h and x[2] == "d"]
        for nm, lo, hi in (("fell over 10%", -1, -.10), ("fell 5 to 10%", -.10, -.05), ("everything else", -.05, 9)):
            w = g[big] & (m > lo) & (m <= hi); p, y = 1 - P[W0][w][:, c], 1 - Y[w][:, c]; q = (p >= .88) & (p < .92) & np.isfinite(y); O["storm"][f"{h}|{nm}"] = [int(q.sum()), int(len(np.unique(D.day[w]))), round(100 * float(p[q].mean()), 1) if q.any() else None, round(100 * float(y[q].mean()), 1) if q.any() else None]
    print("  floors promised at about 90 [cases, evenings, said, held]:", O["storm"]); T = dict(under_a_year=D.age < 250, at_the_limit_tonight=D.limit); O["special"] = {}
    for nm, w0 in T.items(): w = g[big] & w0; O["special"][nm] = [int(w.sum()), J.honest(P[W0], Y, w, np.array([x[2] == "d" for x in CELLS])), J.honest(P[W0], Y, w, np.array([x[2] == "u" for x in CELLS]))]; print(f"  {nm} ({int(w.sum())} rows): floors {J.say(O['special'][nm][1])} | ceilings {J.say(O['special'][nm][2])}")
    qn = pd.DatetimeIndex(D.day).to_period("Q"); c = np.array([x[2] == "d" for x in CELLS]); p, y = 1 - P[W0][:, c], 1 - Y[:, c]; q = (p >= .88) & (p < .92) & np.isfinite(y); O["quarters"] = {str(z): [round(100 * float(y[(qn == z)[:, None] & q].mean()), 1), int(((qn == z)[:, None] & q).sum())] for z in qn[g[big]].unique() if ((qn == z)[:, None] & q).sum() >= 50}; v = sorted(x[0] for x in O["quarters"].values()); print(f"  floors promised at about 90, quarter by quarter: middle {np.median(v)}, one in ten below {np.quantile(v, .1):.0f}, worst {v[0]}; {len(v)} quarters"); O["years"] = {int(y_): {q_: gain(D, every & (D.year == y_), P[W0], P[q_], Y) for q_ in ("simple", "own")} for y_ in yrs if (every & (D.year == y_)).sum() > 300}; print("  by year:", O["years"], flush=True)
    json.dump(O, open(os.path.join(HERE, name), "w"), indent=1, default=str); return O


def rehearse(): D = rows(); assert D.day.max() <= np.datetime64("2019-12-31"); play(D, swings(D, range(2006, 2020)), {"2010-19": (2010, 2019), "2016-19": (2016, 2019)}, "rehearsal146_mix.json" if JUDGED == "mix" else "rehearsal146_recipe.json")


def exam():
    assert OPEN, "opens only with R146_OPEN=1, after the plan is pushed"; D = rows(); play(D, swings(D, range(2006, 2027)), {"2020-26": (2020, 2026), "2023-26": (2023, 2026)}, "exam146.json")


def trunc():
    """the forecasts and chances of an evening must be the same when every later price is missing. The recipe ("own", reported only) may differ by a hair: a share without a past gets the middle value of all rows as a filler."""
    assert OPEN; D = rows(); S = swings(D, range(2006, 2027)); out = {}
    for d in ("2020-03-12", "2021-11-11", "2023-08-17", "2026-06-25"):
        E = rows(last=d); Se = swings(E, range(2006, int(d[:4]) + 1)); t = E.day.max(); a, b = D.day == t, E.day == t; y = int(d[:4]); m = {}
        for w in ("mix", "simple", "own"):
            assert a.sum() == b.sum(); m[w] = max(max(float(np.nanmax(np.abs(S[w][h][a] - Se[w][h][b]))) for h in HZ), float(np.nanmax(np.abs(chances(D, S[w], [y])[a] - chances(E, Se[w], [y])[b]))))
        out[d] = [str(t)[:10], int(a.sum()), m]; print(d, out[d], "PASS" if max(m["mix"], m["simple"]) < 1e-9 else "FAIL", flush=True)
    json.dump(out, open(os.path.join(HERE, "trunc146.json"), "w"), indent=1)


if __name__ == "__main__":
    if len(sys.argv) > 2: JUDGED = sys.argv[2]
    dict(practice=practice, rehearse=rehearse, exam=exam, trunc=trunc)[sys.argv[1]]()
