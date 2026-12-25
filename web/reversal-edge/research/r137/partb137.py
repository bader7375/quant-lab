"""Round 137, part B: puts and calls of single US shares sold at real bids, chosen with the frozen forecast of round 136. Plan: PREREG.md (one version, no choice on the results).
R131_OPEN=1 python3 partb137.py prices     closes in today's shares, without dividends, of every share that was on a list      -> px.pkl
R131_OPEN=1 python3 partb137.py cases      every contract the plan can look at, with quotes, forecast and what came of it      -> cases.pkl
R131_OPEN=1 python3 partb137.py test       2019 only: does the machine work?
R131_OPEN=1 python3 partb137.py exam       2020-26, once     -> partb137.json"""
import os, sys, json, pickle, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../../fable", "../edge26", "../r106", "../r107", "../r108", "../r109", "../r111", "../r131", "../r136", ".")]
import chain137 as Q, world137 as W
OUT = Q.OUT; FEE = .65 / 100; NEAR = {"main": (.10, .08, .12, 30, 20, 45), "7%": (.07, .05, .09, 30, 20, 45), "15%": (.15, .13, .17, 30, 20, 45), "14 days": (.10, .08, .12, 14, 8, 19), "50 days": (.10, .08, .12, 50, 46, 70)}; N20 = 20; LAG = 4; TOL, OFF = .03, 7; FAILED = {"+SIVB", "+SBNY", "+FRC"}      # banks closed by the regulator while quoted: worth nothing at the end. Every other share that stopped trading was bought: its last price counts


def nearest(z, s, put, k, end, fac):
    """the contract of this share that a person would sell on a later evening: the chosen one, or, when the source does not quote it that evening, the nearest one it does quote: end date at most 7 days away (the same one first), then the nearest strike, at most 3% away. Prices in shares of the evening of choice."""
    a = z.get((s, put))
    if a is None: return None
    e, K, b, q, x = a; K = K * fac; g = np.flatnonzero((np.abs(e - end) <= OFF) & (np.abs(K / k - 1) <= TOL + 1e-9))
    if not len(g): return None
    i = min(g, key=lambda j: (abs(e[j] - end), -e[j], round(abs(K[j] / k - 1), 6), K[j] if put else -K[j])); return float(b[i] * fac), float(q[i] * fac), float(K[i]), x[i], bool(e[i] == end and abs(K[i] / k - 1) < 1e-4)


def daytime(stamp, J={}):
    """were the quotes of this stamp taken during the day? They then lie between two closes and fit neither (found on 85 evenings, nearly all of February to October 2026). On such an evening the share price is taken from the quotes themselves."""
    if not J: J.update(json.load(open(f"{OUT}/days.json")))
    v = J[stamp]; return v["err"] > .0065 and min(x[1] for x in v["others"]) < 2 * v["err"]


def prices():
    """closes in today's shares, dividends not put back: for the shares of my list from their own files, for the others from the source's table; and the same with dividends (for owning the shares)."""
    import world111 as W1; t0 = time.time(); z = pickle.load(open(f"{OUT}/facts.pkl", "rb")); L = sorted({z["names"][j] for j in z["si"][z["busy"] <= 200]}); a, b = W1.files(); FL = {**a, **b}; idx = z["dates"]; R = Q.raw(); S = W.splits(); P, T = {}, {}; new = [s[1:] for s in L if s[0] == "+"]; Fs, K = W.adjusted(R, new, S)
    for s in L:
        if s[0] == "+": P[s] = (R["close"][s[1:]] * Fs[s[1:]]).where(R["close"].index <= W.first_life(R["close"][s[1:]])[0]).reindex(idx); T[s] = P[s] * K[s[1:]].reindex(idx); continue
        d = W1.read((s, FL[s]))[1]; k, _ = W1.CL.fix(d); P[s] = d.close.reindex(idx); T[s] = (d.close * k).reindex(idx)
    P, T = pd.DataFrame(P).where(lambda x: x > 0), pd.DataFrame(T).where(lambda x: x > 0); pickle.dump(dict(px=P, tr=T), open(f"{OUT}/px.pkl", "wb")); C = R["close"].reindex(idx); O = json.load(open(f"{OUT}/match.json")); bad = {}
    for s in L:                                             # two sources for the same closes: do the day-to-day moves agree?
        if s[0] == "+" or s not in C or set((O.get(s) or {"": None}).values()) != {s}: continue
        F = pd.Series(1., idx)
        for d, f in S.get(s, []): F[F.index < d] /= f
        x = np.log(C[s] * F).diff(); y = np.log(P[s]).diff(); g = (x - y).abs() > .02; n = int(g.sum())
        if n > 3: bad[s] = [n, [str(q)[:10] for q in g.index[g][:3]]]
    print(len(L), "shares were on a list;", len(new), "of them not in my list today; days on which the two sources differ by more than 2 points, more than three times:", dict(list(bad.items())[:40]), f"| {time.time()-t0:.0f} s")


def one_round(a):
    """all contracts of one evening that the plan can look at."""
    r, names, px, O, ends = a; (stamp, day, nxt) = r; q = Q.quotes(stamp); q = q[(q.ask > 0) & (q.ask >= q.bid)]; have = set(q.sym.unique()); own = {}
    for n in names:
        s = n.lstrip("+")
        if n[0] == "+": own[n] = s if s in have else None
        else: own[n] = s if s in have and O.get(s, {}).get(day[:4]) == n else next((k for k in ends["rev"].get(n, []) if k in have and k != n and O[k].get(day[:4]) == n), None)
    q = q[q.sym.isin({v for v in own.values() if v})]; imp = Q.implied(q, day); q["days"] = (pd.to_datetime(q.exp) - pd.Timestamp(day)).dt.days; by = {k: g for k, g in q.groupby("sym")}; L = []; why = dict(quoted=sum(v is not None for v in own.values()), noprice=0, unfit=0); raw = ends["raw"]; idx = ends["idx"]; t = ends["pos"][day]
    noon = daytime(stamp); late = []; was = pd.Timestamp(day); od = lambda v: pd.to_datetime(v).values.astype("datetime64[D]").astype(int)
    for s, d in nxt[:2]:
        if (pd.Timestamp(d) - was).days > 8: break                                                                                                        # more than eight days without quotes: nothing is sold
        x = Q.quotes(s); x = x[x.sym.isin(by) & (x.bid > 0) & (x.ask >= x.bid)]; late.append((d, Q.implied(x, d) if daytime(s) else {}, {k: (od(g.exp), g.k.values, g.bid.values, g.ask.values, g.exp.values) for k, g in x.groupby(["sym", "put"])})); was = pd.Timestamp(d)
    for n in names:
        s = own[n]
        if s is None: continue
        c0 = raw.get((day, s)); p0 = px[n].iloc[t] if n in px else np.nan
        if c0 is None or not np.isfinite(c0) or not np.isfinite(p0): why["noprice"] += 1; continue
        if s not in imp.index or abs(np.log(imp[s] / c0)) > (.15 if noon else .03): why["unfit"] += 1; continue
        S0 = float(imp[s]) if noon else float(c0)
        for nm, (x0, x1, x2, d0, d1, d2) in NEAR.items():
            g = by[s]; g = g[(g.days >= d1) & (g.days <= d2)]
            if not len(g): continue
            for put in (True, False):
                f = g[g.put == put]
                if not len(f): continue
                e = f.days.unique(); e = min(e, key=lambda v: (abs(v - d0), v)); f = f[f.days == e]; x = (1 - f.k / S0) if put else (f.k / S0 - 1); f, x = f[(x >= x1 - 1e-9) & (x <= x2 + 1e-9)], x[(x >= x1 - 1e-9) & (x <= x2 + 1e-9)]
                if not len(f): continue
                i = min(range(len(f)), key=lambda v: (round(abs(x.iloc[v] - x0), 6), -x.iloc[v])); c = f.iloc[i]; T = int(idx.searchsorted(pd.Timestamp(c.exp), side="right")) - 1
                if pd.Timestamp(c.exp) > idx[-1]: continue
                P_ = px[n]; close = lambda u: 0. if n in ends["failed"] and P_.iloc[t:u + 1].isna().iloc[-1] else float(c0 * P_.iloc[t:u + 1].ffill().iloc[-1] / p0); o = dict(day=day, t=t, name=n, sym=s, set=nm, put=put, S=S0, C0=float(c0), noon=noon, k=float(c.k), exp=c.exp, T=T, h=T - t, days=int(e), x=float(x.iloc[i]), bid=float(c.bid), ask=float(c.ask), ivs=float(c.vol), end=close(T), last=int(np.flatnonzero(P_.iloc[t:T + 1].notna().values)[-1]) + t)
                for u, (d, im, z) in enumerate(late, 1):
                    fac = 1.
                    for dd, ff in ends["splits"].get(s, []):
                        if pd.Timestamp(day) < dd <= pd.Timestamp(d): fac *= ff
                    v = nearest(z, s, put, float(c.k), int(np.datetime64(c.exp).astype("datetime64[D]").astype(int)), fac)
                    if v is None or pd.Timestamp(v[3]) > idx[-1]: continue
                    T1 = int(idx.searchsorted(pd.Timestamp(v[3]), side="right")) - 1; e1 = close(T1); o.update({f"d{u}": d, f"b{u}": v[0], f"a{u}": v[1], f"k{u}": v[2], f"exp{u}": v[3], f"T{u}": T1, f"same{u}": v[4], f"pay{u}": max(v[2] - e1, 0.) if put else max(e1 - v[2], 0.), f"S{u}": float(im[s] * fac) if s in im else close(ends["pos"][d])})
                L.append(o)
    return L, why


def cases(first="2019-01-01", last="2026-12-31"):
    from concurrent.futures import ProcessPoolExecutor
    import second136 as S2, learn136 as N, record136 as R6
    t0 = time.time(); z = pickle.load(open(f"{OUT}/facts.pkl", "rb")); px = pickle.load(open(f"{OUT}/px.pkl", "rb"))["px"]; O = json.load(open(f"{OUT}/match.json")); idx = z["dates"]; pos = {str(d)[:10]: i for i, d in enumerate(idx)}; C = Q.raw()["close"]; RD = [r for r in W.rounds() if first <= r[1] <= last and r[1] in pos]; J = []; rev = {}
    for k, o in O.items():
        for v in {x for x in o.values() if x}: rev.setdefault(v, []).append(k)
    for r in RD: t = pos[r[1]]; g = np.flatnonzero((z["ti"] == t) & (z["busy"] <= 200)); nm = [z["names"][j] for j in z["si"][g]]; c = C.loc[r[1]].dropna() if r[1] in C.index else pd.Series(dtype=float); J.append((r, nm, px[[n for n in nm if n in px]], O, dict(raw={(r[1], s): float(v) for s, v in c.items()}, idx=idx, pos=pos, splits=SPL, rev=rev, failed=FAILED)))
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(one_round, J, chunksize=4))
    d = pd.DataFrame([x for l, _ in R for x in l]); why = pd.DataFrame([w for _, w in R]).assign(day=[r[1] for r in RD]); print(len(RD), "evenings,", len(d), "contracts looked at;", why[["quoted", "noprice", "unfit"]].sum().to_dict(), f"| {time.time()-t0:.0f} s", flush=True)
    B = R6.restored("new"); D2 = type("D2", (), {})(); D2.names = z["cols"]; row = {(int(a), z["names"][b]): i for i, (a, b) in enumerate(zip(z["ti"], z["si"]))}; big = {str(x)[:10]: i for i, x in enumerate(B.D.dates)}; per = B.D.dates.to_period("Q"); firstq = {q: int(np.argmax(per == q)) for q in per.unique()}; tabs = {}; d["q"] = d["fair"] = d["rep"] = d["sw"] = np.nan
    for (t, h), g in d.groupby(["t", "h"]):
        day = g.day.iloc[0]; y = int(day[:4]); D2.X = z["X"][[row[t, n] for n in g.name]]; D2.col = lambda k: D2.X[:, D2.names.index(k)]; G, m = B.cal[y]; RL, p = N.load_of(D2, G, m, h); A = N.matrix(D2, "A", RL); a, b, w = S2.near(h); s = A @ B.b[y, a] if not w else (1 - w) * (A @ B.b[y, a]) + w * (A @ B.b[y, b]); f0 = firstq[pd.Period(day, "Q")]
        for u in {a, b}:
            if (u, f0) not in tabs: tabs[u, f0] = B.table(u, f0, R6.K, R6.LST)
        Ta, Tb = tabs[a, f0], tabs[b, f0]; vol = np.exp(s) * np.sqrt(h); put = g.put.values; lk = np.log(g.k.values / g.S.values); F = lambda zz: S2.below(Ta, zz, p, s) * (1 - w) + (w * S2.below(Tb, zz, p, s) if w else 0.); br = F(lk / vol); br = np.clip(np.where(put, br, 1 - br), N.LOW, 1 - N.LOW); z0 = lk / vol; E = np.where(put, -15., 15.); o = np.zeros(len(g)); pv = zp = None
        for k in range(241): zz = z0 + (E - z0) * (k / 240) ** 2; v = F(zz); v = np.where(put, v, 1 - v) * np.exp(zz * vol); o += 0 if pv is None else np.abs(zz - zp) * vol * (v + pv) / 2; pv, zp = v, zz
        d.loc[g.index, "q"], d.loc[g.index, "fair"], d.loc[g.index, "rep"], d.loc[g.index, "sw"] = br, o, p, vol
    d["pay"] = np.where(d.put, np.maximum(d.k - d.end, 0), np.maximum(d.end - d.k, 0)); mid = (d.bid + d.ask) / 2; d["quote"] = (d.bid >= .10) & ((d.ask - d.bid) / mid <= .30); d["ok"] = d.quote & (d.rep <= .5) & (1 - d.q >= .85); d["ratio"] = d.bid / (d.fair * d.S); d["iv"] = swing_charged(mid.values, d.S.values, d.k.values, d.days.values, d.put.values); g = d.d1.notna().values; e = d[g]; d["iv1"] = np.nan; d.loc[g, "iv1"] = swing_charged(((e.b1 + e.a1) / 2).values, e.S1.values, e.k1.values, (pd.to_datetime(e.exp1) - pd.to_datetime(e.d1)).dt.days.values, e.put.values)
    d["yr"] = d.day.str[:4].astype(int); pickle.dump(dict(d=d, why=why, rounds=RD), open(f"{OUT}/cases.pkl", "wb")); print("done", f"{time.time()-t0:.0f} s")


def res(d, i=1, fee=FEE, cut=0., same=False):
    """result of one sold contract on the money set aside (the floor price; for a call: the share's price). nan: nothing near enough was quoted that evening, so nothing was sold. same: only the very contract that was chosen."""
    b, a = d[f"b{i}"].values, d[f"a{i}"].values; r = pd.Series((b - cut * (a - b) - fee - d[f"pay{i}"].values) / np.where(d.put, d[f"k{i}"], d.S), d.index); return r.where(d[f"same{i}"].eq(True)) if same else r


def pick(d, how="ratio", least=1., n=N20):
    """the list of every round. how: ratio (the plan), iv (dearest in swings), safe (lowest chance to break)."""
    e = d[d.ok & (d.ratio >= least)] if how == "ratio" else d[d.ok]; e = e.assign(_s=-e.ratio if how == "ratio" else -e.iv if how == "iv" else e.q).sort_values(["day", "_s", "name"]); return e[e.groupby("day").cumcount() < n].drop(columns="_s")


def rounds_of(c, days, r):
    """a round = the sum of its results / 20: money that waits earns nothing."""
    return (r.fillna(0.).groupby(c.day).sum() / N20).reindex(days).fillna(0.)


def tval(x, lag=LAG):
    from judge136 import nw
    return round(nw(np.asarray(x, "float64"), lag), 1)


def stats(x, yr, win): return {w: [round(100 * float(x[(yr >= a) & (yr <= b)].mean()), 3), tval(x[(yr >= a) & (yr <= b)])] for w, (a, b) in win.items()}


def bs_put(S, K, v, t):
    from scipy.special import ndtr
    v = np.maximum(v * np.sqrt(np.maximum(t, 0) / 365), 1e-6); d1 = np.log(S / K) / v + v / 2; return K * ndtr(-(d1 - v)) - S * ndtr(-d1)


def swing_charged(m, S, k, days, put):
    """the yearly swing that a price m stands for (option formula, no interest), found by halving."""
    m = np.where(put, m, m - S + k); a, b = np.full(len(m), .01), np.full(len(m), 8.)
    for _ in range(50): c = (a + b) / 2; g = bs_put(S, k, c, days) > m; b = np.where(g, c, b); a = np.where(g, a, c)
    return (a + b) / 2


def account(c, first, last, px, tr, vix, half=.5):
    """an account of 1.0: every round sets aside half of what it is worth (or what is free), a twentieth for each put on the list. Open puts are marked every day with the option formula at the swing charged on the evening of choice, raised with the fear index when that rises.
    Beside it the same money in the same shares over the same days."""
    idx = px.index; pos = {str(d)[:10]: i for i, d in enumerate(idx)}; c = c[c.d1.notna()].copy(); c["s"] = [pos[x] for x in c.d1]; a, b = pos.get(first, idx.searchsorted(pd.Timestamp(first))), idx.searchsorted(pd.Timestamp(last), side="right") - 1; G = {s: g for s, g in c.groupby("s")}; cash = own = 1.; op, hold = [], []; V, H, U = np.ones(b - a + 1), np.ones(b - a + 1), np.zeros(b - a + 1); P, Tt = px.ffill(limit=10), tr.ffill(limit=60)
    for s in FAILED & set(px.columns): z = px[s].last_valid_index(); P.loc[P.index > z, s] = Tt.loc[Tt.index > z, s] = 1e-6
    vx = vix.reindex(idx).ffill().values
    for t in range(a, b + 1):
        for o in [o for o in op if o["T"] <= t]: cash -= float((o["n"] * o["pay"]).sum()); op.remove(o)
        for o in [o for o in hold if o["T"] <= t]: own += float((o["m"] * (Tt.iloc[o["T"]][o["name"]].values / o["p0"] - 1)).sum()); hold.remove(o)
        if t in G:
            g = G[t]; val = cash - sum(mark(o, t, P, vx) for o in op); free = max(cash - sum(float((o["n"] * o["k"]).sum()) for o in op), 0.); m = min(free, half * max(val, 0.)) / N20
            for T, e in g.groupby("T1"): n = m / e.k1.values; cash += float((n * (e.b1.values - FEE)).sum()); op.append(dict(T=int(T), n=n, k=e.k1.values, pay=e.pay1.values, S=e.C0.values, name=list(e.name), iv=e.iv1.values, v0=vx[t], p0=P[list(e.name)].iloc[pos[e.day.iloc[0]]].values, exp=pd.Timestamp(e.exp1.iloc[0])))
            hv = own + sum(float((o["m"] * (Tt.iloc[t][o["name"]].values / o["p0"] - 1)).sum()) for o in hold); fr = max(own - sum(o["m"].sum() for o in hold), 0.); m = min(fr, half * max(hv, 0.)) / N20
            for T, e in g.groupby("T1"): hold.append(dict(T=int(T), name=list(e.name), m=np.full(len(e), m), p0=Tt.iloc[t][list(e.name)].values))
        V[t - a] = cash - sum(mark(o, t, P, vx) for o in op); H[t - a] = own + sum(float((o["m"] * (Tt.iloc[t][o["name"]].values / o["p0"] - 1)).sum()) for o in hold); U[t - a] = sum(float((o["n"] * o["k"]).sum()) for o in op) / max(V[t - a], 1e-9)
    return pd.Series(V, idx[a:b + 1]), pd.Series(H, idx[a:b + 1]), pd.Series(U, idx[a:b + 1])


def mark(o, t, P, vx):
    S = o["S"] * P.iloc[t][o["name"]].values / o["p0"]; S = np.where(np.isfinite(S), S, np.maximum(o["k"] - o["pay"], 1e-6)); return float((o["n"] * bs_put(np.maximum(S, 1e-6), o["k"], o["iv"] * max(1., vx[t] / o["v0"]), (o["exp"] - P.index[t]).days)).sum())


fall = lambda v: round(100 * float((v / v.cummax() - 1).min()), 1)
growth = lambda v: round(100 * float((v.iloc[-1] / v.iloc[0]) ** (365.25 / max((v.index[-1] - v.index[0]).days, 1)) - 1), 1)


def judge(d, win, say=print):
    """every number of the plan for the windows given (the whole window first)."""
    big, late = list(win); y0, y1 = win[big]; d = d[(d.yr >= y0) & (d.yr <= y1)].copy(); O = {}; m = d[d.set == "main"]
    for side, put in (("puts", True), ("calls", False)):
        e = m[m.put == put]; days = pd.Index(sorted(m.day.unique())); yr = days.str[:4].astype(int).values; c = pick(e); r = res(c); x = rounds_of(c, days, r); o = O[side] = dict(rounds=len(days), listed=len(c), sold=int(r.notna().sum()), per_round=round(float(r.notna().groupby(c.day).sum().reindex(days).fillna(0).mean()), 1))
        o["1"] = stats(x, yr, win); al = e[e.quote]; ra = res(al); A = ra.groupby(al.day).mean().reindex(days); B = r.groupby(c.day).mean().reindex(days); g = (A.notna() & B.notna()).values; o["2"] = stats((B - A)[g], yr[g], win); o["all"] = stats(A.fillna(0.), yr, win); o["the 20, per contract"] = stats(B[B.notna()], yr[B.notna().values], win)
        o["late"] = stats(rounds_of(c, days, res(c, 2)), yr, win); o["double cost"] = stats(rounds_of(c, days, res(c, 1, 2 * FEE)), yr, win); o["quarter gap"] = stats(rounds_of(c, days, res(c, 1, FEE, .25)), yr, win); o["all three"] = stats(rounds_of(c, days, res(c, 2, 2 * FEE, .25)), yr, win); o["same contract"] = stats(rounds_of(c, days, res(c, same=True)), yr, win); o["5"] = {}
        for nm in list(NEAR)[1:]: cq = pick(d[(d.set == nm) & (d.put == put)]); o["5"][nm] = {**stats(rounds_of(cq, days, res(cq)), yr, win), "sold": int(res(cq).notna().sum())}
        for nm in ("iv", "safe"): cq = pick(e, nm); o[nm] = stats(rounds_of(cq, days, res(cq)), yr, win); o[nm]["held"] = round(100 * float((cq.pay == 0).mean()), 1)
        rng = np.random.default_rng(137); k = e[e.ok]; rk = res(k).fillna(0.).values; gd = [np.flatnonzero((k.day == q).values) for q in days]; D = np.array([np.mean([rk[rng.permutation(u)[:N20]].sum() / N20 for u in gd]) for _ in range(100)]); o["random"] = [round(100 * float(v), 3) for v in (D.mean(), np.quantile(D, .05), np.quantile(D, .95))]; o["better than of 100 random lists"] = int((x.mean() > D).sum())
        w = x.sort_values().head(10); o["worst"] = [[q, round(100 * float(v), 2)] for q, v in w.items()]; o["years"] = {int(q): [round(100 * float(x[yr == q].sum()), 2), round(100 * float(A.fillna(0.)[yr == q].sum()), 2), int((yr == q).sum())] for q in np.unique(yr)}; o["plus"] = round(100 * float((x > 0).mean()), 1)
        o["promise"] = {q: [round(100 * float(1 - c.q[(c.yr >= a) & (c.yr <= b)].mean()), 1), round(100 * float((c.pay[(c.yr >= a) & (c.yr <= b)] == 0).mean()), 1)] for q, (a, b) in win.items()}; s_ = c[c.b1.notna()]; base = np.where(s_.put, s_.k1, s_.S); o["paid"] = [round(100 * float(v), 2) for v in ((s_.b1 / base).mean(), (s_.fair * s_.S / base).mean(), (s_.pay1 / base).mean())]; o["same share"] = round(100 * float(s_.same1.eq(True).mean()), 0)
        k = e[e.ok & e.b1.notna()]; rr = res(k); o["groups"] = [[a, b, int(g.sum()), round(100 * float(rr[g].mean()), 3), round(100 * float((k.b1 / np.where(k.put, k.k1, k.S))[g].mean()), 2), round(100 * float((k.pay1 / np.where(k.put, k.k1, k.S))[g].mean()), 2), round(100 * float((k.pay1[g] == 0).mean()), 1), round(100 * float(1 - k.q[g].mean()), 1), tval(rr[g].groupby(k.day[g]).mean().reindex(days).dropna())] for a, b in ((0, .8), (.8, 1.), (1., 1.25), (1.25, 1.6), (1.6, 99)) for g in [((k.ratio >= a) & (k.ratio < b)).values] if g.sum() >= 20]
        k = e[e.quote & e.b1.notna()]; rr = res(k); o["reports"] = {nm: [int(g.sum()), round(100 * float(rr[g].mean()), 3), tval(rr[g].groupby(k.day[g]).mean().dropna())] for nm, g in (("inside", (k.rep > .5).values), ("not", (k.rep <= .5).values)) if g.sum()}
    z = pickle.load(open(f"{OUT}/px.pkl", "rb")); C = f"{Q.TOP}/r136/cboe"; ix = lambda n: pd.Series(dict((pd.Timestamp(a), b) for a, b in json.load(open(f"{C}/{n}.json")))).dropna().sort_index(); c = pick(m[m.put]); V, H, U = account(c, str(c.d1.dropna().min()), str(z["px"].index[min(int(c["T1"].max()), len(z["px"]) - 1)])[:10], z["px"], z["tr"], ix("_VIX")); sp = ix("_SP500TR").reindex(V.index).ffill(); cut = {w: (V.index.year >= a) & (V.index.year <= b) for w, (a, b) in win.items()}; O["3"] = {w: dict(puts=[growth(V[g]), fall(V[g])], shares=[growth(H[g]), fall(H[g])], sp=[growth(sp[g]), fall(sp[g])], used=round(100 * float(U[g].mean()), 0)) for w, g in cut.items()}
    O["curve"] = [[int(str(t)[:10].replace("-", "")), round(float(a), 4), round(float(b), 4), round(float(s), 4)] for t, a, b, s in zip(V.index[::5], V.values[::5], H.values[::5], (sp / sp.iloc[0]).values[::5])]; p, k = O["puts"], O["calls"]; pos = lambda q: all(v[0] > 0 for v in q.values()); first = lambda q: q[big][0] > 0 and q[big][1] >= 2 and q[late][0] > 0; a = O["3"][big]
    O["lines"] = {"1 it earns": first(p["1"]), "2 the forecast helps": first(p["2"]), "3 low risk": a["puts"][1] >= .5 * a["shares"][1] and a["puts"][1] >= a["sp"][1], "4 it survives": all(pos(p[q]) for q in ("late", "double cost", "quarter gap", "same contract")), "5 neighbours": sum(v[big][0] > 0 for v in p["5"].values()) >= 3, "1c the call adds": first(k["1"]), "2c the forecast helps with calls": first(k["2"])}; O["lines"] = {q: bool(v) for q, v in O["lines"].items()}; show(O, win, say); return O


def show(O, win, say=print):
    f = lambda q: "  ".join(f"{w}: {v[0]:+.2f} (t {v[1]})" for w, v in q.items() if isinstance(v, list))
    for side in ("puts", "calls"):
        o = O[side]; say(f"\n== {side}: {o['rounds']} rounds, {o['sold']} sold of {o['listed']} on the lists, {o['per_round']} a round; all figures in % of the money set aside, a round"); say("  1  the 20 (waiting money counts):   " + f(o["1"])); say("  2  the 20 against all, a contract:  " + f(o["2"])); say("     the 20, a contract " + f(o["the 20, per contract"]) + " | all " + f(o["all"]))
        for q in ("late", "double cost", "quarter gap", "same contract", "all three"): say(f"  4  {q}: " + f(o[q]))
        for q, v in o["5"].items(): say(f"  5  {q}: " + f(v) + f" ({v['sold']} sold)")
        say("     dearest in swings: " + f(o["iv"]) + f", held {o['iv']['held']} | safest: " + f(o["safe"]) + f", held {o['safe']['held']}"); say(f"     random lists: {o['random']} (middle, lowest and highest twentieth); better than {o['better than of 100 random lists']} of 100; rounds with a gain {o['plus']} of 100"); say(f"     promised to hold / held: {o['promise']}; paid, fair, cost (of 100 set aside): {o['paid']}; {o['same share']:.0f} of 100 were the very contract chosen"); say("     paid against fair: " + "; ".join(f"{a}-{b}: {n} contracts, result {r:+.2f} (t {t}), paid {pd_}, cost {co}, held {he} (promised {pr})" for a, b, n, r, pd_, co, he, pr, t in o["groups"])); say(f"     reports: {o['reports']}"); say(f"     worst rounds: {o['worst']}"); say(f"     years [the 20, all, rounds]: {o['years']}")
    for w, a in O["3"].items(): say(f"  3  {w}: account of sold puts {a['puts'][0]}% a year, worst fall {a['puts'][1]}% ({a['used']:.0f}% of the money in use); the same shares {a['shares'][0]}%, {a['shares'][1]}%; S&P 500 {a['sp'][0]}%, {a['sp'][1]}%")
    say("  " + "  |  ".join(f"{'HOLDS' if v else 'FAILS'} {q}" for q, v in O["lines"].items()))


def cut(*days):
    """the cut-data test: lists of some evenings made again from tables that end on that evening must be the same."""
    from concurrent.futures import ProcessPoolExecutor
    d = pickle.load(open(f"{OUT}/cases.pkl", "rb"))["d"]; full = pickle.load(open(f"{OUT}/facts.pkl", "rb")); D_ = days or sorted(d.day.unique())[7::37]; bad = 0
    with ProcessPoolExecutor(2) as ex: Z = list(ex.map(W.facts, D_))
    for day, z in zip(D_, Z):
        t = [str(x)[:10] for x in full["dates"]].index(day); g = full["ti"] == t; A = {full["names"][j]: (b, x) for j, b, x in zip(full["si"][g], full["busy"][g], full["X"][g]) if b <= 200}; C = {z["names"][j]: (b, x) for j, b, x in zip(z["si"], z["busy"], z["X"]) if b <= 200}; same = set(A) == set(C); dx = max(float(np.nanmax(np.abs(A[n][1] - C[n][1]))) for n in A if n in C); nan = sum(int((np.isnan(A[n][1]) != np.isnan(C[n][1])).sum()) for n in A if n in C); rk = all(A[n][0] == C[n][0] for n in A if n in C); print(day, "the same 200:", same, "| order the same:", rk, "| largest difference of a fact:", f"{dx:.1e}", "| missing in one only:", nan); bad += not (same and rk and dx < 1e-3 and not nan)
    print("cut-data test:", "ALL THE SAME" if not bad else f"{bad} evenings differ")


def odd():
    """data check before the exam, no result: shares that moved more than 40% in one day, or stopped trading, while a contract would have run."""
    d = pickle.load(open(f"{OUT}/cases.pkl", "rb"))["d"]; d = d[d.quote]; px = pickle.load(open(f"{OUT}/px.pkl", "rb"))["px"]; g = d.groupby(["name", "day"]).agg(t=("t", "min"), T=("T", "max"), n=("k", "size")).reset_index(); E, S = {}, {}
    for r in g.itertuples():
        p = px[r.name].iloc[r.t:r.T + 1]; m = np.log(p.ffill()).diff()
        for q in m.index[m.abs() > np.log(1.4)]: E.setdefault((r.name, str(q)[:10]), [round(float(p.ffill().loc[:q].iloc[-2]), 2), round(float(p.loc[q]), 2), 0])[2] += 1
        if p.isna().iloc[-1]: S.setdefault(r.name, [str(p.last_valid_index())[:10], round(float(p.dropna().iloc[-1]), 2), 0])[2] += 1
    print("moves above 40% in a day:"); [print("  ", a, b, v) for (a, b), v in sorted(E.items(), key=lambda x: x[0][1])]; print("no price at the end (last day, last price, evenings):"); [print("  ", a, v) for a, v in sorted(S.items(), key=lambda x: x[1][0])]


def avail():
    """counts only, no result: how many contracts there are, and how often one that was chosen is quoted again on the next evenings."""
    q = pickle.load(open(f"{OUT}/cases.pkl", "rb")); d, why = q["d"], q["why"]; why["yr"] = why.day.str[:4]; print(why.groupby("yr")[["quoted", "noprice", "unfit"]].mean().round(1).assign(rounds=why.groupby("yr").size()).to_string())
    for nm in NEAR:
        for put in (True, False):
            e = d[(d.set == nm) & (d.put == put)]; c = pick(e); g = e.groupby("yr"); h = c.groupby("yr"); print(f"{nm} {'puts' if put else 'calls'}: " + "; ".join(f"{y}: {len(x)/x.day.nunique():.0f} looked at, {x.quote.sum()/x.day.nunique():.0f} quote rules, {x.ok.sum()/x.day.nunique():.0f} all rules, {len(h.get_group(y))/x.day.nunique():.1f} chosen, quoted next {100*h.get_group(y).d1.notna().mean():.0f}%, after {100*h.get_group(y).d2.notna().mean():.0f}%" for y, x in g if y in h.groups))


def test():
    d = pickle.load(open(f"{OUT}/cases.pkl", "rb"))["d"]; d = d[d.yr == 2019]; judge(d, {"2019": (2019, 2019), "second half": (2019, 2019)})


def madeup():
    """does the judge measure right? The contracts of 2019 with invented ends and prices: shares move by chance (no drift), buyers pay 1.25 times or 0.85 times what the promise costs."""
    from scipy.special import ndtr
    d0 = pickle.load(open(f"{OUT}/cases.pkl", "rb"))["d"]; d0 = d0[d0.yr == 2019].copy()
    for pay in (1.25, .85):
        O = []
        for seed in range(20):
            rng = np.random.default_rng(seed); d = d0.copy(); v = d.sw.values * .9; z = pd.Series(rng.standard_normal(d.groupby(["name", "T", "day"]).ngroups)).iloc[d.groupby(["name", "T", "day"]).ngroup().values].values; d["end"] = d.S * np.exp(v * z - v * v / 2); d["pay"] = np.where(d.put, np.maximum(d.k - d.end, 0), np.maximum(d.end - d.k, 0)); d1 = np.log(d.S / d.k) / v + v / 2; fp = d.k * ndtr(-(d1 - v)) - d.S * ndtr(-d1); fair = np.where(d.put, fp, fp + d.S - d.k)
            for q in ("bid", "b1", "b2"): d[q] = fair * pay
            for q in ("ask", "a1", "a2"): d[q] = fair * pay * 1.1
            for u in ("1", "2"): d["k" + u], d["T" + u], d["pay" + u], d["same" + u] = d.k, d["T"], d.pay, True
            d["d1"] = d.day; d["ok"] = True; d["quote"] = True; d["ratio"] = d.bid / (d.fair * d.S); e = d[(d.set == "main") & d.put]; r = res(e); O.append([100 * float(r.mean()), 100 * float(((pay - 1) * fair[(d.set == "main") & d.put] - FEE).div(e.k).mean()) if hasattr(fair, "div") else 100 * float((((pay - 1) * fair[((d.set == "main") & d.put).values] - FEE) / e.k.values).mean())])
        O = np.array(O); print(f"buyers pay {pay} x cost: result {O[:, 0].mean():+.3f} of 100 set aside (must be {O[:, 1].mean():+.3f}, chance error {O[:, 0].std() / np.sqrt(len(O)):.3f})")


def exam():
    d = pickle.load(open(f"{OUT}/cases.pkl", "rb"))["d"]; O = judge(d, {"2020-26": (2020, 2026), "2023-26": (2023, 2026)}); json.dump(O, open(os.path.join(HERE, "partb137.json"), "w"), indent=0)


SPL = W.splits() if os.path.exists(f"{Q.STO}/split.csv") else {}
if __name__ == "__main__": dict(prices=prices, cases=cases, avail=avail, odd=odd, cut=cut, test=test, madeup=madeup, exam=exam)[sys.argv[1]](*sys.argv[2:])
