"""Round 145: the bad month of a whole book of sold options. Shares fall together: one common wind blows on all of them.
Each share's end price comes from the chance table of round 136 (formula A); the shares are tied together by ONE number r (how much of the surprise is shared), measured every January on earlier evenings only.
Question: does the book's loss stay below the limit named for 95 (99) of 100 evenings on 95 (99) of 100 evenings?
python3 wind145.py practice | rehearse                   2010-19
R131_OPEN=1 R145_OPEN=1 python3 wind145.py exam          2020-26 with the check on 2023-26 -> exam145.json   (plan: PREREG.md)
Loss = what has to be paid at the end, in % of the money set aside (all positions the same size), before the money received."""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", "../r136", "../r144")]
from scipy.stats import norm
import learn136 as N, learn144 as L4, second136 as S2, facts136 as F
BINS, NB = S2.BINS, S2.NB; SIM = 4000; HZ = (5, 10, 21, 42); LO, HI_ = .05, .85
BOOKS = [("20 safest, puts at the line of 90", 20, "safe", 90, 20), ("10 drawn, puts 10% below", 10, "drawn", .10, 10), ("10 drawn, 5 puts and 5 calls 10% away", 10, "drawn", .10, 5), ("3 drawn, puts 10% below", 3, "drawn", .10, 3), ("10 wildest, puts 20% below", 10, "wild", .20, 10)]      # name, positions, which shares, distance, how many of them are puts


def cdfs(T, p, s):
    """every share's own table: chance to end below each bin edge (in expected swings)."""
    W = S2.hats(s); return sum(w[:, None] * sum(W[j][:, None] * T[a, j][None] for j in range(len(S2.LEVELS))) for a, w in enumerate((1 - p, p)))


def places(C, z):
    x = np.clip((z - BINS[0]) / .05, 0, NB - 1e-9); i = x.astype(int); f = x - i; n = np.arange(len(z)); return np.clip(C[n, i] * (1 - f) + C[n, i + 1] * f, 1e-4, 1 - 1e-4)


def ends(C, w, U):
    """end price / price tonight, from places U (draws x shares)."""
    e = np.arange(len(BINS)) * 1e-12; return np.column_stack([np.exp(np.interp(U[:, a], C[a] + e, BINS) * w[a]) for a in range(U.shape[1])])


def pay(E, K, put): return np.where(put, np.maximum(K - E, 0), np.maximum(E - K, 0)) / K


def run(D, B, years, seed=145, fixed=None):
    """-> {h: {book: rows of (year, loss that came, limit95, limit99, average; the same three with every share alone)}}, r used per year"""
    ev = np.unique(D.ti); row = np.searchsorted(ev, D.ti); yr = D.dates.year.values[ev]; per = D.dates.to_period("Q"); first = {q: int(np.argmax(per == q)) for q in per.unique()}; pe = per[ev]; Out, Rs = {}, {}
    for h in HZ:
        rng = np.random.default_rng(seed + h); s, p, R = B.sig[h], B.p[h], D.z[f"R{h}"].astype(float); ok = np.isfinite(s) & np.isfinite(R) & (R > -1) & D.busy; by = [np.flatnonzero(ok & (row == k)) for k in range(len(ev))]; lag = int(np.ceil(h / 5)) + 1; tab = {}; like = np.full(len(ev), np.nan); w = np.exp(s) * np.sqrt(h); z = np.log1p(np.where(ok, R, 0.)) / w; res = {b[0]: [] for b in BOOKS}; ru = {}
        for k in np.flatnonzero(pe >= pd.Period("2009Q1")):
            if len(by[k]) < 50: continue
            q = pe[k]; tab[q] = tab.get(q) if q in tab else B.table(h, first[q], 99, "busy"); j = by[k]; g = norm.ppf(places(cdfs(tab[q], p[j], s[j]), z[j])); like[k] = g.mean() ** 2 - g.var() / len(g)          # the shared part of the surprise, without the noise of an average
        for k in np.flatnonzero(np.isin(yr, list(years))):
            if len(by[k]) < 50: continue
            y = yr[k]
            if y not in ru: a = np.flatnonzero((yr < y) & (np.arange(len(ev)) < k - lag)); ru[y] = float(np.clip(np.nanmean(like[a]), LO, HI_)) if fixed is None else fixed
            r = ru[y]; ja = by[k]; o = np.argsort(s[ja])
            for nm, m, who, dist, nput in BOOKS:
                j = ja[o[:m]] if who == "safe" else ja[o[-m:]] if who == "wild" else rng.choice(ja, m, replace=False); C = cdfs(tab[pe[k]], p[j], s[j]); put = np.arange(m) < nput; K = np.array([np.exp(np.interp(.10, C[a] + np.arange(len(BINS)) * 1e-12, BINS) * w[j[a]]) for a in range(m)]) if dist == 90 else np.where(put, 1 - dist, 1 + dist)
                real = float(pay(1 + R[j], K, put).mean()); one = rng.standard_normal((SIM, 1)); own = rng.standard_normal((SIM, m)); q = []
                for rr in (r, 0.): L = pay(ends(C, w[j], norm.cdf(np.sqrt(rr) * one + np.sqrt(1 - rr) * own)), K, put).mean(1); q += list(np.quantile(L, [.95, .99])) + [float(L.mean())]
                res[nm].append([y, real] + q + [k])
        Out[h] = {n: np.array(v) for n, v in res.items()}; Rs[h] = ru
    return Out, Rs


def pinball(x, q, a): return np.where(x > q, a * (x - q), (1 - a) * (q - x))


def report(Out, Rs, win):
    import judge136 as J
    O = dict(r={h: {int(y): round(v, 3) for y, v in r.items()} for h, r in Rs.items()}, books={}); C95, C99, better, n_ = [], [], [], 0
    for h, B in Out.items():
        for nm, v in B.items():
            for k, (a, b) in win.items():
                x = v[(v[:, 0] >= a) & (v[:, 0] <= b)]; f = lambda c: round(100 * float((x[:, 1] > x[:, c] + 1e-12).mean()), 1); lw = pinball(x[:, 1], x[:, 2], .95) + 5 * pinball(x[:, 1], x[:, 3], .99); la = pinball(x[:, 1], x[:, 5], .95) + 5 * pinball(x[:, 1], x[:, 6], .99); t = J.nw(la - lw, 9)
                r = dict(n=len(x), came=round(100 * float(x[:, 1].mean()), 2), said=round(100 * float(x[:, 4].mean()), 2), lim95=round(100 * float(x[:, 2].mean()), 1), over95=f(2), lim99=round(100 * float(x[:, 3].mean()), 1), over99=f(3), alone95=f(5), alone99=f(6), worst=round(100 * float(x[:, 1].max()), 1), t=round(t, 1)); O["books"][f"{h}|{nm}|{k}"] = r
                print(f"{h:2d} sessions, {nm:38s} {k}: loss came {r['came']:.2f}% (said {r['said']:.2f}) | limit for 95: {r['lim95']:.1f}%, passed on {r['over95']:.1f} of 100 | for 99: {r['lim99']:.1f}%, passed {r['over99']:.1f} | each alone: {r['alone95']:.1f}, {r['alone99']:.1f} | worst {r['worst']:.1f}% | wind better t {r['t']}")
    return O


def practice():
    t0 = time.time(); D = N.Data(); assert D.dates[-1] <= pd.Timestamp("2019-12-31"); B = L4.formula(D, range(2007, 2020)); Out, Rs = run(D, B, range(2010, 2020)); O = report(Out, Rs, {"2010-19": (2010, 2019)}); json.dump(O, open(os.path.join(HERE, "practice145.json"), "w"), indent=1); v = O["books"].values(); print(f"average over the {len(v)} settings: limit for 95 passed on {np.mean([x['over95'] for x in v]):.1f}, for 99 on {np.mean([x['over99'] for x in v]):.1f} of 100; each alone {np.mean([x['alone95'] for x in v]):.1f} and {np.mean([x['alone99'] for x in v]):.1f}; r {O['r']} | {time.time()-t0:.0f} s")


def closes(D):
    """daily moves of every share, the same rows as the forecast's tables (no step over 60%)."""
    import panel131 as P
    dates, cols, M = P.load("c"); a = int(np.searchsorted(dates.values, D.dates.values[0])); C = np.asarray(M["c"][a:a + len(D.dates)]); assert (dates[a:a + len(D.dates)] == D.dates).all(); r = np.vstack([np.full((1, C.shape[1]), np.nan, "float32"), np.log(C[1:] / C[:-1])]); r[np.abs(r) > .6] = np.nan; return r


def crash(D, B, years, seed=1, floor=.03):
    """IF the average share moves by M until the last day: every share is pulled along (slope of its last 250 sessions, .6 to 2.5) and keeps its own noise (the part of its swing that is not shared).
    What the sold puts (falls) or calls (rises) then cost on average, against what they cost. Only evenings on which the average share really moved 3% or more. -> table"""
    r = closes(D); rng = np.random.default_rng(seed); rows = []
    for h in HZ:
        R, s = D.z[f"R{h}"].astype(float), B.sig[h]; ok = np.isfinite(R) & (R > -1) & np.isfinite(s) & D.busy & np.isin(D.year, list(years))
        for t in np.unique(D.ti[ok]):
            j = np.flatnonzero(ok & (D.ti == t)); si = D.z["si"][j]
            if len(j) < 100: continue
            real = np.log1p(R[j]); mv = float(real.mean())
            if abs(np.expm1(mv)) < floor: continue
            W = r[t - 249:t + 1][:, si]; av = np.nanmean(W, 1); m = av - av.mean(); b = np.nansum((W - np.nanmean(W, 0)) * m[:, None], 0) / (m * m).sum(); own = np.sqrt(np.nanvar(W - b * av[:, None], 0) / np.maximum(np.nanvar(W, 0), 1e-12)); b = np.clip(b, .6, 2.5); z = own * np.exp(s[j]) * np.sqrt(h); a = b * mv; draw = [rng.choice(len(j), 10, replace=False) for _ in range(20)]
            for x in (.05, .10):
                g = -1 if mv < 0 else 1; K = 1 + g * x; d = (np.log(K) - a) / z; up = np.exp(a + z * z / 2)
                if g < 0: L = np.maximum(K - np.exp(real), 0) / K; S_ = (K * norm.cdf(d) - up * norm.cdf(d - z)) / K; C_ = max(K - np.exp(mv), 0) / K
                else: L = np.maximum(np.exp(real) - K, 0) / K; S_ = (up * norm.cdf(z - d) - K * norm.cdf(-d)) / K; C_ = max(np.exp(mv) - K, 0) / K
                bk = lambda v: np.array([v[q].mean() for q in draw]); rows.append((h, x, int(D.year[j[0]]), 100 * np.expm1(mv), 100 * L.mean(), 100 * S_.mean(), 100 * C_, 100 * np.abs(bk(S_) - bk(L)).mean(), 100 * np.abs(C_ - bk(L)).mean()))
    return pd.DataFrame(rows, columns="h x year move came said like miss misslike".split())


def crash_say(T, win):
    O = {}
    for k, (a, b) in win.items():
        t = T[(T.year >= a) & (T.year <= b)]
        for nm, lo, hi in (("fall over 10%", -99, -10), ("fall 5 to 10%", -10, -5), ("fall 3 to 5%", -5, -3), ("rise 3 to 5%", 3, 5), ("rise 5 to 10%", 5, 10), ("rise over 10%", 10, 999)):
            q = t[(t.move > lo) & (t.move <= hi)] if lo < 0 else t[(t.move >= lo) & (t.move < hi)]
            if len(q) < 8: continue
            u = q.groupby(["h", "x"])[["came", "said", "like", "miss", "misslike"]].mean().mean(); O[f"{k}|{nm}"] = v = dict(n=int(len(q) // 2), came=round(u.came, 2), said=round(u.said, 2), like=round(u.like, 2), ratio=round(u.said / u.came, 2), miss=round(u.miss, 2), misslike=round(u.misslike, 2)); print(f"  if the average share moves: {nm:14s} {k} ({v['n']} cases): said {v['said']:.2f}, came {v['came']:.2f} of 100 (every share like the average: {v['like']:.2f}); a book of 10 misses by {v['miss']:.2f} (like the average {v['misslike']:.2f})")
    return O


def lines(O, C, late="2023-26", big="2020-26"):
    v = {k: [x for n, x in O["books"].items() if n.endswith("|" + k)] for k in (big, late)}; av = lambda k, f: float(np.mean([x[f] for x in v[k]])); pe = lambda k: float(np.mean([x["t"] for x in v[k]])); L = {}
    L["1 the limit for 95 is passed on 2 to 8 of 100 evenings, the limit for 99 on at most 3 (average of the 20 settings, both windows)"] = all(2 <= av(k, "over95") <= 8 and av(k, "over99") <= 3 for k in v)
    L["2 no kind of book passes its limit for 95 on more than 12 of 100 evenings (average of the four times, 2020-26)"] = all(np.mean([x["over95"] for n, x in O["books"].items() if n.endswith("|" + big) and f"|{b[0]}|" in n]) <= 12 for b in BOOKS)
    L["3 the common wind beats 'every share alone' (smaller penalty on average, 2020-26)"] = O["gain"][big] > 0
    f = lambda k, n: C.get(f"{k}|{n}")
    L["4 crash buttons: said between 0.8 and 1.25 of what came, for falls of 5 to 10% and over 10%, 2020-26; and all falls of 5% or more in 2023-26"] = all(x is not None and .8 <= x["ratio"] <= 1.25 for x in (f(big, "fall 5 to 10%"), f(big, "fall over 10%"))) and all(.7 <= x["ratio"] <= 1.4 for x in (f(late, "fall 5 to 10%"), f(late, "fall over 10%")) if x)
    L["5 crash buttons miss a book of ten by less than 'every share like the average', 2020-26"] = all(x is None or x["miss"] < x["misslike"] for x in (f(big, "fall 5 to 10%"), f(big, "fall over 10%")))
    return {k: bool(x) for k, x in L.items()}


def gain_of(Out, win):
    """how much smaller the penalty (the usual one for limits, 95 and 99) is with the wind than with every share alone, % of the penalty alone"""
    G = {}
    for k, (a, b) in win.items():
        q = []
        for h, B in Out.items():
            for v in B.values(): x = v[(v[:, 0] >= a) & (v[:, 0] <= b)]; w = pinball(x[:, 1], x[:, 2], .95).mean() + 5 * pinball(x[:, 1], x[:, 3], .99).mean(); l = pinball(x[:, 1], x[:, 5], .95).mean() + 5 * pinball(x[:, 1], x[:, 6], .99).mean(); q.append(100 * (l - w) / l)
        G[k] = round(float(np.mean(q)), 2)
    return G


def all_of(D, B, years, win, name):
    t0 = time.time(); Out, Rs = run(D, B, years); O = report(Out, Rs, win); O["gain"] = gain_of(Out, win); print("  penalty of the limits smaller than with every share alone, %:", O["gain"]); C = crash_say(crash(D, B, years), win); O["crash"] = C; ev = np.unique(D.ti); storm = {}
    for h, bk in Out.items():
        for nm, v in bk.items():
            d = D.dates[ev[v[:, -1].astype(int)]]; g = np.asarray((d >= "2020-01-20") & (d <= "2020-03-31"))
            if g.any(): x = v[g]; i = int(np.argmax(x[:, 1])); storm[f"{h}|{nm}"] = [str(d[g][i])[:10]] + [round(100 * float(q), 1) for q in (x[i, 1], x[i, 2], x[i, 3])] + [int((x[:, 1] > x[:, 2]).sum()), int(g.sum())]; print(f"  February and March 2020, {h} sessions, {nm}: worst evening {storm[f'{h}|{nm}'][0]}, lost {100*x[i,1]:.1f}% (limit for 95: {100*x[i,2]:.1f}%, for 99: {100*x[i,3]:.1f}%); passed the first limit on {storm[f'{h}|{nm}'][4]} of {int(g.sum())} evenings")
    O["storm"] = storm; k = list(win); O["lines"] = lines(O, C, k[-1], k[0]); print("\n".join(f"  {'HOLDS' if v else 'FAILS'} {n}" for n, v in O["lines"].items())); json.dump(O, open(os.path.join(HERE, name), "w"), indent=1); print(f"{time.time()-t0:.0f} s"); return O


def rehearse():
    """the same lines on practice years, played as if they were the exam"""
    D = N.Data(); assert D.dates[-1] <= pd.Timestamp("2019-12-31"); B = L4.formula(D, range(2007, 2020)); all_of(D, B, range(2010, 2020), {"2010-19": (2010, 2019), "2015-19": (2015, 2019)}, "rehearsal145.json")


def exam():
    assert os.environ.get("R131_OPEN") == "1" and os.environ.get("R145_OPEN") == "1", "the exam years open only with R131_OPEN=1 R145_OPEN=1, after the plan is pushed"
    D = N.Data(); B = L4.formula(D, range(2007, 2027)); all_of(D, B, range(2020, 2027), {"2020-26": (2020, 2026), "2023-26": (2023, 2026)}, "exam145.json")


if __name__ == "__main__": dict(practice=practice, rehearse=rehearse, exam=exam)[sys.argv[1]]()
