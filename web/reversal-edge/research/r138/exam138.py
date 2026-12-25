"""Round 138: the exam of strategy A (A10, the insurance seller, 20% of the account) and strategy B (B2, the steered market). Plan and frozen settings: PREREG.md.
python3 exam138.py rehearsal              -> the same machine on practice years (A: SVXY 2012-2019, B: countries 2006-2019), to see that it works
R138_OPEN=1 python3 exam138.py exam       -> opens 2020-26, once -> exam138.json"""
import sys; from fear138 import *; from steer138 import share, run, market, against
PICK, W, B_PICK = "A10", .20, "B2"
LAND = {"^GDAXI": "Germany", "^FCHI": "France", "^FTSE": "Britain", "^N225": "Japan", "^HSI": "Hong Kong", "^AXJO": "Australia", "^GSPTSE": "Canada", "^SSMI": "Switzerland", "^AEX": "Netherlands", "^IBEX": "Spain", "^BSESN": "India", "^KS11": "Korea", "^TWII": "Taiwan", "^BVSP": "Brazil", "^MXX": "Mexico", "^JKSE": "Indonesia", "^STI": "Singapore", "^KLSE": "Malaysia", "^OMX": "Sweden", "^TA125.TA": "Israel", "^BFX": "Belgium", "^ATX": "Austria", "FTSEMIB.MI": "Italy"}
f3 = lambda x: round(float(x), 3)


# ---- strategy A: decided on the evening, done at the next opening price
def fund(s): d = rd(s); return d.o, d.c


def made(o, c, times, cash, own=0., fee=0., rest=0.):
    """opening and closing prices of a made-up fund with `times` the daily gain of (o, c): gain = times x (gain - own part) + rest x bills - fee. Used only for the rehearsal and one neighbour, never for the exam's main result."""
    i = cash.reindex(c.index).fillna(0); p = c.shift(1); gc, go = c / p - 1, o / p - 1; add = rest * i - fee / 252; g1, g0 = times * (gc - own * i) + add, times * go; F = (1 + g1.fillna(0)).cumprod(); return F.shift(1).fillna(1.) * (1 + g0.fillna(0)), F


def desk(k, o, c, cash, w=W, cost=.004, idle=True, band=CUT, late=0):
    """an account in money. Evening t: if the wanted share (w x k) is 0 sell all; if nothing is held or the held share is a quarter or more off, order the number of pieces that makes it right at tonight's price. Done at the next opening price. late = further sessions of delay."""
    k = k.shift(late).reindex(c.index).fillna(0).values; o, c, i = o.values, c.values, cash.reindex(c.index).fillna(0).values if idle else np.zeros(len(c)); n = len(k); E = np.ones(n); X = np.zeros(n); U, M, order = 0., 1., None; T = []
    for t in range(n):
        M *= 1 + i[t]
        if order is not None and np.isfinite(o[t]): M -= (order - U) * o[t] + abs(order - U) * o[t] * cost / 2; T.append((t, order - U, o[t])); U = order; order = None
        E[t] = M + U * c[t]; X[t] = U * c[t] / E[t]; g = w * k[t]
        if g == 0 and U: order = 0.
        elif g > 0 and (not U or abs(g - X[t]) >= band * g): order = g * E[t] / c[t]
    E = pd.Series(E, cash.index[-n:] if len(cash) == n else None); return E, X, T


def account_a(k, o, c, cash, a, **q):
    """runs from the last session before a. -> daily gains, held share, trades"""
    s = c.index[c.index.searchsorted(pd.Timestamp(a)) - 1]; o, c, i = o[s:], c[s:], cash.reindex(c[s:].index).fillna(0); i.iloc[0] = 0; E, X, T = desk(k[:c.index[-1]], o, c, i, **q); E.index = c.index; return E.pct_change().fillna(0), pd.Series(X, c.index), T


def same_fall(R, cash, sp, a, b):
    """the S&P 500 mixed with bills so that its worst fall is that of R in the window: its share and result."""
    goal = judge(R, cash, a, b)["fall"]; g, i = sp[a:b], cash.reindex(sp.index).fillna(0)[a:b]; lo, hi = 0., 1.
    for _ in range(22):
        s = (lo + hi) / 2; r, *_ = account(pd.Series(s, g.index), g, i); e = np.r_[1., (1 + r).cumprod().values]; lo, hi = (s, hi) if 100 * float((1 - e / np.maximum.accumulate(e)).max()) < goal else (lo, s)
    r, *_ = account(pd.Series(lo, g.index), g, i); return dict(share=round(100 * lo, 1)) | judge(r, i, a, b)


def exam_a(D, o, c, windows, extra=None, seed=138, copies=1000):
    first = min(a for a, _ in windows.values()); idx = c.index; cash = bills(idx); sp = market(D.sp, rd("_SP500TR").c); K = {v: wish(D, v) for v in VERS if v != "A6"}; O = {}; go = lambda k, **q: account_a(k, o, c, cash, first, **q); J = lambda R: {n: judge(R, cash, *x) for n, x in windows.items()}
    R, X, T = go(K[PICK]); O["main"] = J(R); O["trades"] = len(T); O["round trips a year"] = round(len(T) / 2 / (len(R) / 252), 1); O["in"] = round(100 * float((X > 0).mean())); O["years"] = {int(y): round(100 * float((1 + g).prod() - 1), 2) for y, g in R[first:].groupby(R[first:].index.year)}; O["years above bills"] = {int(y): round(100 * float((1 + g).prod() - (1 + cash[g.index]).prod()), 2) for y, g in R[first:].groupby(R[first:].index.year)}
    A0, _, _ = go(K["A0"]); O["always"] = J(A0); O["market of the same fall"] = {n: same_fall(R, cash, sp, *x) for n, x in windows.items()}; O["S&P 500"] = {n: judge(sp, cash, *x) for n, x in windows.items()}
    k = K[PICK].reindex(idx).fillna(0)[R.index[0]:].values; n = len(k); rng = np.random.default_rng(seed); a0, b0 = list(windows.values())[0]; mine = O["main"][list(windows)[0]]["growth"]; G = []
    for s in rng.integers(63, n - 63, copies): r, _, _ = go(pd.Series(np.roll(k, s), R.index)); G.append(judge(r, cash, a0, b0)["growth"])
    O["luck"] = dict(copies=copies, beaten=round(100 * float(np.mean(np.array(G) < mine)), 1), middle=round(float(np.median(G)), 2), best=round(float(np.max(G)), 2))
    O["stress"] = {m: J(go(K[PICK], **q)[0]) for m, q in {"a session late": dict(late=1), "0.8% costs": dict(cost=.008), "waiting money earns nothing": dict(idle=False)}.items()}
    zero = cash * 0; O["stress"]["waiting money earns nothing"] = {n: judge(go(K[PICK], idle=False)[0], zero, *x) for n, x in windows.items()}; O["stress"]["all three"] = {n: judge(go(K[PICK], idle=False, late=1, cost=.008)[0], zero, *x) for n, x in windows.items()}
    N = {"time lines 0.90 and 0.95": wish(D, PICK, two=(.90, .95)), "time lines 1.00 and 1.05": wish(D, PICK, two=(1.00, 1.05)), "middle of the VIX x 0.9": wish(D, PICK, lm=.9), "middle of the VIX x 1.1": wish(D, PICK, lm=1.1)}; O["neighbours"] = {m: J(go(k)[0]) for m, k in N.items()}
    for m, (oo, cc, w) in (extra or {}).items(): r, _, _ = account_a(K[PICK], oo, cc, bills(cc.index), max(first, str(cc.index[1])[:10]), w=w); O["neighbours"][m] = {n: judge(r, bills(cc.index), *x) for n, x in windows.items()}
    O["versions"] = {v: J(go(K[v])[0]) for v in K}; O["versions, whole account"] = {v: J(go(K[v], w=1.)[0]) for v in K}
    h = X.shift(1) > 0; z = pd.DataFrame(dict(y=(R - cash.reindex(R.index)), x=(sp.reindex(R.index) - cash.reindex(R.index))))[h.values][first:].dropna(); b1, b0_ = np.polyfit(z.x, z.y, 1); e = z.y - b1 * z.x; O["insurance part"] = dict(evenings=len(z), beta=f3(b1), left_a_year=round(100 * 252 * float(e.mean()) * len(z) / len(R[first:]), 2), t=round(nw(e.values), 1), all_a_year=round(100 * 252 * float(z.y.mean()) * len(z) / len(R[first:]), 2))
    return O, R, X, T


def lines_a(O, w1, w2):
    m, a, s, L = O["main"], O["always"], O["market of the same fall"], {}
    L["1 it earns"] = m[w1]["above"] > 0 and m[w1]["t"] >= 2 and m[w2]["above"] > 0
    L["2 the dials help"] = all(m[w]["fall"] < a[w]["fall"] and m[w]["ratio"] > a[w]["ratio"] for w in (w1, w2)) and O["luck"]["beaten"] >= 90
    L["3 better than the plain market"] = all(m[w]["growth"] > s[w]["growth"] for w in (w1, w2))
    L["4 the risk stays in its cage"] = m[w1]["fall"] <= 12.5 and m[w1]["night"] >= -10
    L["5 it survives"] = all(O["stress"][x][w]["above"] > 0 for x in O["stress"] for w in (w1, w2))
    L["6 neighbours"] = sum(v[w1]["above"] > 0 for v in O["neighbours"].values()) >= 5
    return {k: bool(v) for k, v in L.items()}


def show_a(O, w1, w2):
    p = lambda j: f"{j['growth']:+.2f} / {j['fall']}, above bills {j['above']:+.2f} (t {j['t']}), per point of fall {j['ratio']}, worst evening {j['night']}"
    print(f"A10 with {W:.0%}:"); [print(f"  {w}: {p(O['main'][w])} | always in: {p(O['always'][w])} | S&P 500 of the same fall ({O['market of the same fall'][w]['share']}%): {O['market of the same fall'][w]['growth']:+.2f} | S&P 500 whole: {O['S&P 500'][w]['growth']:+.1f} / {O['S&P 500'][w]['fall']}") for w in (w1, w2)]
    print("  in the fund", O["in"], "of 100 evenings,", O["round trips a year"], "round trips a year; years:", O["years"], "\n  above bills:", O["years above bills"], "\n  luck:", O["luck"], "\n  insurance part:", O["insurance part"])
    for t in ("stress", "neighbours", "versions", "versions, whole account"): print(" ", t); [print(f"    {m:32s} {w1}: {v[w1]['growth']:+.2f} / {v[w1]['fall']}, above {v[w1]['above']:+.2f} (t {v[w1]['t']}) | {w2}: {v[w2]['growth']:+.2f} / {v[w2]['fall']}, above {v[w2]['above']:+.2f} (t {v[w2]['t']})") for m, v in O[t].items()]


# ---- strategy B: 23 countries with the S&P 500's formula
def clean(c):
    """a close that jumps by more than 15% and is back within 5% of the close before on the next session is a misprint and dropped."""
    l = np.log(c.where(c > 0).dropna()); bad = (l.diff().abs() > .15) & ((l.shift(-1) - l.shift(1)).abs() < .05); return np.exp(l[~bad]), [str(d)[:10] for d in l.index[bad]]


def by_lines(c, L):
    """the forecast for another market with the S&P 500's line of each year."""
    X, _ = facts(c); out = pd.Series(np.nan, X.index)
    for y in sorted(set(X.index.year)):
        if y in L: b, v = L[y]; g = X.index.year == y; out[g] = 100 * np.sqrt(252 * np.exp(b[0] + X[g].values @ b[1:] + v / 2))
    return out


def exam_b(D, windows):
    _, L = forecast(D.sp); O = {"land": {}, "lines": {}}; tests = {"plain": {}, "a session late and 0.8% costs": dict(late=2, cost=.008)}
    for s, nm in LAND.items():
        c, bad = clean(rd(s.replace("^", "_")).c); f = by_lines(c, L); cash = bills(c.index); g = c.pct_change().fillna(0); k = share(c, f, B_PICK); O["land"][nm] = {t: {n: against(k, g, cash, *x, **q) for n, x in windows.items()} for t, q in tests.items()}; O["land"][nm]["misprints"] = bad
        act = (np.log(c).diff() ** 2).rolling(H).mean().shift(-H); z = pd.DataFrame(dict(f=np.log(f), a=np.log(np.sqrt(act))))[list(windows.values())[0][0]:].dropna(); O["land"][nm]["link"] = round(float(z.f.corr(z.a)), 2)
    cash, gain = bills(D.index), market(D.sp, rd("_SP500TR").c); k = share(D.sp, D.f, B_PICK); O["S&P 500"] = {n: against(k, gain, cash, *x) for n, x in windows.items()}
    c = rd("_GSPC").c[:"1949-12-31"]; f, _ = forecast(c, frozen=(L[2019][0], L[2019][1])); zero = pd.Series(0., c.index); g = c.pct_change().fillna(0); O["1928-49"] = {t: against(share(c, f, B_PICK), g, zero, "1930-01-01", "1949-12-31", **q) for t, q in tests.items()}
    for t in tests: O["sum"] = O.get("sum", {}) | {t: {n: dict(smaller_fall=int(sum(v[t][n]["less"] > 0 for v in O["land"].values())), of=len(O["land"]), more_growth=round(float(np.mean([v[t][n]["more"] for v in O["land"].values()])), 2), countries_with_more=int(sum(v[t][n]["more"] > 0 for v in O["land"].values())), less_fall=round(float(np.mean([v[t][n]["less"] for v in O["land"].values()])), 1)) for n in windows}}
    return O


def lines_b(O, w1, w2):
    q = lambda t: (O["sum"][t][w1]["smaller_fall"] >= .75 * O["sum"][t][w1]["of"] and O["1928-49"][t]["less"] > 0, O["sum"][t][w1]["more_growth"] >= 0 and O["sum"][t][w2]["more_growth"] >= 0); p, s = q("plain"), q("a session late and 0.8% costs"); return {"1 smaller falls": bool(p[0]), "2 growth not smaller": bool(p[1]), "3 both late and dear": bool(all(s))}


def show_b(O, w1, w2):
    print("B2:"); [print(f"  {nm:12s} link {v['link']:.2f} | " + " | ".join(f"{w}: {v['plain'][w]['steered']['growth']:+.1f} / {v['plain'][w]['steered']['fall']} vs constant {v['plain'][w]['share']}% {v['plain'][w]['constant']['growth']:+.1f} / {v['plain'][w]['constant']['fall']}" for w in (w1, w2)) + (f" | misprints {v['misprints']}" if v["misprints"] else "")) for nm, v in O["land"].items()]
    print("  sum:", json.dumps(O["sum"], default=float)); print("  S&P 500:", {w: (O["S&P 500"][w]["steered"]["growth"], O["S&P 500"][w]["steered"]["fall"], "constant", O["S&P 500"][w]["share"], O["S&P 500"][w]["constant"]["growth"], O["S&P 500"][w]["constant"]["fall"]) for w in (w1, w2)}); print("  1930-49:", {t: (v["steered"]["growth"], v["steered"]["fall"], "constant", v["share"], v["constant"]["growth"], v["constant"]["fall"]) for t, v in O["1928-49"].items()})


if __name__ == "__main__":
    mode = sys.argv[1]; D = dials(); o, c = fund("SVXY"); cash = bills(c.index)
    if mode == "rehearsal":
        assert not OPEN; g = c.pct_change(); cut = pd.Timestamp("2018-02-28"); old_o, old_c = made(o, c, .5, cash, rest=.5); new_o, new_c = o / o.shift(1), c / c.shift(1); half = pd.concat([(old_c / old_c.shift(1))[:cut - pd.Timedelta(days=1)], new_c[cut:]]).fillna(1.); fc = half.cumprod(); fo = fc.shift(1).fillna(1.) * pd.concat([(old_o / old_c.shift(1))[:cut - pd.Timedelta(days=1)], (o / c.shift(1))[cut:]]).fillna(1.); wa = {"2012-19": ("2012-01-03", "2019-12-31"), "2016-19": ("2016-01-01", "2019-12-31")}; wb = {"2006-19": ("2006-01-01", "2019-12-31"), "2013-19": ("2013-01-01", "2019-12-31")}
        vo, vc = fund("VIXM"); OA, R, X, T = exam_a(D, fo, fc, wa, {"middle-term fear futures": (*made(vo, vc, -.5, bills(vc.index), own=1., fee=.0095 + .5 * .0085, rest=1.), W)}, copies=100); show_a(OA, *wa); print(" lines (no meaning here):", lines_a(OA, *wa)); OB = exam_b(D, wb); show_b(OB, *wb); print(" lines (no meaning here):", lines_b(OB, *wb))
    else:
        assert OPEN and mode == "exam"; vo, vc = fund("VIXM"); so, sc = fund("SVIX"); x = pd.DataFrame(dict(f=c.pct_change(), i=rd("_SHORTVOL").c.reindex(c.index).pct_change(), v=rd("VIXY").c.reindex(c.index).pct_change()))["2020":].dropna(); print("check of the fund's record 2020-26: against the index", round(x.f.corr(x.i), 4), "slope", round(np.polyfit(x.i, x.f, 1)[0], 3), "| against VIXY", round(x.f.corr(x.v), 4), "slope", round(np.polyfit(x.v, x.f, 1)[0], 3), "| largest gap to -0.5 x VIXY", round(100 * float((x.f + .5 * x.v).abs().max()), 1), "% on", str((x.f + .5 * x.v).abs().idxmax())[:10], "| evenings without a price", len(D["2020":].index.difference(c.index)), "| open outside high and low", int(((rd("SVXY").o > rd("SVXY").h * 1.001) | (rd("SVXY").o < rd("SVXY").l * .999))["2020":].sum()))
        OA, R, X, T = exam_a(D, o, c, E_A, {"middle-term fear futures": (*made(vo, vc, -.5, bills(vc.index), own=1., fee=.0095 + .5 * .0085, rest=1.), W), "the newer full-size fund, half the share (since 2022)": (so, sc, W / 2)}); OB = exam_b(D, E_A); show_a(OA, *E_A); LA = lines_a(OA, *E_A); print("LINES A:", LA); show_b(OB, *E_A); LB = lines_b(OB, *E_A); print("LINES B:", LB)
        json.dump(dict(A=OA, B=OB, lines=dict(A=LA, B=LB), trades=[(str(R.index[t])[:10], round(u, 5), round(p, 3)) for t, u, p in T], daily={str(d)[:10]: [round(float(r), 6), round(float(h), 4)] for d, r, h in zip(R.index, R.values, X.values)}), open(f"{HERE}/exam138.json", "w"), indent=0, default=float)
