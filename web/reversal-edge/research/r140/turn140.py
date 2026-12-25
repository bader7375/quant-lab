"""Round 140: sell the put instead of buying the share, only when the rebound rule (Rebound 100, round 111) buys. Plan: PREREG.md.
R138_OPEN=1 R131_OPEN=1 python3 turn140.py base       prices, lists and the rule's trades, kept small                                    -> <top>/r140/base.pkl
... turn140.py cut        the puts of the 100 shares of every evening with quotes (quotes only, no results)          -> <top>/r140/puts.pkl
... turn140.py link       how the swing charged hangs on what is known that evening (prices only)                    -> link140.json
... turn140.py practice   1990-2019, prices by formula, every version                                                 -> practice140.json
... turn140.py exam V     2020-26, real quotes, the chosen version V                                                  -> exam140.json
Quotes: DoltHub, post-no-preference/options, licence CC BY-SA 4.0."""
import os, sys, json, pickle, time, warnings; warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r107", "../r108", "../r109", "../r111", "../r131", "../r136", "../r137", "../r138")]
import numpy as np, pandas as pd
from scipy.special import ndtr
from fear138 import rd, bills, judge, nw, TOP, OPEN; from steer138 import market; from exam138 import same_fall
from concurrent.futures import ProcessPoolExecutor
OUT = f"{TOP}/r140"; os.makedirs(OUT, exist_ok=True); HERE = os.path.dirname(os.path.abspath(__file__)); FEE = .65 / 100; COST = .004; WIN = {"1990-2003": ("1990-02-01", "2003-12-31"), "2004-12": ("2004-01-01", "2012-12-31"), "2013-19": ("2013-01-01", "2019-12-31")}; NEW = {"2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31")}


def bs(S, K, v, t, r=0.):
    """put by the option formula, prices without dividends in them; arrays welcome. v = swing a year, t = years."""
    t = np.maximum(t, 1e-9); s = np.maximum(v, 1e-4) * np.sqrt(t); F = S * np.exp(r * t); d = np.log(F / K) / s + s / 2; return np.exp(-r * t) * (K * ndtr(s - d) - F * ndtr(-d))


def swing(p, S, K, t, r=0.):
    """the swing the price p pays for."""
    lo, hi = np.full(np.shape(p), .02), np.full(np.shape(p), 5.)
    for _ in range(45): m = (lo + hi) / 2; up = bs(S, K, m, t, r) < p; lo, hi = np.where(up, m, lo), np.where(up, hi, m)
    return (lo + hi) / 2


def base():
    X = pickle.load(open(f"{TOP}/r107/long111_all.pkl", "rb"))[0]; R = pickle.load(open(f"{TOP}/r107/exam111.pkl", "rb"))["R"]; t = R[("1", .002, 0, 0)][2].copy(); t["j"] = [X["C"].columns.get_loc(s[3:]) for s in t.stock]
    k = X["C"].index >= "1988-06-01"; pickle.dump(dict(C=X["C"][k], el=X["el"][k], z3=X["z3"][k], trades=t, eq=R[("1", .002, 0, 0)][0]), open(f"{OUT}/base.pkl", "wb"), protocol=4); print(X["C"][k].shape, len(t), "trades")


def load(): return pickle.load(open(f"{OUT}/base.pkl", "rb"))


def names_of(B):
    """my name of a share -> its symbol in the quotes, by year (made in round 137)."""
    M = json.load(open(f"{TOP}/r137/match.json")); O = {}
    for s, y in M.items(): [O.setdefault((n, a), s) for a, n in y.items() if n == s]
    for s, y in M.items(): [O.setdefault((n, a), s) for a, n in y.items()]
    return O


def one(a):
    import chain137 as Q
    from partb137 import daytime
    day, st, want, raw = a; q = Q.quotes(st); q = q[q.sym.isin(set(want)) & (q.ask > 0) & (q.ask >= q.bid)]; noon = daytime(st); im = Q.implied(q, day) if len(q) else {}; p = q[q.put]; e = (pd.to_datetime(p.exp) - pd.Timestamp(day)).dt.days.values; S = p.sym.map({s: float(im[s]) if s in im and (noon or not np.isfinite(raw.get(s, np.nan))) else raw.get(s, np.nan) for s in want}).values.astype(float)
    ok = (e >= 5) & (e <= 75) & (p.k.values / S > .7) & (p.k.values / S < 1.12); fit = p.sym.map({s: s in im and np.isfinite(raw.get(s, np.nan)) and abs(np.log(im[s] / raw[s])) < (.15 if noon else .03) for s in want}).values.astype(bool); g = ok & fit; return pd.DataFrame(dict(day=day, sym=p.sym.values[g], days=e[g].astype("int16"), k=p.k.values[g], bid=p.bid.values[g], ask=p.ask.values[g], S=S[g], noon=noon))


def cut():
    import chain137 as Q; from spread138 import evenings
    B = load(); M = names_of(B); ev = evenings(); C = Q.raw()["close"]; idx = B["C"].index; nm = list(B["C"].columns); J = []; tr = B["trades"]; held = {}
    for a in tr[tr.out >= "2019-01-01"].itertuples(): [held.setdefault(d, set()).add(a.stock[3:]) for d in idx[(idx >= a.buy) & (idx <= a.out + pd.Timedelta(days=60))]]
    for d, st in ev.items():
        t = pd.Timestamp(d)
        if t not in idx or t not in C.index: continue
        L = set(np.array(nm)[B["el"].loc[t].values.astype(bool)]) | held.get(t, set()); y = str(t.year); w = {M[n, y]: n for n in L if (n, y) in M}; c = C.loc[t]; J.append((d, st, list(w), {s: float(c[s]) for s in w if s in c and np.isfinite(c[s])}))
    t0 = time.time()
    with ProcessPoolExecutor(4) as ex: D = pd.concat(ex.map(one, J, chunksize=10), ignore_index=True)
    D["sym"] = D.sym.astype("category"); D["day"] = pd.to_datetime(D.day); D.to_pickle(f"{OUT}/puts.pkl"); print(len(J), "evenings,", len(D), "puts,", D.sym.nunique(), "symbols;", round(D.groupby("day").sym.nunique().mean(), 1), f"shares an evening | {time.time()-t0:.0f} s")


def facts(C):
    """what is known in the evening: own swings (5, 21, 63, 250 sessions), the VIX, the last 3-day and 20-day move in own swings. sessions x shares x 7."""
    c = np.log(C.ffill(limit=5).values); r = np.vstack([np.full((1, c.shape[1]), np.nan), np.diff(c, axis=0)]); v = pd.DataFrame(np.clip(r, -.4, .4) ** 2); F = [np.log(np.sqrt(np.maximum(v.rolling(n, min_periods=int(.7 * n)).mean().values, 1e-7) * 252)).astype("float32") for n in (5, 21, 63, 250)]; s = np.exp(F[3]) / np.sqrt(252)
    mv = lambda n: np.vstack([np.full((n, c.shape[1]), np.nan), c[n:] - c[:-n]]) / (s * np.sqrt(n)); vix = rd("_VIX").c.reindex(C.index).ffill().values; return np.stack(F + [np.repeat(np.log(vix)[:, None], c.shape[1], 1).astype("float32"), np.clip(mv(3), -6, 6).astype("float32"), np.clip(mv(20), -6, 6).astype("float32")], -1)


def wing(z): return np.stack([z, z * z, np.minimum(z, 0.) ** 2], -1)


class Price:
    """swing charged = exp(a line of the facts) x a smile. Side 0 = bid, 1 = ask."""
    def __init__(s, L=None): s.L = L or json.load(open(f"{HERE}/link140.json")); s.b = [np.array(x) for x in s.L["level"]]; s.w = [np.array(x) for x in s.L["smile"]]
    def level(s, F, side): return np.exp(s.b[side][0] + F @ s.b[side][1:])
    def swing(s, F, S, K, days, side): a = s.level(F, side); t = np.maximum(days, .5) / 365; z = np.clip(np.log(S / K) / (a * np.sqrt(t)), -2.5, 3.); return a * np.exp(wing(z) @ s.w[side][:3] + s.w[side][3] * np.log(np.clip(days, 5, 75) / 30.))


def link():
    B = load(); D = pd.read_pickle(f"{OUT}/puts.pkl"); M = {}; [M.setdefault(v, k[0]) for k, v in names_of(B).items()]; D = D[~D.noon & (D.days >= 10) & (D.days <= 60) & (D.bid >= .05 * np.sqrt(D.S / 50)) & (D.ask <= D.bid * 1.6 + .05) & (D.k / D.S > .8) & (D.k / D.S < 1.06)]; F = facts(B["C"]); idx = B["C"].index; col = {c: i for i, c in enumerate(B["C"].columns)}
    t = idx.searchsorted(D.day.values); j = D.sym.map({s: col.get(M.get(s), -1) for s in D.sym.cat.categories}).astype(int).values; X = F[t, j]; g = (j >= 0) & np.isfinite(X).all(1); D, X = D[g], X[g]; rate = np.maximum(rd("_IRX").c.reindex(idx, method="ffill").values[t[g]], 0) / 100; S, K, T = D.S.values, D.k.values, D.days.values / 365; O = dict(level=[], smile=[], puts=len(D), evenings=int(D.day.nunique()))
    for side, p in enumerate((D.bid.values, D.ask.values)):
        iv = swing(p, S, K, T, rate); ok = (iv > .05) & (iv < 4); near = ok & (np.abs(np.log(S / K)) < .03) & (D.days.values >= 18) & (D.days.values <= 45); A = np.column_stack([np.ones(near.sum()), X[near]]); b = np.linalg.lstsq(A, np.log(iv[near]), rcond=None)[0]; a = np.exp(b[0] + X @ b[1:]); z = np.clip(np.log(S / K) / (a * np.sqrt(T)), -2.5, 3.); y = np.log(iv / a); W = np.column_stack([wing(z), np.log(D.days.values / 30.)]); w = np.linalg.lstsq(W[ok], y[ok] , rcond=None)[0]; e = y - W @ w; O["level"].append([round(float(x), 5) for x in b]); O["smile"].append([round(float(x), 5) for x in w]); yr = D.day.dt.year.values
        print("bid" if side == 0 else "ask", "level: 1, own swing 5/21/63/250, VIX, 3-day, 20-day move:", O["level"][-1], "smile and time:", O["smile"][-1], "\n   explains near the price", round(1 - np.var(np.log(iv[near]) - A @ b) / np.var(np.log(iv[near])), 3), "all", round(1 - np.var(e[ok]) / np.var(np.log(iv[ok])), 3), "middle error by year", {int(q): round(float(np.median(e[ok & (yr == q)])), 3) for q in np.unique(yr)})
        # at the rule's own moments: is the formula fair there? (entries: the evening of the buy; prices only)
        tr = B["trades"]; key = set(zip(tr.buy.values, tr.stock.str[3:])); inv = {v: k for k, v in col.items()}; at = np.array([(d, inv[q]) in key for d, q in zip(D.day.values, j[g])]); m = at & ok & (np.abs(np.log(S / K)) < .06); print("   at the rule's buys:", int(m.sum()), "puts, middle error", round(float(np.median(e[m])), 3), "calm", round(float(np.median(e[m & (X[:, 4] < np.log(20))])), 3), "VIX above 30", round(float(np.median(e[m & (X[:, 4] > np.log(30))])), 3)); O.setdefault("at the buys", []).append(round(float(np.median(e[m])), 4))
    json.dump(O, open(f"{HERE}/link140.json", "w")); P = Price(O)          # against Cboe's indices of five shares, 2011-19
    for f, n in (("_VXAPL", "AAPL"), ("_VXAZN", "AMZN"), ("_VXGOG", "GOOGL"), ("_VXGS", "GS"), ("_VXIBM", "IBM")):
        q = f"{TOP}/r136/cboe/{f}.json"
        if not os.path.exists(q) or n not in col: print(n, "no index here"); continue
        r = json.load(open(q)); r = r.get("rows", r) if isinstance(r, dict) else r; c = pd.Series({pd.Timestamp(x[0]): x[-1] if len(x) < 5 else x[4] for x in r}).dropna(); c = c[(c.index >= "2011-01-01") & (c.index <= "2019-12-31")]; i = idx.get_indexer(c.index); c, i = c[i >= 0], i[i >= 0]; FF = F[i, col[n]]; m = np.sqrt(P.level(FF, 0) * P.level(FF, 1)); print(n, len(c), "evenings 2011-19: formula / Cboe's index, middle", round(float(np.median(100 * m / c.values)), 3), "link of the logs", round(float(np.corrcoef(np.log(m), np.log(c.values.astype(float)))[0, 1]), 3)); O.setdefault("cboe", {})[n] = round(float(np.median(100 * m / c.values)), 3)
    json.dump(O, open(f"{HERE}/link140.json", "w"))


if __name__ == "__main__":
    a = sys.argv[1]
    if a in ("base", "cut", "link"): dict(base=base, cut=cut, link=link)[a]()
    else: import book140; getattr(book140, a)(*sys.argv[2:])
