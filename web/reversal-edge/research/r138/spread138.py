"""Round 138, strategy C: insurance on the whole market with a floor under the loss, at real option prices. Plan: PREREG.md (one version, for information).
Every second week, on the last evening with quotes: sell the put nearest 5% below the price, buy the put nearest 5 points lower, same end in about 30 days; filled at the bid and ask of the next evening with quotes, held to the end.
Quotes: DoltHub, post-no-preference/options, licence CC BY-SA 4.0 (chain137.py of round 137). Closes as traded: post-no-preference/stocks.
python3 spread138.py rehearsal            -> 2019 only: does the machine work?
R138_OPEN=1 python3 spread138.py exam     -> 2020-26 -> spread138.json"""
from fear138 import *; [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", "../r136", "../r137")]
import chain137 as Q
from concurrent.futures import ProcessPoolExecutor
BROAD = ("SPY", "DIA", "MDY"); INDUSTRY = ("XLF", "XLE", "XLK", "XLV", "XLU", "XLI", "XLB", "XLP", "XLY", "XLC", "XLRE", "KRE", "XBI", "XOP", "XRT", "XHB", "XME"); FEE_ = .65 / 100; RISK = .05
DAYS = json.load(open(f"{Q.OUT}/days.json"))


def noon(st): v = DAYS[st]; return v["err"] > .0065 and min(x[1] for x in v["others"]) < 2 * v["err"]      # quoted during the day (see round 137)


def evenings():
    """session -> stamp; of two stamps of one session the one taken in the evening, else the later."""
    O = {}
    for st in sorted(DAYS):
        d = DAYS[st]["day"]
        if d not in O or noon(O[d]) or not noon(st): O[d] = st
    return dict(sorted(O.items()))


def puts(st):
    """puts and the price the quotes point to, of the 20 funds."""
    q = Q.quotes(st); q = q[q.sym.isin(BROAD + INDUSTRY) & (q.ask > 0) & (q.ask >= q.bid)]; return q[q.put], q


def fill(z, s, k1, k2, end):
    """the pair a person would trade on a later evening: the chosen one, or, when the source does not quote it that evening, the nearest it quotes: end at most 7 days away (the same first), strikes at most 3% away, both with the same end (as in round 137)."""
    g = z[z.sym == s]; e = np.abs((pd.to_datetime(g.exp) - pd.Timestamp(end)).dt.days)
    for x in sorted(set(e[e <= 7])):
        for ex in sorted(g.exp[e == x].unique(), reverse=True):
            f = g[g.exp == ex]; u = f[(f.bid > 0) & (np.abs(f.k / k1 - 1) <= .03 + 1e-9)]; v = f[np.abs(f.k / k2 - 1) <= .03 + 1e-9]
            if len(u) and len(v):
                u, v = u.iloc[int(np.argmin(np.abs(u.k.values - k1).round(6)))], v.iloc[int(np.argmin(np.abs(v.k.values - k2).round(6)))]
                if u.k > v.k: return dict(end=ex, k1=float(u.k), k2=float(v.k), q=(float(u.bid), float(u.ask), float(v.bid), float(v.ask)), same=bool(ex == end and u.k == k1 and v.k == k2))
    return None


def one(a):
    """one evening of choice: per fund the two puts, and what they (or the nearest quoted pair) cost on the next evenings with quotes."""
    day, st, nxt = a; p, q = puts(st); S = Q.implied(q, day); later = [(d, puts(s)[0]) for d, s in nxt]; L = []
    for s in BROAD + INDUSTRY:
        g = p[(p.sym == s) & (p.bid > 0)]
        if s not in S.index or not len(g): continue
        S0 = float(S[s]); e = (pd.to_datetime(g.exp) - pd.Timestamp(day)).dt.days; g = g.assign(days=e)[(e >= 20) & (e <= 45)]; best = None
        for x in sorted(g.days.unique(), key=lambda v: (abs(v - 30), v)):
            f = g[g.days == x]; k1 = f[(f.k >= .93 * S0) & (f.k <= .97 * S0)]
            if not len(k1): continue
            up = k1.iloc[int(np.argmin(np.abs(k1.k.values / S0 - .95).round(6)))]; k2 = p[(p.sym == s) & (p.exp == up.exp) & (p.k <= up.k - .03 * S0) & (p.k >= up.k - .08 * S0)]
            if not len(k2): continue
            lo = k2.iloc[int(np.argmin(np.abs(k2.k.values - (up.k - .05 * S0)).round(6)))]; best = (up, lo, int(x)); break
        if best is None: continue
        up, lo, x = best; r = dict(day=day, fund=s, S=round(S0, 2), end=up.exp, days=x, k1=float(up.k), k2=float(lo.k), seen=round(float(up.bid - lo.ask), 3), fills=[])
        r["fills"] = [fill(z, s, r["k1"], r["k2"], r["end"]) for _, z in later]
        L.append(r)
    return L


def result(r, close, splits, kind="main"):
    """the result of one trade for each 100 at risk (naked: for each 100 set aside). None = no trade."""
    f = r["fills"][1 if kind == "late" else 0] if len(r["fills"]) > (kind == "late") else None
    if f is None or pd.Timestamp(f["end"]) > close.index[-1] or any(pd.Timestamp(r["day"]) < d <= pd.Timestamp(f["end"]) for d, _ in splits.get(r["fund"], [])): return None
    b1, a1, b2, a2 = f["q"]; k1, k2 = f["k1"], f["k2"]; fee = FEE_ * (1 if kind == "naked" else 2) * (2 if kind == "dear" else 1); credit = b1 if kind == "naked" else b1 - a2
    if kind == "dear": credit = b1 - (a1 - b1) / 2 - (a2 + (a2 - b2) / 2)
    if credit <= fee: return None
    ST = float(close[r["fund"]][:f["end"]].iloc[-1]); loss = max(0., k1 - ST) - (0. if kind == "naked" else max(0., k2 - ST)); risk = (k1 if kind == "naked" else k1 - k2) - credit + fee; return 100 * (credit - loss - fee) / risk


def table(T, close, splits, on, funds, a, b, kind="main", state=None):
    """average over the funds of one evening, then over the evenings."""
    rows = {}
    for r in T:
        if r["fund"] in funds and a <= r["day"] <= b and (state is None or bool(on.get(r["day"], 0)) == state):
            x = result(r, close, splits, kind)
            if x is not None: rows.setdefault(r["day"], []).append(x)
    m = pd.Series({d: float(np.mean(v)) for d, v in rows.items()}).sort_index(); al = [x for v in rows.values() for x in v]
    if len(m) < 3: return dict(evenings=len(m), trades=len(al))
    E = np.cumprod(1 + RISK * m.values / 100); e = np.r_[1., E]; return dict(evenings=len(m), trades=len(al), mean=round(float(m.mean()), 2), t=round(nw(m.values, 3), 1), won=round(100 * float(np.mean(np.array(al) > 0))), worst=round(float(m.min()), 1), account=round(100 * float(E[-1] - 1), 1), fall=round(100 * float((1 - e / np.maximum.accumulate(e)).max()), 1))


if __name__ == "__main__":
    mode = sys.argv[1]; assert (mode == "rehearsal") != OPEN; import world137 as WO; ev = evenings(); D = dials(); on = wish(D, "A10"); on = {str(d)[:10]: v for d, v in on.items()}; last = "2019-12-31" if mode == "rehearsal" else "2100"
    close = Q.raw()["close"][list(BROAD + INDUSTRY)][:last]; splits = {k: [(pd.Timestamp(d), f) for d, f in v] for k, v in WO.splits().items() if k in BROAD + INDUSTRY}; S = [d for d in ev if d <= last]; block = {}
    for d in S: block[(pd.Timestamp(d) - pd.Timestamp("2019-01-07")).days // 14] = d
    jobs = []
    for d in block.values(): i = S.index(d); n = [x for x in S[i + 1:i + 3]]; n = n if n and (pd.Timestamp(n[0]) - pd.Timestamp(d)).days <= 8 else []; jobs.append((d, ev[d], [(x, ev[x]) for x in n]))
    with ProcessPoolExecutor(4) as ex: T = [r for L in ex.map(one, jobs, chunksize=4) for r in L]
    print(len(jobs), "evenings of choice;", len(T), "pairs of puts found;", sum(result(r, close, splits) is not None for r in T), "trades;", sum(bool(r["fills"] and r["fills"][0] and r["fills"][0]["same"]) for r in T), "with the very pair that was chosen; splits in the time:", {k: [(str(d)[:10], f) for d, f in v] for k, v in splits.items() if v})
    W_ = {"2019": ("2019-01-01", "2019-12-31")} if mode == "rehearsal" else {"2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31")}; O = {}
    for nm, funds, kind, state in (("C: broad funds, dials on", BROAD, "main", True), ("dials off", BROAD, "main", False), ("always", BROAD, "main", None), ("dials on, without the bought put", BROAD, "naked", True), ("always, without the bought put", BROAD, "naked", None), ("dials on, one evening late", BROAD, "late", True), ("dials on, double cost", BROAD, "dear", True), ("always, one evening late", BROAD, "late", None), ("always, double cost", BROAD, "dear", None), ("17 industry funds, dials on", INDUSTRY, "main", True), ("17 industry funds, always", INDUSTRY, "main", None)):
        O[nm] = {w: table(T, close, splits, on, funds, *x, kind, state) for w, x in W_.items()}; print(f"{nm:36s}", O[nm])
    if mode == "rehearsal":
        for r in [r for r in T if r["fund"] == "SPY"][:4]: print(r, "->", result(r, close, splits), "S&P fund at the end", float(close.SPY[:r["end"]].iloc[-1]))
    else: O["years"] = {y: {s: table(T, close, splits, on, BROAD, f"{y}-01-01", f"{y}-12-31", "main", q) for s, q in (("on", True), ("always", None))} for y in range(2020, 2027)}; json.dump(O, open(f"{HERE}/spread138.json", "w"), indent=1); print(json.dumps(O["years"]))
