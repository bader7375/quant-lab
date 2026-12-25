"""Round 139: puts on the whole US market, sold only while fear is dear and easing (the light of A10, round 138). Plan: PREREG.md.
R138_OPEN=1 python3 insure139.py cases     reads the real quotes: which put, what it brought (both sets of weeks)       -> <top>/r139/cases.pkl
R138_OPEN=1 python3 insure139.py link      swing charged / VIX by distance, from real SPY bids (prices only)              -> link139.json
R138_OPEN=1 python3 insure139.py tests     T1, T2, T3 and the lines, then everything for information                       -> insure139.json
Quotes: DoltHub, post-no-preference/options, licence CC BY-SA 4.0."""
import os, sys, json, pickle; HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", "../r136", "../r137", "../r138")]
from fear138 import *; from steer138 import market; from exam138 import same_fall; from math import erf, sqrt, log, exp
import chain137 as Q; from spread138 import evenings, noon, BROAD
from concurrent.futures import ProcessPoolExecutor
OUT = f"{TOP}/r139"; os.makedirs(OUT, exist_ok=True); HERE = os.path.dirname(os.path.abspath(__file__)); FEE1 = .65 / 100; YIELD = .017; START = pd.Timestamp("2019-01-07")
KIND = {"5%": (.05, .03, .07), "3%": (.03, .015, .045), "8%": (.08, .06, .10)}; OLD = {"2006-12": ("2006-07-17", "2012-12-31"), "2013-19": ("2013-01-01", "2019-12-31")}; BOTH = ("2006-07-17", "2019-12-31"); NEW = {"2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31")}
N = lambda x: .5 * (1 + erf(x / sqrt(2)))


def put(S, K, v, t, r=0.):
    """price of a put by the option formula; v = swing a year (0.20 = 20%), t in years, r = bill rate; the fund pays 1.7% a year."""
    if t <= 0: return max(0., K - S)
    F = S * exp((r - YIELD) * t); s = max(v, 1e-4) * sqrt(t); d = log(F / K) / s + s / 2; return exp(-r * t) * (K * N(s - d) - F * N(-d))


def swing(p, S, K, t, r=0.):
    lo, hi = .01, 4.
    if p <= put(S, K, lo, t, r): return lo
    for _ in range(50): m = (lo + hi) / 2; lo, hi = (m, hi) if put(S, K, m, t, r) < p else (lo, m)
    return (lo + hi) / 2


# ---- real quotes
def near(z, s, k, end):
    """the contract sold on a later evening: the chosen one, else the nearest quoted: end at most 7 days away (the same first), strike at most 3% away."""
    g = z[(z.sym == s) & (z.bid > 0)]; e = np.abs((pd.to_datetime(g.exp) - pd.Timestamp(end)).dt.days)
    for x in sorted(set(e[e <= 7])):
        for ex in sorted(g.exp[e == x].unique(), reverse=True):
            f = g[(g.exp == ex) & (np.abs(g.k / k - 1) <= .03 + 1e-9)]
            if len(f): u = f.iloc[int(np.argmin(np.abs(f.k.values - k).round(6)))]; return dict(end=ex, k=float(u.k), bid=float(u.bid), ask=float(u.ask))
    return None


def one(a):
    day, st, nxt, wk = a; q = Q.quotes(st); q = q[q.sym.isin(BROAD) & (q.ask > 0) & (q.ask >= q.bid)]; S = Q.implied(q, day); p = q[q.put & (q.bid > 0)]; L = []; later = []
    for d, s in nxt: z = Q.quotes(s); z = z[z.sym.isin(BROAD) & (z.ask > 0) & (z.ask >= z.bid)]; later.append((d, z[z.put], Q.implied(z, d) if noon(s) else {}))
    for s in BROAD:
        g = p[p.sym == s]
        if s not in S.index or not len(g): continue
        S0 = float(S[s]); e = (pd.to_datetime(g.exp) - pd.Timestamp(day)).dt.days
        for nm, (x0, x1, x2) in KIND.items():
            for x in sorted(e[(e >= 20) & (e <= 45)].unique(), key=lambda v: (abs(v - 30), v)):
                f = g[(e == x) & (g.k >= (1 - x2) * S0 - 1e-9) & (g.k <= (1 - x1) * S0 + 1e-9)]
                if len(f): break
            else: continue
            c = f.iloc[int(np.argmin(np.abs(f.k.values / S0 - (1 - x0)).round(6)))]; r = dict(day=day, week=wk, fund=s, kind=nm, S=S0, k=float(c.k), end=c.exp, seen=float(c.bid), fills=[])
            for d, z, im in later:
                u = near(z, s, r["k"], r["end"])
                if u:
                    w = near(z.assign(bid=z.ask), s, u["k"] - .05 * S0, u["end"]); u |= dict(day=d, S=float(im[s]) if s in im else None, low=dict(k=w["k"], ask=w["ask"]) if w and w["end"] == u["end"] and w["k"] < u["k"] else None)
                r["fills"].append(u)
            L.append(r)
    return L


def cases():
    ev = evenings(); S = list(ev); jobs = []
    for wk in (0, 7):
        block = {}
        for d in S: block[(pd.Timestamp(d) - START - pd.Timedelta(days=wk)).days // 14] = d
        for d in sorted(set(block.values())): i = S.index(d); n = [x for x in S[i + 1:i + 3]]; n = n if n and (pd.Timestamp(n[0]) - pd.Timestamp(d)).days <= 8 else []; jobs.append((d, ev[d], [(x, ev[x]) for x in n], wk))
    with ProcessPoolExecutor(4) as ex: T = [r for L in ex.map(one, jobs, chunksize=6) for r in L]
    pickle.dump(T, open(f"{OUT}/cases.pkl", "wb")); print(len(jobs), "evenings of choice (both sets of weeks);", len(T), "puts looked at;", sum(bool(r["fills"] and r["fills"][0]) for r in T), "could be sold on the next evening")


def bids(a):
    """swing charged in the real bids of SPY puts, one evening."""
    day, st, vix, r = a; q = Q.quotes(st); q = q[(q.sym == "SPY") & (q.ask > 0) & (q.ask >= q.bid)]; S = Q.implied(q, day)
    if "SPY" not in S.index: return []
    S = float(S["SPY"]); p = q[q.put & (q.bid > 0)]; e = (pd.to_datetime(p.exp) - pd.Timestamp(day)).dt.days.values; L = []
    for k, b, a_, x in zip(p.k.values, p.bid.values, p.ask.values, e):
        if 20 <= x <= 45 and .015 <= 1 - k / S <= .12: L.append((day, x, k / S, swing(b, S, k, x / 365, r) * 100 / vix, swing(a_, S, k, x / 365, r) * 100 / vix, log(S / k) / (vix / 100 * sqrt(x / 365))))
    return L


def link():
    ev = evenings(); vix = rd("_VIX").c; b = rd("_IRX").c; J = [(d, s, float(vix[d]), max(float(b[:d].iloc[-1]), 0) / 100) for d, s in ev.items() if not noon(s) and pd.Timestamp(d) in vix.index][::2]
    with ProcessPoolExecutor(4) as ex: Z = pd.DataFrame([r for L in ex.map(bids, J, chunksize=8) for r in L], columns=["day", "days", "ks", "bid", "ask", "z"])
    Z = Z[(Z.z < 3) & (Z.bid > .3)]; o = {}
    for c in ("bid", "ask"): B, A = np.polyfit(Z.z, Z[c], 1); o[c] = [round(float(A), 4), round(float(B), 4)]; e = Z[c] - A - B * Z.z; print(c, "side: swing charged / VIX =", o[c][0], "+", o[c][1], "x distance; explains", round(1 - float(e.var() / Z[c].var()), 2), "; middle error by year", {y: round(float(v), 3) for y, v in e.groupby(Z.day.str[:4]).median().items()})
    o["evenings"], o["puts"] = int(Z.day.nunique()), len(Z); json.dump(o, open(f"{HERE}/link139.json", "w")); print(o)


# ---- the account: money set aside, puts sold, valued every evening
def insure(rounds, idx, S, vix, cash, half=.5, fee=FEE1):
    """rounds: dicts t (session of sale), T (last session), fund, k, bid, S0, vix0, days (left on the day of sale), w (part of the round), low = (k, ask) or None. S = closes by fund (array by session). -> daily value, money promised, results"""
    by = {}; [by.setdefault(r["t"], []).append(r) for r in rounds]; C, op, E, U = 1., [], np.ones(len(idx)), np.zeros(len(idx)); i = cash.values; day = idx.values.astype("datetime64[D]").astype(int); rate = [max(float(x), 0) for x in rd("_IRX").c.reindex(idx, method="ffill").fillna(0) / 100]
    val = lambda o, t: put(S[o["fund"]][t], o["k"], o["iv"] * max(1., vix[t] / o["vix0"]), (o["e"] - day[t]) / 365, rate[t]) - (put(S[o["fund"]][t], o["low"][0], o["iv2"] * max(1., vix[t] / o["vix0"]), (o["e"] - day[t]) / 365, rate[t]) if o["low"] else 0.)
    for t in range(len(idx)):
        C *= 1 + i[t]
        for o in [o for o in op if o["T"] <= t]: s = S[o["fund"]][o["T"]]; C -= o["n"] * (max(0., o["k"] - s) - (max(0., o["low"][0] - s) if o["low"] else 0.)); op.remove(o)
        if t in by:
            e = C - sum(o["n"] * val(o, t) for o in op); free = max(e - sum(o["n"] * o["k"] for o in op), 0.); m = min(free, half * e)
            for r in by[t]:
                n = m * r["w"] / r["k"]; x = r["days"] / 365; got = r["bid"] - fee - ((r["low"][1] + fee) if r["low"] else 0.); C += n * got; op.append(dict(r, n=n, e=day[t] + r["days"], iv=swing(r["bid"], r["S0"], r["k"], x, rate[t]), iv2=swing(r["low"][1], r["S0"], r["low"][0], x, rate[t]) if r["low"] else 0.))
        E[t] = C - sum(o["n"] * val(o, t) for o in op); U[t] = sum(o["n"] * o["k"] for o in op) / E[t]
    return pd.Series(E, idx), pd.Series(U, idx)


def left(R, U, cash, sp, a, b):
    """what is left of the gain above bills after the S&P 500's part, on the days with something promised (a straight line on daily gains)."""
    z = pd.DataFrame(dict(y=R - cash, x=sp - cash))[(U.shift(1).fillna(0) > 0) | (U > 0)][a:b].dropna(); n = len(R[a:b])
    if len(z) < 30: return dict(days=len(z))
    b1, _ = np.polyfit(z.x, z.y, 1); e = z.y - b1 * z.x; k = 25200 * len(z) / n; return dict(days=len(z), market=round(float(b1), 2), all=round(k * float(z.y.mean()), 2), left=round(k * float(e.mean()), 2), t=round(nw(e.values), 1))


def full(R, U, cash, sp, W):
    return {n: judge(R, cash, *w) | dict(sp=same_fall(R, cash, sp, *w), left=left(R, U, cash, sp, *w)) for n, w in W.items()}


def real(T, on, kind="5%", week=0, late=0, funds=BROAD, close=None, idx=None, vix=None, state=True, low=False, dear=1):
    """the rounds sold at real bids, ready for the account; and the result of each put for each 100 set aside."""
    pos = {str(d)[:10]: i for i, d in enumerate(idx)}; L = []; res = {}
    for r in T:
        if r["kind"] != kind or r["week"] not in (week if isinstance(week, tuple) else (week,)) or r["fund"] not in funds or (state and not on.get(r["day"], 0)): continue
        f = r["fills"][late] if len(r["fills"]) > late else None
        if not f or f["day"] not in pos or pd.Timestamp(f["end"]) > idx[-1] or (low and not f["low"]): continue
        bid = f["bid"] - (dear - 1) * (f["ask"] - f["bid"]) / 2; fee = FEE1 * dear
        if bid <= fee: continue
        t = pos[f["day"]]; T_ = int(idx.searchsorted(pd.Timestamp(f["end"]), side="right")) - 1; c = close[r["fund"]]; q = (f["low"]["k"], f["low"]["ask"]) if low else None
        if low and bid - q[1] <= 2 * fee: continue
        L.append(dict(t=t, T=T_, fund=r["fund"], k=f["k"], bid=bid - (dear - 1) * FEE1, S0=f["S"] or c[t], vix0=vix[t], days=(pd.Timestamp(f["end"]) - idx[t]).days, w=1 / len(funds), low=q)); res.setdefault(r["day"], []).append(100 * (bid - fee - max(0., f["k"] - c[T_])) / f["k"])
    return L, pd.Series({d: float(np.mean(v)) for d, v in res.items()}).sort_index(), res


def rnd(m, a, b): x = m[a:b]; return dict(rounds=len(x), mean=round(float(x.mean()), 3), t=round(nw(x.values, 3), 1), worst=round(float(x.min()), 1)) if len(x) > 5 else dict(rounds=len(x))


def formula(on, idx, sp, vix, L, wk=0, x=.05, state=True, cut=.05):
    """the rule by formula on the S&P 500: chosen on the last session of every 14 days, sold at the next close, ends four weeks after the evening of choice."""
    block = {}; day = pd.Series(idx, idx); A, B = L["bid"]; J = []; res = {}; rate = rd("_IRX").c.reindex(idx, method="ffill").fillna(0) / 100
    for i, d in enumerate(idx): block[(d - START - pd.Timedelta(days=wk)).days // 14] = i
    for i in sorted(block.values()):
        t = i + 1
        if t >= len(idx) or (state and not on.iloc[i]): continue
        end = idx[i] + pd.Timedelta(days=28)
        if end > idx[-1]: continue
        K = (1 - x) * sp[i]; T_ = int(idx.searchsorted(end, side="right")) - 1; n = (end - idx[t]).days; z = log(sp[t] / K) / (vix[t] / 100 * sqrt(n / 365)); v = vix[t] / 100 * max(A + B * z, .3); p = put(sp[t], K, v, n / 365, max(float(rate.iloc[t]), 0)) * (1 - cut); fee = 10 * FEE1       # 0.65 dollar a contract on a fund at a tenth of the index
        if p <= fee: continue
        J.append(dict(t=t, T=T_, fund="sp", k=K, bid=p, S0=sp[t], vix0=vix[t], days=n, w=1., low=None)); res[str(idx[i])[:10]] = 100 * (p - fee - max(0., K - sp[T_])) / K
    return J, pd.Series(res)


def tests():
    D = dials(); L = json.load(open(f"{HERE}/link139.json")); T = pickle.load(open(f"{OUT}/cases.pkl", "rb")); on = wish(D, "A10"); sptr = market(D.sp, rd("_SP500TR").c); O = {}; p1 = lambda j: f"{j['growth']:+.2f} / {j['fall']}, above bills {j['above']:+.2f} (t {j['t']}), per point {j['ratio']}, S&P of the same fall ({j['sp']['share']}%) {j['sp']['growth']:+.2f}, left after the market {j['left'].get('left')} (t {j['left'].get('t')}), worst evening {j['night']}"
    # T1: the PUT index with the light
    ix = D["2006-07-17":"2019-12-31"].index; ch = bills(ix); g = rd("_PUT").c.reindex(ix).ffill().pct_change().fillna(0); R, H_, tr, _ = account(on.reindex(ix), g, ch); W = dict(OLD, both=BOTH); O["T1 light"] = full(R, H_, ch, sptr.reindex(ix), W); O["T1 always"] = full(g, g * 0 + 1, ch, sptr.reindex(ix), W); O["T1 trades"] = tr
    for k in ("T1 light", "T1 always"): [print(k, n, p1(j)) for n, j in O[k].items()]
    # T2: the rule by formula
    sp, vx = D.sp.reindex(ix).values, D.vix.reindex(ix).ffill().values
    for nm, wk, st in (("T2 light", 0, True), ("T2 always", 0, False), ("T2 light, the other weeks", 7, True)):
        J, m = formula(on.reindex(ix), ix, sp, vx, L, wk, state=st); E, U = insure(J, ix, dict(sp=sp), vx, ch, fee=10 * FEE1); O[nm] = full(E.pct_change().fillna(0), U, ch, sptr.reindex(ix), W); O[nm + ", rounds"] = {n: rnd(m, *w) for n, w in W.items()}; [print(nm, n, p1(j), "| rounds", O[nm + ", rounds"][n]) for n, j in O[nm].items()]
    # T3: the other weeks, real quotes; and everything of 2020-26 for information
    iz = D["2019-12-31":].index; cz = bills(iz); cz.iloc[0] = 0; close = {s: Q.raw()["close"][s].reindex(iz).ffill().values for s in BROAD}; vz = D.vix.reindex(iz).ffill().values; oz = {str(d)[:10]: v for d, v in on.items()}; sz = sptr.reindex(iz); K = dict(close=close, idx=iz, vix=vz); T = [r for r in T if r["day"] >= "2020-01-01"]; O["real"] = {}
    light = {"light, time lines 0.90 and 0.95": wish(D, "A10", two=(.90, .95)), "light, time lines 1.00 and 1.05": wish(D, "A10", two=(1., 1.05)), "light, middle of the VIX x 0.9": wish(D, "A10", lm=.9), "light, middle of the VIX x 1.1": wish(D, "A10", lm=1.1)}
    V = {"the rule": {}, "T3 the other weeks": dict(week=7), "always": dict(state=False), "always, the other weeks": dict(state=False, week=7), "SPY alone": dict(funds=("SPY",)), "DIA alone": dict(funds=("DIA",)), "MDY alone": dict(funds=("MDY",)), "3% below": dict(kind="3%"), "8% below": dict(kind="8%"), "one evening late": dict(late=1), "double cost": dict(dear=2), "with a put bought 5 points lower": dict(low=True)} | {k: dict(on=v) for k, v in light.items()}
    for nm, q in V.items():
        q = dict(q); o = q.pop("on", None); o = oz if o is None else {str(d)[:10]: v for d, v in o.items()}; J, m, res = real(T, o, **q, **K); E, U = insure(J, iz, close, vz, cz, fee=FEE1 * q.get("dear", 1)); R = E.pct_change().fillna(0); O["real"][nm] = full(R, U, cz, sz, NEW) | dict(rounds={n: rnd(m, *w) for n, w in NEW.items()}, trades=len(J), won=round(100 * float(np.mean([x > 0 for v in res.values() for x in v]))), used=round(100 * float(U.mean())))
        [print(f"{nm:34s}", n, p1(O["real"][nm][n]), "| rounds", O["real"][nm]["rounds"][n]) for n in NEW]
        if nm in ("the rule", "T3 the other weeks", "always"): O["real"][nm]["years"] = {int(y): [round(100 * float((1 + r).prod() - 1), 2), round(100 * float((1 + r).prod() - (1 + cz[r.index]).prod()), 2)] for y, r in R["2020":].groupby(R["2020":].index.year)}; O["real"][nm]["year rounds"] = {y: rnd(m, f"{y}-01-01", f"{y}-12-31") for y in range(2020, 2027)}; print("   years (growth, above bills):", O["real"][nm]["years"]); O["real"][nm]["daily"] = {str(d)[:10]: round(float(e), 5) for d, e in E.items()} if nm == "the rule" else None
    # by formula in 2020-26 beside the real quotes: is the formula a fair picture?
    J, m = formula(on.reindex(iz), iz, D.sp.reindex(iz).values, vz, L); _, ms, _ = real(T, oz, funds=("SPY",), **K); O["formula against real, SPY, 2020-26"] = dict(formula=rnd(m, "2020", "2026-12-31"), real=rnd(ms, "2020", "2026-12-31"), both=round(float(pd.concat([m, ms], axis=1).dropna().corr().iloc[0, 1]), 2)); print(O["formula against real, SPY, 2020-26"])
    # before the VIX3M: half a light
    rat = D.vix / D.mid; h = np.zeros(len(D)); s = False
    for i, v in enumerate(rat.values): s = (v >= .85 if s else v > 1) if np.isfinite(v) else False; h[i] = s
    h = pd.Series(h, D.index); io = D["1996-08-02":"2006-07-14"].index; go = rd("_PUT").c.reindex(io).ffill().pct_change().fillna(0); co = bills(io); R, H_, *_ = account(h.reindex(io), go, co); w = {"1996-2006": ("1996-08-02", "2006-07-14")}; O["half light, PUT index"] = full(R, H_, co, sptr.reindex(io), w); O["always, PUT index 1996-2006"] = full(go, go * 0 + 1, co, sptr.reindex(io), w); print("half light, PUT index", p1(O["half light, PUT index"]["1996-2006"])); print("always, PUT index", p1(O["always, PUT index 1996-2006"]["1996-2006"]))
    iq = D["1991-01-14":"2006-07-14"].index; cq = bills(iq); w = {"1991-2006": ("1991-01-14", "2006-07-14")}
    for nm, st in (("half light, by formula", True), ("always, by formula 1991-2006", False)): J, m = formula(h.reindex(iq), iq, D.sp.reindex(iq).values, D.vix.reindex(iq).ffill().values, L, state=st); E, U = insure(J, iq, dict(sp=D.sp.reindex(iq).values), D.vix.reindex(iq).ffill().values, cq, fee=10 * FEE1); O[nm] = full(E.pct_change().fillna(0), U, cq, sptr.reindex(iq), w); print(nm, p1(O[nm]["1991-2006"]), rnd(m, "1991", "2006-12-31"))
    a, b, c, r = O["T1 light"], O["T1 always"], O["T2 light"], O["real"]["T3 the other weeks"]["rounds"]; ok = {}
    ok["1 it earns"] = all(q[n]["above"] > 0 for q in (a, c) for n in OLD) and a["both"]["t"] >= 2 and c["both"]["t"] >= 2; ok["2 the light helps"] = all(a[n]["fall"] < b[n]["fall"] and a[n]["ratio"] > b[n]["ratio"] for n in OLD); ok["3 better than the plain market"] = all(q[n]["growth"] > q[n]["sp"]["growth"] for q in (a, c) for n in OLD); ok["4 insurance, not only market"] = all(q[n]["left"]["left"] > 0 for q in (a, c) for n in OLD); ok["5 the other weeks"] = r["2020-26"]["mean"] > 0 and r["2020-26"]["t"] >= 2 and r["2023-26"]["mean"] > 0
    O["lines"] = {k: bool(v) for k, v in ok.items()}; print("LINES:", O["lines"]); json.dump(O, open(f"{HERE}/insure139.json", "w"), indent=0, default=float)


if __name__ == "__main__": assert OPEN; dict(cases=cases, link=link, tests=tests)[sys.argv[1]]()
