"""Round 135: the mark J of round 134, unchanged, as a lean. Tables for the page's version, the 12 neighbours, part B (the rule's own buys).
python3 lean135.py why          report facts for the 200 with the market = the average of these 200   -> <root>/r134/<design|open>/why_us200p.npz
python3 lean135.py near         the 12 neighbours on the old years (part A, the last check before the exam)
python3 lean135.py buys         part B on the old years"""
import os, sys, json, time, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r134", "../r131", "../r132", "../r133")]
import facts134 as F, learn134 as LN, judge134 as J, facts133 as W, filings132 as R
from judge131 import nw
from scipy.special import ndtr
P, K = F.P, F.NAMES.index; FIRST = "2005-01-01"
ERAS = [("2020-26", "2020-01-01", "2026-12-31"), ("2023-26", "2023-01-01", "2026-12-31")] if P.OPEN else [("2005-12", "2005-01-01", "2012-12-31"), ("2013-19", "2013-01-01", "2019-12-31"), ("2005-19", "2005-01-01", "2019-12-31")]


def why():
    """the lines of why134.table with one change: the market is the average of the evening's 200 most traded (what the page can see)."""
    t0 = time.time(); dates, cols, M = P.load(); C = R.mine(); D = pickle.load(open(f"{P.TOP}/r133/reports.pkl", "rb")); z = np.load(f"{F.ROOT}/us200.npz"); ti, si = z["ti"], z["si"]; el = np.zeros((len(dates), len(cols)), bool); el[ti, si] = True
    lc = np.log(F.F1.ffill(np.asarray(M["c"], "float32"))).astype("float64"); r = np.diff(lc, axis=0, prepend=np.nan); r[~np.isfinite(r)] = np.nan; mk = np.nan_to_num(np.nanmean(np.where(el, r, np.nan), 1)); f = int(np.searchsorted(dates.values, np.datetime64("2003-06-01"))); u = np.unique(si); pos = np.full(len(cols), -1); pos[u] = np.arange(len(u))
    r = r[f:, u]; mk = mk[f:]; r0 = np.nan_to_num(r); T, N = r.shape; dt = dates[f:]; ok = np.isfinite(r); roll = lambda a: pd.DataFrame(a).rolling(250, min_periods=200).sum().values; n = roll(ok.astype(float)); m2 = mk[:, None]; sr, sm = roll(r0), roll(np.where(ok, m2, 0.)); srm, smm, srr = roll(r0 * m2), roll(np.where(ok, m2 * m2, 0.)), roll(r0 * r0)
    vm = smm / n - (sm / n) ** 2; b = (srm / n - sr / n * sm / n) / vm; se = np.sqrt(np.maximum(srr / n - (sr / n) ** 2 - b * b * vm, 1e-12)); G = np.zeros((T, N), bool); eight = np.full((T, N), -10 ** 6, "int32")
    for q, j in enumerate(u):
        x = D.get(C.get(cols[j]))
        if x is None: continue
        k = W.sessions(dt, x[0]); g = (k < T) & (k > 0); G[:, q] = W.flags(T, k[g]); h = k[g & (x[1] == 0)]; eight[h, q] = h; eight[:, q] = np.maximum.accumulate(eight[:, q])
    A = {q: (np.cumsum(np.where(g, r0, 0.), 0), np.cumsum(np.where(g, m2, 0.), 0)) for q, g in (("quiet", ~G), ("news", G))}; cg = np.cumsum(G, 0); g = np.flatnonzero(dates.values[ti] >= np.datetime64(FIRST)); t, s = ti[g] - f, pos[si[g]]
    def part(q, h): a, c = A[q]; L = lambda x: x[t, s] - x[t - h, s]; return (L(a) - b[t, s] * L(c)) / (se[t, s] * np.sqrt(h))
    known = t - eight[t, s] <= 275; X = {"quiet5": part("quiet", 5), "quiet20": part("quiet", 20), "news20": part("news", 20), "news60": part("news", 60)}; full = lambda v, d=np.nan, ty="float32": (lambda a: (a.__setitem__(g, v), a)[1])(np.full(len(ti), d, ty)); X = {k: np.where(known, v, np.nan) for k, v in X.items()}
    rep = lambda h: full(np.where(known, (cg[t, s] - cg[t - h, s]) > 0, -1), -1, "int8"); np.savez(f"{F.ROOT}/why_us200p.npz", Q=full(votes(X, W.FACTS, t)), report3=rep(3), report20=rep(20), **{k: full(v) for k, v in X.items()}); print(P.TAG, len(g), f"rows, {known.mean():.0%} with reports, {time.time()-t0:.0f} s")


def votes(X, spec, t):
    """equal votes as places of the evening's list, unknown = the middle (round 133), then the place of the sum. t sorted."""
    v = np.zeros(len(t))
    for k, sg in spec.items(): q = pd.Series(X[k]).groupby(t); v += np.nan_to_num(((q.rank() - .5) / q.transform("count") - .5).values) * sg
    q = pd.Series(v).groupby(t); return ((q.rank() - .5) / q.transform("count")).values


def load(src, first=FIRST):
    """rows of one list with the marks: src us200p (the page's version), us200, us1000, us2000."""
    base = src.rstrip("p"); d = J.load(base, first); w = np.load(f"{F.ROOT}/why_{src}.npz"); z = np.load(f"{F.ROOT}/{base}.npz"); g = z["dates"][z["ti"]] >= np.datetime64(first); d["w"] = {k: w[k][g] for k in w.files}; d["u"] = np.unique(d["ti"], return_inverse=True)[1]; d["R"] = J.pos(LN.rule(d["X"]), d["u"]); d["Q"] = d["w"]["Q"]; d["J"] = J.pos(d["Q"] + d["R"], d["u"]); return d


def rule(d, strong="up120", calm=F.CALM): X = d["X"]; return J.pos(np.where(X[:, K("weather")] > calm, X[:, K(strong)] * ndtr(-X[:, K("z3")]), ndtr(-X[:, K("S")])), d["u"])


def later(d, z):
    """the mark of the evening before (bought one open later): the row takes the mark its share had one session earlier."""
    a = d["ti"].astype("int64") * 100000 + d["si"]; o = np.argsort(a); k = np.searchsorted(a[o], a - 100000); k = np.minimum(k, len(a) - 1); hit = a[o][k] == a - 100000; return np.where(hit, z[o][k], np.nan)


def neighbours(d):
    """name -> (mark, which result column, share of the list that counts as favourite)"""
    u, Q, R_ = d["u"], d["Q"], d["R"]; j = lambda q, r: J.pos(q + r, u); q2 = lambda drop: votes(d["w"], {k: s for k, s in W.FACTS.items() if k != drop}, d["ti"])
    return {"highest 5%": (d["J"], 1, .95), "highest 20%": (d["J"], 1, .8), "held 5 sessions": (d["J"], 0, .9), "held 20 sessions": (d["J"], 2, .9), "bought one open later": (later(d, d["J"]), 1, .9), "Q counts half": (j(.5 * Q, R_), 1, .9), "Q counts double": (j(2 * Q, R_), 1, .9), "strength of months 12 to 2": (j(Q, rule(d, "up250")), 1, .9), "calm line -0.3": (j(Q, rule(d, calm=-.3)), 1, .9), "calm line -0.9": (j(Q, rule(d, calm=-.9)), 1, .9), "Q without its 60 sessions": (j(q2("news60"), R_), 1, .9), "Q without its 5 sessions": (j(q2("quiet5"), R_), 1, .9)}


def near(show=True):
    O = {}; fm = lambda L: "".join(f"  {a:+5.2f} ({t:+4.1f})" for a, t in L); ok = {}
    for src, nm in (("us200p", "the page's 200"), ("us1000", "1-1,000")):
        d = load(src, ERAS[0][1]); V = {"J as it is": (d["J"], 1, .9), **neighbours(d)}; print(f"\n== {nm}: favourites minus average (t)" + "".join(f"{e[0]:>14s}" for e in ERAS))
        for n, (z, k, top) in V.items(): L = J.say(J.cells(d["ti"], z, d["Y"][:, k], top=top), d["dates"], ERAS); O[f"{src}|{n}"] = L; print(f"  {n:28s}" + fm(L))
        if src == "us200p": s = J.say(J.cells(d["ti"], load("us200", ERAS[0][1])["J"], d["Y"][:, 1]), d["dates"], ERAS); print(f"  {'(market of round 133 instead)':28s}" + fm(s)); O["us200|J"] = s; [O.update({f"{src}|J {key}": J.say(J.cells(d["ti"], d["J"], d["Y"][:, 1]), d["dates"], ERAS, key)}) or print(f"  {'J, ' + lab:28s}" + fm(O[f"{src}|J {key}"])) for key, lab in (("pick", "picks (2.5%)"), ("low", "lowest tenth"), ("link", "link"))]
        ok[src] = [n for n in V if n != "J as it is" and all(a > 0 for a, _ in O[f"{src}|{n}"][:2])]
    for s, L in ok.items(): print(f"{s}: {len(L)} of 12 neighbours above 0 in both windows")
    if not P.OPEN: print("  =>", "on" if min(map(len, ok.values())) >= 11 else "the round stops here")
    json.dump({k: [[round(float(x), 3) for x in v] for v in L] for k, L in O.items()}, open(os.path.join(HERE, f"near135{'' if not P.OPEN else '_open'}.json"), "w"), indent=0); return O


def buys(d, lo=0, hi=9999):
    """every buy of the frozen rule (a share already held is not bought again): row numbers, result, result of the average share over the same days, day of entry."""
    X = d["X"]; g = np.where(X[:, K("weather")] > F.CALM, (X[:, K("up120")] >= .8) & (X[:, K("z3")] <= -1.5), X[:, K("S")] <= -2.22) & np.isfinite(d["Y"][:, 3]) & (d["rk"] > lo) & (d["rk"] <= hi); i = np.flatnonzero(g); i = i[np.lexsort((d["ti"][i], d["si"][i]))]; keep = []; js = -1; free = 0
    for k in i:
        if d["si"][k] != js: js, free = d["si"][k], 0
        if d["ti"][k] >= free: keep.append(k); free = d["ti"][k] + 1 + int(d["Y"][k, 4])
    k = np.array(keep); a = d["ti"][k] + 1; b = a + d["Y"][k, 4].astype(int); return pd.DataFrame(dict(k=k, a=a, b=b, y=100 * d["Y"][k, 3], x=100 * (d["Y"][k, 3] - (d["A"][b] / d["A"][a] - 1)), fav=d["J"][k] >= .9, calm=X[k, K("weather")] > F.CALM, day=d["dates"][d["ti"][k]], rep3=d["w"]["report3"][k], j=d["J"][k], rk=d["rk"][k]))


def split(b, c="fav", y="x"):
    """difference of the means (group True minus False) with months as clusters. -> difference, t, mean True, mean False, counts"""
    q = b.dropna(subset=[y]); m = q.day.values.astype("datetime64[M]").astype(int); f = q[c].values.astype(float); v = q[y].values
    if len(q) < 30 or f.sum() < 10 or (1 - f).sum() < 10: return [np.nan] * 4 + [int(f.sum()), int((1 - f).sum())]
    A = np.column_stack([np.ones(len(q)), f]); i = np.linalg.inv(A.T @ A); c_ = i @ A.T @ v; e = v - A @ c_; s = np.zeros((2, 2))
    for g in np.unique(m): w = A[m == g].T @ e[m == g]; s += np.outer(w, w)
    n = len(np.unique(m)); V = i @ s @ i * n / (n - 1); return [c_[1], c_[1] / V[1, 1] ** .5, c_[0] + c_[1], c_[0], int(f.sum()), int((1 - f).sum())]


def table(lists, eras):
    O = {}
    for nm, src, lo, hi in lists:
        d = load(src, eras[0][1]); b = buys(d, lo, hi); b["quiet"] = b.rep3 == 0; q = b[b.rep3 >= 0]
        for lab, x, c in (("favourites / others", b, "fav"), ("calm weather only", b[b.calm], "fav"), ("other weather only", b[~b.calm], "fav"), ("no report in the last 3 sessions / one", q, "quiet")):
            r = "";
            for e, p, s in eras: z = x[(x.day >= p) & (x.day <= s)]; v = split(z, c); O[f"{nm}|{lab}|{e}"] = v; r += f"   {e}: {v[2]:+5.2f} [{v[4]}] / {v[3]:+5.2f} [{v[5]}], difference {v[0]:+5.2f} ({v[1]:+4.1f})"
            print(f"  {nm:8s} {lab:40s}{r}")
    return O


def account(eras, cut=.9):
    """the frozen account of round 111 as it is, and without the buys whose mark is known and below 0.90."""
    sys.path.insert(0, os.path.join(HERE, "../r111")); import world111 as W1; import lab108 as L; import exam107 as X7
    Wd, _ = W1.long("all"); T, N = len(Wd.dates), len(Wd.names); d = load("us200p", FIRST); cols = json.load(open(f"{P.DIR}/axes.json"))["cols"]; at = {n.split(":")[1]: j for j, n in enumerate(Wd.names)}; mark = np.full((T, N), np.nan); t = pd.Series(np.arange(T), Wd.dates).reindex(pd.DatetimeIndex(d["dates"])).values; to = np.array([at.get(c, -1) for c in cols]); g = np.isfinite(t[d["ti"]]) & (to[d["si"]] >= 0); mark[t[d["ti"][g]].astype(int), to[d["si"][g]]] = d["J"][g]
    good = ~(mark < cut); m = lambda W, G: good; O = {}; pe = W1.pearl(T); end = eras[-1][2] if P.OPEN else "2019-12-31"
    for lab, kw in (("as it is", {}), ("without buys that are no favourites", dict(c_and=m, b_and=m))):
        eq, inv, tr = Wd.go(L.book(Wd, pe, slots=8, **kw), side=.002, start=FIRST, end=min(end, "2026-12-23")); tn = X7.tnum(Wd, tr, eras); nu = X7.num(eq, eras); O[lab] = {e[0]: [100 * nu[e[0]]["g"], 100 * nu[e[0]]["dd"], tn[e[0]]["per_year"], 100 * tn[e[0]]["won"], 100 * tn[e[0]]["mean"]] for e in eras}; print(f"  account, {lab:38s}" + "   ".join(f"{e}: {v[0]:+5.1f}% a year, worst fall {v[1]:4.1f}%, {v[2]:.0f} trades a year, {v[3]:.0f}% won, mean {v[4]:+.2f}%" for e, v in O[lab].items()))
    return O


def partb():
    t0 = time.time(); O = table([("1-200", "us200p", 0, 200), ("1-1000", "us1000", 0, 1000), ("201-1000", "us1000", 200, 1000)], ERAS); O["account"] = account(ERAS); D = lambda n, e: O[f"{n}|favourites / others|{e}"]; a, b = (O["account"][k] for k in ("as it is", "without buys that are no favourites"))
    G = {"1 1-1,000: favourites better in both eras, t 2 or more": D("1-1000", "2005-12")[0] > 0 and D("1-1000", "2013-19")[0] > 0 and D("1-1000", "2005-19")[1] >= 2, "2 1-200: better over all years": D("1-200", "2005-19")[0] > 0, "3 the account: higher mean trade with the filter in both eras": all(b[e][4] > a[e][4] for e in ("2005-12", "2013-19"))}
    print(); [print(f"  {'HOLDS' if v else 'FAILS'}  {k}") for k, v in G.items()]; print("  =>", "B goes into the exam" if all(G.values()) else "B ends here", f"| {time.time()-t0:.0f} s"); O["gate"] = {k: bool(v) for k, v in G.items()}; json.dump(O, open(os.path.join(HERE, "buys135.json"), "w"), indent=0, default=float)


if __name__ == "__main__": dict(why=why, near=near, buys=partb)[sys.argv[1]]()
