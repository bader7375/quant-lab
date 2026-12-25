"""Round 142: the pure volatility trade: cheap straddles against dear ones, no bet on direction. Plan: PREREG.md.
R138_OPEN=1 R131_OPEN=1 python3 pair142.py quotes 2019|open     straddles and wings of every round, three evenings       -> <work>/../r142/str_<set>.pkl
python3 pair142.py look 2019                                    does the machine run? how many are quoted?
python3 pair142.py made                                         made-up market: does a known profit come out again?
R142_OPEN=1 python3 pair142.py exam                             2020-26, once                                            -> exam142.json"""
import os, sys, json, pickle, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../../fable", "../edge26", "../r106", "../r107", "../r108", "../r109", "../r111", "../r131", "../r136", "../r137", "../r138", ".")]
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(os.environ["RE_WORK"].rstrip("/")); OUT = f"{TOP}/r142"; FEE = .0065; WIN = {"2020-26": (2020, 2026), "2023-26": (2023, 2026)}; LAG = 4
KIND = {"30": ("main", "7%", "15%"), "14": ("14 days",), "50": ("50 days",)}; FAR = {"1.5": (1.5, 1., 2.), "1": (1., .5, 1.5), "2": (2., 1.5, 2.5)}


def book(q):
    """symbol -> end date -> (strikes, call bid, call ask, put bid, put ask); nan where one is missing."""
    q = q[(q.ask > 0) & (q.ask >= q.bid)]; c, p = (q[q.put == s].drop_duplicates(["sym", "exp", "k"]).set_index(["sym", "exp", "k"])[["bid", "ask"]] for s in (False, True)); j = c.join(p, how="outer", lsuffix="c", rsuffix="p").sort_index().reset_index(); O = {}
    for (s, e), g in j.groupby(["sym", "exp"], sort=False): O.setdefault(s, {})[e] = tuple(g[x].values.astype(float) for x in ("k", "bidc", "askc", "bidp", "askp"))
    return O


def middle(B, S, most=.025):
    """the straddle nearest the price: strike, bid and ask of call and put. None: nothing fits."""
    k, cb, ca, pb, pa = B; fine = lambda b, a: (b >= .10) & ((a - b) / ((a + b) / 2) <= .30)
    with np.errstate(all="ignore"): g = np.flatnonzero(fine(cb, ca) & fine(pb, pa) & (np.abs(k / S - 1) <= most + 1e-9))
    if not len(g): return None
    i = min(g, key=lambda i: (round(abs(k[i] / S - 1), 6), k[i])); return k[i], cb[i], ca[i], pb[i], pa[i]


def wings(B, S, sw, far):
    """the put and the call `far` swings away: strike, ask and gap of the put, then of the call. None: one is missing."""
    k, cb, ca, pb, pa = B; m, lo, hi = FAR[far]; z = np.log(k / S) / sw; o = []
    for s, a, b in ((-1, pa, pb), (1, ca, cb)):
        g = np.flatnonzero((s * z >= lo - 1e-9) & (s * z <= hi + 1e-9) & (a > 0))
        if not len(g): return None
        i = min(g, key=lambda i: round(abs(s * z[i] - m), 6)); o += [k[i], a[i], a[i] - b[i]]
    return o


def one(a):
    """everything of one round: the evening of choice (0), the next evening with quotes (1) and the one after (2)."""
    import chain137 as Q
    from partb137 import daytime
    (stamp, day, nxt), rows, raw, px, fail = a; ev = [(stamp, day)]; L = []; was = pd.Timestamp(day); miss = dict(rows=len(rows), chosen=0)
    for s, d in nxt[:2]:
        if (pd.Timestamp(d) - was).days > 8: break
        ev.append((s, d)); was = pd.Timestamp(d)
    BK = []
    want = {r["sym"] for r in rows} | {"SPY"}
    for s, d in ev: q = Q.quotes(s); q = q[q.sym.isin(want)]; BK.append((d, book(q), Q.implied(q[q.ask >= q.bid], d) if daytime(s) else None))
    def price(sym, name, e): d, _, im = BK[e]; c = raw.get((d, sym), np.nan); return float(im[sym]) if im is not None and sym in im else float(c)
    for r in rows:
        o = dict(day=day, name=r["name"], sym=r["sym"], kind=r["kind"], exp=r["exp"], sw=r["sw"], rep=r["rep"], busy=r["busy"], T=r["T"])
        for e in range(len(ev)):
            d, bk, im = BK[e]; S = price(r["sym"], r["name"], e); C = raw.get((d, r["sym"]), np.nan); b = bk.get(r["sym"], {})
            if not (np.isfinite(S) and np.isfinite(C)) or (e == 0 and abs(np.log(S / C)) > .15): continue
            x = r["exp"]; o[f"has{e}"] = x in b
            if x not in b:                                                      # the source does not quote this end date that evening: the nearest one, at most 7 days away (as in round 137)
                n = [y for y in b if abs((pd.Timestamp(y) - pd.Timestamp(x)).days) <= 7 and (pd.Timestamp(y) - pd.Timestamp(d)).days >= 5]
                if not n or e == 0: continue
                x = min(n, key=lambda y: (abs((pd.Timestamp(y) - pd.Timestamp(r["exp"])).days), y))
            m = middle(b[x], S)
            if m is None: continue
            P = px[r["name"]]; i = P.index.searchsorted(pd.Timestamp(d), side="right") - 1; T = P.index.searchsorted(pd.Timestamp(x), side="right") - 1
            if pd.Timestamp(x) > P.index[-1]: continue
            p = P.iloc[i:T + 1]; end = 0. if r["name"] in fail and not np.isfinite(p.iloc[-1]) else float(C * p.ffill().iloc[-1] / p.iloc[0]); days = (pd.Timestamp(x) - pd.Timestamp(d)).days; sw = r["sw"] * np.sqrt(days / r["days"])
            o.update({f"S{e}": S, f"k{e}": m[0], f"cb{e}": m[1], f"ca{e}": m[2], f"pb{e}": m[3], f"pa{e}": m[4], f"end{e}": end, f"exp{e}": x, f"days{e}": days, f"sw{e}": sw, f"C{e}": C})
            if e:
                for f in FAR:
                    w = wings(b[x], S, sw, f)
                    if w: o.update({f"w{e}_{f}_{n}": v for n, v in zip(("kp", "ap", "gp", "kc", "ac", "gc"), w)})
        L.append(o)
    for kind, (d0, d1, d2) in {"30": (30, 20, 45), "14": (14, 8, 19), "50": (50, 46, 70)}.items():                  # the fund on the S&P 500 (SPY)
        o = dict(day=day, name="SPY", sym="SPY", kind=kind, busy=0)
        for e in range(len(ev)):
            d, bk, im = BK[e]; S = price("SPY", "SPY", e); C = raw.get((d, "SPY"), np.nan); b = bk.get("SPY", {}); E = [y for y in b if (d1 if e == 0 else d1 - 8) <= (pd.Timestamp(y) - pd.Timestamp(d)).days <= d2] if e == 0 or "exp0" not in o else [y for y in b if abs((pd.Timestamp(y) - pd.Timestamp(o["exp0"])).days) <= 7]
            if not E or not np.isfinite(S): continue
            x = min(E, key=lambda y: (abs((pd.Timestamp(y) - pd.Timestamp(day)).days - d0) if e == 0 or "exp0" not in o else abs((pd.Timestamp(y) - pd.Timestamp(o["exp0"])).days), y)); m = middle(b[x], S); P = px["SPY"]
            if m is None or pd.Timestamp(x) > P.index[-1]: continue
            i = P.index.searchsorted(pd.Timestamp(d), side="right") - 1; T = P.index.searchsorted(pd.Timestamp(x), side="right") - 1; end = float(C * P.iloc[T] / P.iloc[i]); sw = (m[1] + m[2] + m[3] + m[4]) / 2 / S / .8; o.update({f"S{e}": S, f"k{e}": m[0], f"cb{e}": m[1], f"ca{e}": m[2], f"pb{e}": m[3], f"pa{e}": m[4], f"end{e}": end, f"exp{e}": x, f"days{e}": (pd.Timestamp(x) - pd.Timestamp(d)).days, f"sw{e}": sw, f"C{e}": C})
            if e:
                for f in FAR:
                    w = wings(b[x], S, sw, f)
                    if w: o.update({f"w{e}_{f}_{n}": v for n, v in zip(("kp", "ap", "gp", "kc", "ac", "gc"), w)})
        L.append(o)
    return L


def quotes(part):
    from concurrent.futures import ProcessPoolExecutor
    import chain137 as Q, world137 as W, partb137 as PB
    from fear138 import rd
    if part != "2019" and os.environ.get("R142_OPEN") != "1": raise SystemExit("closed: R142_OPEN is not set")
    t0 = time.time(); os.makedirs(OUT, exist_ok=True); d = pickle.load(open(f"{TOP}/r137/cases.pkl", "rb"))["d"]; d = d[d.day.str[:4].eq("2019") == (part == "2019")]; z = pickle.load(open(f"{TOP}/r137/facts.pkl", "rb")); pos = {str(x)[:10]: i for i, x in enumerate(z["dates"])}; rank = {(int(t), z["names"][j]): int(b) for t, j, b in zip(z["ti"], z["si"], z["busy"]) if b <= 200}; px = pickle.load(open(f"{TOP}/r137/px.pkl", "rb"))["px"]; C = Q.raw()["close"]; sp = C["SPY"].dropna() if "SPY" in C else rd("SPY").c; J = []; kinds = {s: k for k, v in KIND.items() for s in v}; order = {s: i for i, s in enumerate(("main", "7%", "15%", "14 days", "50 days"))}
    d = d.assign(kind=d.set.map(kinds), o=d.set.map(order)).sort_values(["day", "name", "kind", "o", "put"], ascending=[True, True, True, True, False]).drop_duplicates(["day", "name", "kind"]); print(len(d), "shares x rounds x times;", "SPY from the source's table" if "SPY" in C else "SPY from my own table", flush=True)
    for r in W.rounds():
        g = d[d.day == r[1]]
        if not len(g): continue
        rows = [dict(name=a.name_, sym=a.sym, kind=a.kind, exp=a.exp, T=a.T, sw=a.sw, rep=a.rep, days=a.days, busy=rank.get((pos[r[1]], a.name_), 999)) for a in g.rename(columns={"name": "name_"}).itertuples()]; days = [r[1]] + [x[1] for x in r[2][:2]]; sy = {a["sym"] for a in rows} | {"SPY"}; raw = {}
        for x in days:
            if pd.Timestamp(x) in C.index: c = C.loc[x]; raw.update({(x, s): float(c[s]) for s in sy if s in c and np.isfinite(c[s])})
            if (x, "SPY") not in raw and pd.Timestamp(x) in sp.index: raw[x, "SPY"] = float(sp[x])
        a = pd.Timestamp(r[1]); P = px.loc[a:a + pd.Timedelta(days=95), sorted({q["name"] for q in rows})].copy(); P["SPY"] = sp.reindex(P.index).ffill(); J.append((r, rows, raw, P, PB.FAILED))
    with ProcessPoolExecutor(4) as ex: R = [x for l in ex.map(one, J, chunksize=2) for x in l]
    D = pd.DataFrame(R); D["yr"] = D.day.str[:4].astype(int); D.to_pickle(f"{OUT}/str_{part}.pkl"); print(len(J), "rounds,", len(D), "rows", f"| {time.time()-t0:.0f} s")


def look(part):
    D = pd.read_pickle(f"{OUT}/str_{part}.pkl"); g = D[D.name != "SPY"]; s = D[D.name == "SPY"]
    for k, q in g.groupby("kind"): print(k, "days:", len(q), "rows;", "straddle on the evening of choice", int(q.k0.notna().sum()), "| the next evening", int(q.k1.notna().sum()), "(same end date quoted", int(q.has1.eq(True).sum()), ") | one later", int(q.k2.notna().sum()), "| wings 1.5 / 1 / 2:", *(int(q[f"w1_{f}_kp"].notna().sum()) if f"w1_{f}_kp" in q else 0 for f in FAR), "| shares a round", round(q[q.k0.notna()].groupby("day").size().mean()), "| SPY", int(s[s.kind == k].k1.notna().sum()), "of", int((s.kind == k).sum()), "wings", int(s[s.kind == k].get("w1_1.5_kp", pd.Series(dtype=float)).notna().sum()))
    q = g[(g.kind == "30") & g.k0.notna()]; r = (q.cb0 + q.ca0 + q.pb0 + q.pa0) / 2 / q.S0 / q.sw0; gap = (q.ca0 - q.cb0 + q.pa0 - q.pb0) / (q.cb0 + q.ca0 + q.pb0 + q.pa0) * 2; print("price / (share price x forecast swing): 10th, middle, 90th", np.nanpercentile(r, [10, 50, 90]).round(2), "| gap between bid and ask, % of the middle price: 10th, middle, 90th", (100 * np.nanpercentile(gap, [10, 50, 90])).round(1), "| days", q.days0.median(), "| swing", round(100 * q.sw0.median(), 1))


# ---- the trades ----
def results(D, e=1, far="1.5", worse=0.):
    """for each row: what buying and what selling (with and without wings) brought, for each 100 of forecast swing; cost and price of the straddle in the same unit."""
    U = D[f"S{e}"] * D[f"sw{e}"] / 100; k, end = D[f"k{e}"], D[f"end{e}"]; pay = (end - k).abs(); gap = D[f"ca{e}"] - D[f"cb{e}"] + D[f"pa{e}"] - D[f"pb{e}"]; ask, bid = D[f"ca{e}"] + D[f"pa{e}"] + worse * gap, D[f"cb{e}"] + D[f"pb{e}"] - worse * gap; mid = (ask + bid) / 2; o = pd.DataFrame(index=D.index); o["cost"], o["credit"], o["mid"], o["gap"] = ask / U, bid / U, mid / U, gap / U
    o["buy"] = (pay - ask - FEE * (2 + (pay > 0))) / U; o["buymid"] = (pay - mid) / U; o["bare"] = (bid - pay - FEE * (2 + (pay > 0))) / U; W = {n: D[f"w{e}_{far}_{n}"] for n in ("kp", "ap", "gp", "kc", "ac", "gc")}; back = (W["kp"] - end).clip(lower=0) + (end - W["kc"]).clip(lower=0); o["wing"] = (W["ap"] + W["ac"] + worse * (W["gp"] + W["gc"]) + FEE * (2 + (back > 0)) - back) / U; o["sell"] = o.bare - o.wing.where(W["kp"].notna()); o["most"] = (np.maximum(k - W["kp"], W["kc"] - k) - bid + W["ap"] + W["ac"]) / U; return o


def ranked(D, kind="30"):
    g = D[(D.kind == kind) & (D.name != "SPY") & D.k0.notna()].copy(); g["R"] = (g.cb0 + g.ca0 + g.pb0 + g.pa0) / 2 / g.S0 / g.sw0; g = g.sort_values(["day", "R", "name"]); n = g.groupby("day").R.transform("size"); g["pos"] = (g.groupby("day").cumcount() + .5) / n; return g


def arms(D, e=1, kind="30", far="1.5", part=.2, top=30, worse=0., bare=False):
    """one line for each round: both sides and the sum of the three arms."""
    g = ranked(D, kind); r = results(g, e, far, worse); g = pd.concat([g, r], axis=1); s = D[(D.name == "SPY") & (D.kind == kind)].set_index("day"); q = results(s, e, far, worse); sell = "bare" if bare else "sell"; f = lambda x, c: x[x[c].notna()].groupby("day")[c]
    low, high, big = g[g.pos < part], g[g.pos > 1 - part], g[g.busy <= top]; O = pd.DataFrame(index=sorted(D.day.unique())); O["low"], O["high"], O["big"] = f(low, "buy").mean(), f(high, sell).mean(), f(big, "buy").mean(); O["clow"], O["cbig"] = f(low, "cost").mean(), f(big, "cost").mean(); O["spy"] = q[sell] / q.credit; O["A"] = O.low + O.high; O["B"] = O.big + O.cbig * O.spy; O["C"] = O.low + O.clow * O.spy
    O["n_low"], O["n_high"], O["n_big"] = f(low, "buy").size(), f(high, sell).size(), f(big, "buy").size(); O["spymid"] = q.buymid; O["move"] = 100 * (s[f"end{e}"] / s[f"C{e}"] - 1) if e else np.nan; O["d1"] = pd.to_datetime(O.index); O["end"] = g.groupby("day")[f"exp{e}"].agg(lambda x: x.mode().iloc[0] if x.notna().any() else np.nan); O["yr"] = O.d1.dt.year; return O


def tv(x):
    from judge136 import nw
    x = np.asarray(x, float); x = x[np.isfinite(x)]; return round(float(nw(x, LAG)), 1) if len(x) > 8 else np.nan


def line(x, yr): return {w: [round(float(np.nanmean(x[(yr >= a) & (yr <= b)])), 2), tv(x[(yr >= a) & (yr <= b)])] for w, (a, b) in WIN.items()}


def groups(D, kind="30", n=5):
    g = ranked(D, kind); g = pd.concat([g, results(g)], axis=1); g = g[g.buymid.notna()]; g["g"] = np.minimum((g.pos * n).astype(int), n - 1); return g


def made(seed=1, reps=60):
    """2019's own shares, strikes and wings; ends drawn from the forecast, prices = right price x a known error. Comes the known profit out again?"""
    from scipy.special import ndtr
    D = pd.read_pickle(f"{OUT}/str_2019.pkl"); D = D[(D.kind == "30") & D.k1.notna() & D["w1_1.5_kp"].notna() & (D.k0.notna())].reset_index(drop=True); rng = np.random.default_rng(seed); S, k, v = D.S1.values, D.k1.values, D.sw1.values
    def call(S, k, v): d = np.log(S / k) / v + v / 2; return S * ndtr(d) - k * ndtr(d - v)
    put = lambda S, k, v: call(S, k, v) - S + k; A, E = [], []
    for _ in range(reps):
        u = np.exp(rng.normal(0, .15, len(D))); u = np.where(D.name.eq("SPY"), 1.1, u); X = D.copy(); c, p = call(S, k, v * u), put(S, k, v * u); X["cb1"], X["ca1"], X["pb1"], X["pa1"] = .97 * c, 1.03 * c, .97 * p, 1.03 * p; X["cb0"], X["ca0"], X["pb0"], X["pa0"] = (y * X.S0 / S for y in (c, c, p, p)); X["sw0"] = X.sw1
        for n, f in (("p", put), ("c", call)): w = f(S, D[f"w1_1.5_k{n}"].values, v * u); X[f"w1_1.5_a{n}"], X[f"w1_1.5_g{n}"] = w * 1.1, w * .2
        z = rng.normal(size=len(D)); X["end1"] = S * np.exp(v * z - v * v / 2); O = arms(X); A.append(O[["A", "B", "C"]].mean().values)
        # the known answer: right price in place of the draw
        U = S * v / 100; right = (call(S, k, v) + put(S, k, v)) / U; back = (put(S, D["w1_1.5_kp"].values, v) + call(S, D["w1_1.5_kc"].values, v)) / U; g = ranked(X); r = results(g); i = g.index; buy = pd.Series(right[i], i) - r.cost - 3 * FEE / U[i]; sell = r.credit - right[i] - 3 * FEE / U[i] - (X.loc[i, "w1_1.5_ap"] + X.loc[i, "w1_1.5_ac"]) / U[i] - 2 * FEE / U[i] + back[i]; s = X[X.name == "SPY"]; j = s.index; q = results(s); ss = ((q.credit - right[j] - 3 * FEE / U[j] - (s["w1_1.5_ap"] + s["w1_1.5_ac"]) / U[j] - 2 * FEE / U[j] + back[j]) / q.credit); ss.index = s.day; lo, hi, bg = g.pos < .2, g.pos > .8, g.busy <= 30; m = lambda x, c: x[c].groupby(g.day[c]).mean(); E.append([(m(buy, lo) + m(sell, hi)).mean(), (m(buy, bg) + m(r.cost, bg) * ss).mean(), (m(buy, lo) + m(r.cost, lo) * ss).mean()])
    A, E = np.array(A), np.array(E); print("made-up market, 24 rounds x", reps, "| put in  A, B, C:", E.mean(0).round(2), "| came out:", A.mean(0).round(2), "| chance error", (A.std(0) / np.sqrt(reps)).round(2))


# ---- the exam ----
def left(y, X, yr, a=2020, b=2026):
    """what stays of y after the columns of X are taken out: average left, t (overlap allowed for), loads."""
    g = np.isfinite(y) & np.isfinite(X).all(1) & (yr >= a) & (yr <= b); y, Z = y[g], np.column_stack([np.ones(g.sum()), X[g]]); c = np.linalg.lstsq(Z, y, rcond=None)[0]; e = y - Z @ c; I = np.linalg.inv(Z.T @ Z); u = Z * e[:, None]; S = u.T @ u
    for l in range(1, LAG + 1): w = 1 - l / (LAG + 1); q = u[l:].T @ u[:-l]; S += w * (q + q.T)
    V = I @ S @ I; return [round(float(c[0]), 2), round(float(c[0] / np.sqrt(V[0, 0])), 1), [round(float(x), 2) for x in c[1:]]]


def account(O, arm, cost, idx, cash):
    """2% of the money into the bought side each round, the sold side as large as the arm says; booked when the round ends."""
    x = O[[arm, cost, "in", "end"]].dropna(); inn, out = {}, {}
    for d, r in x.iterrows(): inn.setdefault(int(idx.searchsorted(r["in"])), []).append(d); out.setdefault(min(int(idx.searchsorted(pd.Timestamp(r["end"]), side="right")) - 1, len(idx) - 1), []).append(d)
    E, V, st = 1., np.ones(len(idx)), {}
    for t in range(len(idx)):
        E *= 1 + cash.values[t]
        for d in out.get(t, ()): E += st.pop(d, 0.) * x.at[d, arm] / x.at[d, cost]
        for d in inn.get(t, ()): st[d] = .02 * E
        V[t] = E
    return pd.Series(V, idx)


def exam():
    if os.environ.get("R142_OPEN") != "1": raise SystemExit("closed: R142_OPEN is not set")
    from fear138 import rd, bills, judge
    from steer138 import market
    D = pd.read_pickle(f"{OUT}/str_open.pkl"); J = {}; YR = {"2020-26": ("2020-01-01", "2026-12-24"), "2023-26": ("2023-01-01", "2026-12-24")}
    idx = rd("_GSPC").c[:"2026-12-24"].index; idx = idx[idx >= "2019-12-31"]; cash = bills(idx); sp = market(rd("_GSPC").c.reindex(idx).ffill(), rd("_SP500TR").c); S = {w: judge(sp, cash, *q) for w, q in YR.items()}; print("S&P 500:", {w: (q["growth"], q["fall"], q["above"], q["ratio"]) for w, q in S.items()})
    g = groups(D); T = g.groupby(["day", "g"]).buymid.mean().unstack(); yr = pd.to_datetime(T.index).year.values; J["groups"] = [dict(group=int(k) + 1, n=int((g.g == k).sum()), R=round(float(g.R[g.g == k].median()), 2), mid=round(float(g.mid[g.g == k].mean()), 1), buyer=line(T[k].values, yr), gap=round(float(g.gap[g.g == k].mean()), 1), came=round(float((g.buymid + g.mid)[g.g == k].mean()), 1)) for k in range(5)]; J["cheapest less dearest"] = line((T[0] - T[4]).values, yr)
    print("does the forecast find cheap and dear ones? (for each 100 of forecast swing, middle prices)"); [print("  group", q["group"], "price", q["mid"], "| came back", q["came"], "| buyer's result", q["buyer"], "| gap between bid and ask", q["gap"], "|", q["n"], "straddles") for q in J["groups"]]; print("  cheapest less dearest", J["cheapest less dearest"], flush=True)
    def full(nm, **kw):
        O = arms(D, **kw); e = kw.get("e", 1); s = D[(D.name == "SPY") & (D.kind == kw.get("kind", "30"))].set_index("day"); a = D[(D.kind == kw.get("kind", "30")) & D[f"exp{e}"].notna()]; O["in"] = (pd.to_datetime(a[f"exp{e}"]) - pd.to_timedelta(a[f"days{e}"], unit="D")).groupby(a.day).first(); J[nm] = {k: line(O[k].values, O.yr.values) for k in "ABC"}; print(f"{nm:28s}", {k: J[nm][k] for k in "ABC"}, flush=True); return O
    M = full("main"); full("one more evening late", e=2); full("worse by a quarter of the gap", worse=.25); full("late and worse", e=2, worse=.25); N = [full(n, **k).pipe(lambda _: n) for n, k in {"a tenth / 20 shares": dict(part=.1, top=20), "a third / 50 shares": dict(part=1 / 3, top=50), "14 days": dict(kind="14"), "50 days": dict(kind="50"), "wings at 1": dict(far="1"), "wings at 2": dict(far="2")}.items()]; full("without wings", bare=True)
    y = M.yr.values; J["sides"] = {k: line(M[k].values, y) for k in ("low", "high", "big", "spy", "spymid")}; print("sides alone (spy: of its price)", J["sides"]); J["years"] = {int(q): [round(float(M.loc[y == q, k].mean()), 1) for k in "ABC"] for q in range(2020, 2027)}; print("by year", J["years"]); J["worst"] = {k: [[d, round(float(v), 1)] for d, v in M[k].nsmallest(5).items()] for k in "ABC"}; print("worst rounds", J["worst"]); J["n"] = {k: round(float(M[k].mean()), 1) for k in ("n_low", "n_high", "n_big", "clow", "cbig")}; print("shares a round and cost", J["n"], "| rounds", int(M.A.notna().sum()), int(M.B.notna().sum()), int(M.C.notna().sum()))
    mv = M.move.values; J["left"] = dict(A=left(M.A.values, np.column_stack([mv, M.spymid.values]), y), B=left(M.B.values, np.column_stack([mv, np.abs(mv) - np.nanmean(np.abs(mv))]), y), C=left(M.C.values, np.column_stack([mv, np.abs(mv) - np.nanmean(np.abs(mv))]), y)); print("left after the market", J["left"]); J["account"] = {}
    for k, c in (("A", "clow"), ("B", "cbig"), ("C", "clow")): R = account(M, k, c, idx, cash).pct_change().fillna(0); J["account"][k] = {w: judge(R, cash, *q) for w, q in YR.items()}; print("account", k, {w: (q["growth"], q["fall"], q["above"], q["ratio"]) for w, q in J["account"][k].items()})
    g["rp"] = g.rep > .5; J["report inside"] = {str(b): [len(q), round(float(q.buymid.mean()), 2), round(float(q[q.g == 0].buymid.mean()), 2), round(float(q[q.g == 4].buymid.mean()), 2)] for b, q in g.groupby("rp")}; print("a report of results inside the time (n, all, cheapest, dearest: buyer's result at middle prices)", J["report inside"])
    w0, w1 = WIN; L = {}
    for k in "ABC": q = J["main"][k]; above = lambda n: all(J[n][k][w][0] > 0 for w in WIN); L[k] = {"1 it earns": q[w0][0] > 0 and q[w0][1] >= 2.5 and q[w1][0] > 0 and q[w1][1] >= 1, "2 late": above("one more evening late"), "3 worse prices": above("worse by a quarter of the gap"), "4 the risk": J["account"][k][w0]["ratio"] >= S[w0]["ratio"] and J["account"][k][w1]["above"] > 0, "5 no hidden bet": J["left"][k][0] > 0 and J["left"][k][1] >= 2, "6 neighbours": sum(above(n) for n in N) >= 4}; print(k, L[k])
    J["lines"] = L; J["S&P 500"] = S; M.drop(columns=["d1"]).to_pickle(f"{OUT}/rounds.pkl"); json.dump(J, open(f"{HERE}/exam142.json", "w"), indent=0, default=lambda x: bool(x) if isinstance(x, np.bool_) else float(x))


if __name__ == "__main__": t0 = time.time(); globals()[sys.argv[1]](*sys.argv[2:]); print(f"{time.time()-t0:.0f} s")
