"""The options forecast of the page (js/49-usopt.js) against the research code of round 136: the facts of every share, the days of results, the expected swing, the chance that a floor or a ceiling holds, and the average cost of a promise.
python3 test_usopt.py                   made-up prices, made-up reports and a made-up formula: gaps, young shares, a share that stops, evenings after the list of reports was made
python3 test_usopt.py <store>           the terminal's own documents, saved as files, against the research tables (needs RE_WORK and R131_OPEN=1): the page's prices are rounded, so small differences are allowed"""
import glob, json, os, subprocess, sys, tempfile, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); FABLE = os.path.join(HERE, "..", ".."); os.environ.setdefault("RE_WORK", "/nowhere"); [sys.path.insert(0, os.path.join(FABLE, p)) for p in ("../research/r131", "../research/r136", ".")]
import facts136 as F, learn136 as N, second136 as S2, usopt as US
ORDER = [f"q{k}" for k in F.WIN] + [f"m{k}" for k in F.WIN]; HS, XS = (5, 9, 10, 18, 21, 28, 42), (.04, .10, .17); BAD = 0


def same(name, a, b, tol):
    global BAD; a, b = np.asarray(a, float), np.asarray(b, float); f = np.isfinite(a) != np.isfinite(b); g = np.isfinite(a) & np.isfinite(b); d = float(np.abs(a - b)[g].max()) if g.any() else 0.; good = not f.any() and d <= tol; BAD += not good; print(f"  {'same ' if good else 'WRONG'} {name}: {g.sum():,} numbers, largest difference {d:.1e}" + (f", {f.sum()} missing on one side" if f.any() else ""))


def forecast(X, doc, hs=HS, xs=XS, stale=None):
    """the research formulas on a table of facts (dict name -> array): expected swing, chance of a report, chances, average cost"""
    n = len(X["q5"]); G = np.array(doc["G"]); T = {}
    for h in N.HZ:
        R = np.empty((2, 4, 601))
        for i, r in enumerate(doc["T"][str(h)]): e = np.ones(601); a = r[0]; e[:max(a, 0)] = 0; v = np.array(r[1:]) / 1e5; e[max(a, 0):a + len(v)] = v[max(-a, 0):]; R[i // 4, i % 4] = e
        T[h] = R
    own = [X[f"q{k}"] for k in F.WIN]; base = np.where(np.isfinite(own[3]), own[3], own[4]); own = [np.where(np.isfinite(x), x, base) for x in own]; lst = [X[f"m{k}"] - o for k, o in zip(F.WIN, doc["off"])]; ten = [np.nan_to_num(X[k], nan=(-4.6 if k[0] == "i" else 0.)) for k in N.TEN]; u = X["u"].astype(float); w2 = (X["e4"] + 3 * doc["m"]) / (X["n4"] + 3); O = {}
    for h in hs:
        P = N.inside(G, u, h) if stale is None else stale(G, h); RL = .5 * np.log1p(P * np.maximum(w2 - 2, 0) / h); A = np.column_stack(own + lst + [RL, 1. - X["known"]] + ten + [np.ones(n)]); a, b, w = S2.near(h); s = (1 - w) * (A @ np.array(doc["b"][str(a)])) + w * (A @ np.array(doc["b"][str(b)])); vol = np.exp(s) * np.sqrt(h); f = lambda z: (1 - w) * S2.below(T[a], z, P, s) + (w * S2.below(T[b], z, P, s) if w else 0); o = dict(s=s, P=P, RL=RL, d=[], u=[], fd=[], fu=[])
        for x in xs:
            o["d"].append(np.clip(1 - f(np.log(1 - x) / vol), .0005, .9995)); o["u"].append(np.clip(f(np.log(1 + x) / vol), .0005, .9995))
            for sd, k in (("d", "fd"), ("u", "fu")):
                z0 = np.log(1 - x if sd == "d" else 1 + x) / vol; E = -15. if sd == "d" else 15.; q = np.zeros(n); pv = None
                for i in range(241): z = z0 + (E - z0) * (i / 240) ** 2; v = (f(z) if sd == "d" else 1 - f(z)) * np.exp(z * vol); q += 0 if pv is None else np.abs(z - zp) * vol * (v + pv) / 2; pv, zp = v, z
                o[k].append(q)
        O[h] = o
    return O


def compare(X, syms, doc, page, tol, stale=None):
    """X: facts of the research code, syms: their shares, page: what node printed for the same evening"""
    P = {p["sym"]: p for p in page}; g = [i for i, s in enumerate(syms) if s in P]; Y = [P[syms[i]] for i in g]; X = {k: np.asarray(v)[g] for k, v in X.items()}; O = forecast(X, doc, stale=stale); at = lambda f: np.array([f(p) if f(p) is not None else np.nan for p in Y], float)
    own = [X[f"q{k}"] for k in F.WIN]; base = np.where(np.isfinite(own[3]), own[3], own[4]); same("the five swings", np.array([np.where(np.isfinite(x), x, base) for x in own]), np.array([[p["x"][i] for p in Y] for i in range(5)]), tol[0]); same("the middle of the list", np.array([X[f"m{k}"] - o for k, o in zip(F.WIN, doc["off"])]), np.array([[p["x"][i] for p in Y] for i in range(5, 10)]), tol[0])
    same("the ten other facts", np.array([np.nan_to_num(X[k], nan=(-4.6 if k[0] == "i" else 0.)) for k in N.TEN]), np.array([[p["x"][i] for p in Y] for i in range(12, 22)]), tol[1]); same("sessions to the next report", X["u"], at(lambda p: p["u"]), 0) if stale is None else None; same("what its reports were worth", (X["e4"] + 3 * doc["m"]) / (X["n4"] + 3), at(lambda p: p["w"]), tol[2])
    same("chance of a report until then", np.array([O[h]["P"] for h in HS]), np.array([[p["h"][str(h)]["P"] for p in Y] for h in HS]), 2e-5); same("the expected swing (ln)", np.array([O[h]["s"] for h in HS]), np.array([[p["h"][str(h)]["s"] for p in Y] for h in HS]), tol[3])
    for k, nm in (("d", "floors hold"), ("u", "ceilings hold"), ("fd", "average cost of a floor"), ("fu", "average cost of a ceiling")): same(nm, np.array([O[h][k] for h in HS]), np.array([[[p["h"][str(h)][k][i] for p in Y] for i in range(len(XS))] for h in HS]), tol[4])
    return len(g)


def node(store, q):
    f = os.path.join(store, "questions.json") if store.startswith(tempfile.gettempdir()) else os.path.join(tempfile.mkdtemp(), "q.json"); json.dump(q, open(f, "w")); r = subprocess.run(["node", os.path.join(HERE, "test_usopt.cjs"), store, f], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-2000:]; return json.loads(r.stdout)


def madeup(d, n=40, T0=800, T=380, seed=136):
    """a terminal with prices nobody ever paid, reports nobody ever wrote and a formula nobody taught"""
    g = np.random.default_rng(seed); days = pd.bdate_range("2023-11-01", periods=T0 + 40); days = days[~days.isin(pd.to_datetime(F.SHUT))][:T0]; mk = g.normal(0, .009, T0); M = {k: np.full((T0, n), np.nan) for k in "ohlc"}; rep = {}
    for j in range(n):
        r = mk * g.uniform(.4, 1.5) + g.normal(0, g.uniform(.006, .05), T0); k = np.arange(int(g.integers(5, 60)), T0, 63) + g.integers(-4, 5, len(np.arange(0, T0, 63)))[:len(np.arange(int(5), T0, 63))][:1]; k = np.unique(np.clip(np.arange(int(k[0]), T0, 63) + g.integers(-4, 5, len(range(int(k[0]), T0, 63))), 1, T0 - 1))
        if j % 5: rep[j] = k; r[k] += g.normal(0, .08, len(k))
        c = np.round(g.uniform(5, 300) * np.exp(np.cumsum(r)), 3); o = np.round(np.r_[c[0], c[:-1]] * np.exp(g.normal(0, .006, T0)), 3); M["c"][:, j] = c; M["o"][:, j] = o; M["h"][:, j] = np.round(np.maximum(o, c) * np.exp(np.abs(g.normal(0, .008, T0))), 3); M["l"][:, j] = np.round(np.minimum(o, c) * np.exp(-np.abs(g.normal(0, .008, T0))), 3)
    for a, b, j in ((600, 605, 3), (700, 712, 4), (T0 - 1, T0, 5), (0, 560, 6), (0, 760, 7), (740, T0, 8)): [M[k].__setitem__((slice(a, b), j), np.nan) for k in "ohlc"]
    M["h"][500:520, 9] = np.nan; M["o"][640:650, 10] = np.nan; syms = [f"M{j:02d}" for j in range(n)]; t = np.linspace(-15, 15, 601); from_ = lambda m, s: 1 / (1 + np.exp(-(t - m) / s))
    doc = dict(v=1, seal="2000-01-01", asof=str(days[-1])[:10], b={str(h): list(np.round(np.r_[[.17, .05, .1, .3, .3, .3, .01, .02, -.1, -.2, .9, .02, -.014, .04, -.1, .008, -.002, -.25, -.15, .01, -.04, -.03, -.5] + g.normal(0, .01, 23)], 6)) for h in N.HZ}, m=11.4, G=list(np.round(np.sort(g.uniform(0, 1, 81)), 5)), off=[.1, .09, .08, .1, .15], mid=18., shown=dict(d=[[0, 0], [66, 62], [100, 99]], u=[[0, 0], [66, 61], [100, 99]]), sh={})
    doc["T"] = {str(h): [US.trim(np.where(from_(.02 * i, .45 + .03 * i) < 2e-5, 0, np.where(from_(.02 * i, .45 + .03 * i) > 1 - 2e-5, 1, from_(.02 * i, .45 + .03 * i)))) for i in range(8)] for h in N.HZ}; return days, syms, M, rep, doc, T


def main_madeup():
    with tempfile.TemporaryDirectory() as d:
        days, syms, M, rep, doc, T = madeup(d); T0 = len(days); ext = F.calendar(days); r = US.days(days, M, rep); money = np.random.default_rng(1).normal(0, 1, len(syms)); nn = lambda v: [None if not np.isfinite(x) else float(x) for x in v]
        for j, s in enumerate(syms): doc["sh"][s] = {"m": round(float(money[j]), 3)} | ({"r": r[j]} if j in r else {})
        for p in ("us", "uschart", "lab"): os.makedirs(f"{d}/{p}")
        a = T0 - T; st = {s: {k: nn(M[k][a:, j]) for k in "ohlc"} for j, s in enumerate(syms)}; json.dump(dict(asof=str(days[-1])[:10], scan=[dict(sym=s, name=s, z=0, c=1, dv=10) for s in syms], chart=dict(index={s: j % 3 for j, s in enumerate(syms)})), open(f"{d}/us/latest.json", "w")); json.dump(dict(d=[int(x.strftime("%Y%m%d")) for x in days[a:]], ms=[0] * T), open(f"{d}/uschart/market.json", "w"))
        for c in range(3): json.dump(dict(stocks={s: st[s] for j, s in enumerate(syms) if j % 3 == c}), open(f"{d}/uschart/c{c}.json", "w"))
        json.dump(doc, open(f"{d}/lab/usopt.json", "w")); ev = [T - 1, T - 40, 300]; out = node(d, dict(t=ev, h=HS, x=XS, **{"from": ["2026-12-23", "2026-12-24", "2027-02-10"]}))
        el, med = np.isfinite(M["c"]), np.full_like(M["c"], 1e6)
        for i, t in enumerate(ev):
            O, X, *_ = F.build(days, syms, M, np.array([t + a]), (rep, ext), None, outcomes=False, step_list=(el, med)); X["money"] = np.round(money, 3)[O["si"]]; base = np.where(np.isfinite(X["q63"]), X["q63"], X["q250"]); k = np.isfinite(base); print(f"made-up prices, evening {t} of {T}: {k.sum()} shares"); n = compare({q: v[k] for q, v in X.items()}, [syms[s] for s in O["si"][k]], doc, out["eve"][i], (2e-6, 2e-6, 1e-3, 2e-4, 2e-4)); assert n == len(out["eve"][i]) == k.sum(), (n, len(out["eve"][i]), k.sum())
        # thirty evenings after the list of reports was made: the page must reckon with reports it does not know
        cut = T0 - 1 - 30; doc2 = json.loads(json.dumps(doc)); doc2["asof"] = str(days[cut])[:10]; r2 = US.days(days[:cut + 1], {k: M[k][:cut + 1] for k in M}, {j: k[k <= cut] for j, k in rep.items()}); [doc2["sh"][s].pop("r", None) for s in syms]; [doc2["sh"][syms[j]].update(r=v) for j, v in r2.items()]; json.dump(doc2, open(f"{d}/lab/usopt.json", "w")); out2 = node(d, dict(t=[T - 1], h=HS, x=XS)); known = {j: k[k <= cut] for j, k in rep.items()}
        O, X, *_ = F.build(days, syms, M, np.array([T0 - 1]), (known, ext), None, outcomes=False, step_list=(el, med)); X["money"] = np.round(money, 3)[O["si"]]; O0, X0, *_ = F.build(days, syms, M, np.array([cut]), (known, ext), None, outcomes=False, step_list=(el, med)); kn = {int(s): (float(u), float(q)) for s, u, q in zip(O0["si"], X0["u"], X0["known"])}; k = np.isfinite(np.where(np.isfinite(X["q63"]), X["q63"], X["q250"])); si = O["si"][k]; G = np.array(doc["G"]); g = lambda e: 0. if e < -40 else G[int(min(e, 40)) + 40]; u2 = {}
        for j, ks in known.items(): e1 = int(F.expected(ks, days, ext)[-1]); dd = np.r_[ks, e1]; u2[j] = int(F.expected(dd, days, ext)[-1])
        def stale(G_, h):
            o = []
            for s in si:
                s = int(s); u0, q = kn.get(s, (np.nan, 0.))
                if not q: o.append(0.); continue
                a0 = g(-u0); left = max(1 - a0, .02); first = (g(h + 30 - u0) - g(30 - u0)) / left; came = np.clip((g(30 - u0) - a0) / left, 0, 1); v = u2[s] - cut; c = g(30 - v); o.append(float(np.clip(first + came * np.clip((g(h + 30 - v) - c) / max(1 - c, .02), 0, 1), 0, 1)))
            return np.array(o)
        X = {q: v[k] for q, v in X.items()}; X["known"] = np.array([kn.get(int(s), (0, 0.))[1] for s in si]); print(f"30 evenings after the list of reports was made: {k.sum()} shares"); compare(X, [syms[s] for s in si], doc2, out2["eve"][0], (2e-6, 2e-6, 1e-3, 2e-4, 2e-4), stale)
        D = out["dates"]; good = [x["d"] for x in D[0]][:3] == ["2026-12-31", "2027-01-08", "2027-01-15"] and D[0][0]["h"] == 5 and D[1][0] == dict(d="2027-01-08", h=9, month=False, weeks=2) and [x["d"] for x in D[1] if x["month"]] == ["2027-01-15", "2027-02-19"] and [x["d"] for x in D[2]] == ["2027-02-19", "2027-02-26", "2027-03-05", "2027-03-12", "2027-03-19", "2027-03-25", "2027-04-02", "2027-04-09"]
        global BAD; BAD += not good; print("  " + ("same " if good else "WRONG") + " the dates on which options end", "" if good else json.dumps(D))


def main_store(store):
    dates, cols, M, big, _ = F.tables(); m = json.load(open(store + "/uschart/market.json")); U = json.load(open(store + "/us/latest.json")); doc = json.load(open(store + "/lab/usopt.json")); d = pd.to_datetime([str(x) for x in m["d"]]); have = np.flatnonzero(dates.get_indexer(d) >= 0); assert len(have) > 60, "the research prices hold no evening of the page"; T = int(have[-1]) + 1; end = int(dates.get_indexer([d[T - 1]])[0]); late = len(d) - T; print(f"the research prices end {late} evening(s) before the page's: compared on {str(d[T - 1])[:10]}, the last evening both have") if late else None; page = [r["sym"] for r in U["scan"] if r["sym"] in set(cols)]; js = np.array([list(cols).index(s) for s in page]); g0 = end - 799; s = slice(g0, end + 1); dd = dates[s]; mm = {k: np.asarray(M[k][s])[:, js] for k in M}; rep = F.reports(dd, page, ext=np.r_[F.calendar(dates[:end + 1])[g0:]]); ev = [T - 1, T - 30]; out = node(store, dict(t=ev, h=HS, x=XS)); print("node needed", out["ms"], "ms"); st = {}; [st.update(json.load(open(f))["stocks"]) for f in glob.glob(store + "/uschart/c*.json")]; odd = {}
    for j, y in enumerate(page):                                                                                      # Yahoo corrects a price now and then, or takes off a new dividend: such a share cannot be compared
        a = np.array([[np.nan if v is None else v for v in st[y][k]] for k in "ohlc"], float)[:, :T]; b = np.array([mm[k][-T:, j] for k in "ohlc"], float); w = np.nanmax(np.abs(np.log(a / b)))
        if w > .002 or (np.isfinite(a) != np.isfinite(b)).any(): odd[j] = round(float(w), 3)
    print(f"{len(odd)} of {len(page)} shares left out: their downloaded prices differ between the two sources:", {page[j]: w for j, w in odd.items()})
    for i, t in enumerate(ev):
        O, X, *_ = F.build(dd, page, mm, np.array([799 - (T - 1 - t)]), rep, None, outcomes=False, step_list=(np.isfinite(mm["c"]), np.full(mm["c"].shape, 1e6))); X["money"] = np.array([doc["sh"][page[j]]["m"] for j in O["si"]]); X["price"] = np.log(np.asarray(mm["c"])[799 - (T - 1 - t), O["si"]]); k = np.isfinite(np.where(np.isfinite(X["q63"]), X["q63"], X["q250"])) & ~np.isin(O["si"], list(odd)); print(f"the page's evening {str(d[t])[:10]}: {k.sum()} shares"); compare({q: v[k] for q, v in X.items()}, [page[j] for j in O["si"][k]], doc, out["eve"][i], (.01, .01, .02, .01, .005))


def numbers():
    """what the page says about money must be what the result files of rounds 137 to 143 say, figure by figure"""
    global BAD; [sys.path.insert(0, os.path.join(FABLE, "..", "research", r)) for r in ("r143", "r137")]; import page137, page143; t = open(os.path.join(HERE, "js", "491-usonumbers.js")).read(); m = json.loads(t[t.index("{"):t.rindex("}") + 1])["money"]; w = m.pop("ways", None)
    for a, b, n in ((m, page137.money(), "about sold puts and calls and the result files of round 137"), (w, page143.ways(), "about the nine ways and the result files of rounds 137 to 143")): good = a == json.loads(json.dumps(b)); BAD += not good; print("  " + ("same " if good else "WRONG") + " the figures " + n)


if __name__ == "__main__":
    numbers(); main_store(sys.argv[1]) if len(sys.argv) > 1 else main_madeup(); print("ALL THE SAME" if not BAD else f"{BAD} DIFFER"); sys.exit(BAD > 0)
