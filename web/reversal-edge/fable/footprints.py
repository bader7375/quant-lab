"""The volumes behind the page's VWAP picture, and the footprints of big money (round 151, part C; passed 6 of 6 lines on 2020-26).
Three equal votes, nothing learned:
  late    20-session VWAP over the plain average of the same days      low is good: few buyers sit at the month's high prices
  day     close against the VWAP since the biggest-money day of 250 sessions, in standard deviations      high is good: the buyers of that day are winning
  breaks  false breaks of the 20-session low in 60 sessions, weighted by the money of the day      few is good
Mark = mean of the three places among that evening's easily traded shares. It is a description with a small edge (+0.5 points in 20 sessions between a good fifth and the average share), not a trade.

python3 footprints.py fetch <price folder> [days]         daily bars of every Saudi share of the live list, three years (Yahoo); about a minute
python3 footprints.py make <price folder> <chart documents> <out folder>      -> vol.json (document lab/vol): shares traded of the chart shares, 380 sessions, and the votes of the last evening
RE_WORK=... python3 footprints.py check                   the same numbers as round 151's own program on the research table"""
import os, sys, json, glob, time, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); BARS, WEEKS = 380, 52; A = [chr(c) for c in range(35, 127) if c != 92][:90]; TOP, STEPS = 25., 8099


def code(v):
    """shares traded -> two characters on a log scale (steps of 0.3%); 0 = nothing traded"""
    n = np.clip(np.round(np.log1p(np.nan_to_num(np.maximum(v, 0))) / TOP * STEPS), 0, STEPS).astype(int); return "".join(A[i // 90] + A[i % 90] for i in n)


def table(folder, bars=None):
    """price files -> the same table as the pipeline's: prices with payouts taken out, money = that close x shares traded"""
    D = {}
    for f in sorted(glob.glob(os.path.join(folder, "*.SR.csv"))):
        x = pd.read_csv(f, index_col=0); x.index = pd.to_datetime(x.index); x = x[~x.index.duplicated(keep="last")]; x = x[(x.close > 0) & (x.adjclose > 0)]
        if bars: x = x.iloc[-bars:]
        if len(x): k = x.adjclose / x.close; D[os.path.basename(f).split(".")[0]] = pd.DataFrame(dict(O=x.open * k, H=x.high * k, L=x.low * k, C=x.adjclose, V=x.volume))
    ix = sorted(set().union(*[d.index for d in D.values()])); P = {k: pd.DataFrame({s: d[k] for s, d in D.items()}, index=ix) for k in "OHLCV"}; busy = P["C"].notna().sum(1) >= 20; P = {k: v[busy] for k, v in P.items()}; P["VAL"] = P["C"] * P["V"]
    P["elig"] = P["C"].notna() & (P["C"].notna().cumsum() >= 120) & (P["VAL"].rolling(60, min_periods=20).median() >= 3e6); return P


def votes(P, ts):
    """the three facts of every share at the closes ts (numbers of sessions); everything uses sessions up to t only"""
    H, L, C, VAL = (P[k] for k in ("H", "L", "C", "VAL")); h, l = H.where(H.notna(), C), L.where(L.notna(), C); T = (h + l + C) / 3; ok = T.notna() & (VAL > 0); q = (VAL / T).where(ok, 0.); n = ok.rolling(20, min_periods=1).sum(); vw = (q * T.fillna(0)).rolling(20, min_periods=1).sum() / q.rolling(20, min_periods=1).sum()
    late = (vw.where(n >= 16) / T.rolling(20, min_periods=16).mean() - 1).values; pc = C.ffill().shift(1); tr = np.fmax(h, pc) - np.fmin(l, pc); atr = tr.where(C.notna()).rolling(14, min_periods=7).mean().values
    lo = np.fmin(l, C); lo20 = lo.rolling(20, min_periods=12).min().shift(1); V = VAL.where(VAL > 0); w = V / V.rolling(60, min_periods=36).mean(); false_ = (lo < lo20) & (C > lo20); br = w.where(false_, 0.).rolling(60, min_periods=36).sum(); tv, qv, mv, cv, okv = T.values, q.values, VAL.where(ok).values, C.values, ok.values
    count = false_.rolling(60, min_periods=1).sum().values; day = np.full((len(ts), C.shape[1]), np.nan); since = np.full(day.shape, -1)
    for a, t in enumerate(ts):
        z = max(0, t - 249); m = np.where(np.isfinite(mv[z:t + 1]), mv[z:t + 1], -1.); at = z + len(m) - 1 - np.argmax(m[::-1], 0)
        for j in np.flatnonzero(np.isfinite(cv[t]) & (m.max(0) > 0)):
            s = slice(at[j], t + 1); g = okv[s, j]
            if g.sum() < 3: continue
            x, k = tv[s, j][g], qv[s, j][g]; c = (k * x).sum() / k.sum(); sd = max(np.sqrt(max((k * (x - c) ** 2).sum() / k.sum(), 0)), .5 * atr[t, j] if np.isfinite(atr[t, j]) else 0.)
            if sd > 1e-4 * c: day[a, j] = (cv[t, j] - c) / sd; since[a, j] = at[j]
    return dict(late=late[ts], day=day, breaks=br.values[ts], count=count[ts], since=since)


def place(x): r = pd.Series(x).rank().values; n = np.isfinite(x).sum(); return (r - .5) / max(n, 1) - .5


def mark(X, a, el):
    """-> places of the three votes (good = high) and the place of their mean among the evening's easily traded shares, 0 to 100"""
    e = np.flatnonzero(el); M = np.array([s * place(X[k][a, e]) for k, s in (("late", -1), ("day", 1), ("breaks", -1))]); known = np.isfinite(M).sum(0) >= 2; m = np.where(known, np.nan_to_num(M).mean(0), np.nan); return e, M, place(m)


def make(folder, charts, out):
    P = table(folder); D = P["C"].index; T = len(D); ts = np.arange(T - 1, max(T - 1 - 5 * WEEKS, 310), -5)[::-1]; X = votes(P, ts); el = P["elig"].values; cols = list(P["C"].columns); hist = np.full((len(ts), len(cols)), np.nan); keep = None
    for a, t in enumerate(ts): e, M, m = mark(X, a, el[t]); hist[a, e] = m; keep = (e, M, m)
    e, M, m = keep; pos = {cols[j]: i for i, j in enumerate(e)}; want = sorted(set().union(*[json.load(open(f))["stocks"] for f in glob.glob(os.path.join(charts, "c[0-9]*.json"))])); r = lambda x, k=3: None if not np.isfinite(x) else round(float(x), k); S = {}; b = max(0, T - BARS)
    for s in want:
        if s not in cols: continue
        j = cols.index(s); o = dict(v=code(P["V"].values[b:, j])); i = pos.get(s)
        if i is not None and np.isfinite(m[i]): o["f"] = [round(100 * float(m[i] + .5)), *[None if not np.isfinite(x) else round(100 * float(x + .5)) for x in M[:, i]], r(100 * X["late"][-1, j], 2), r(X["day"][-1, j], 2), int(X["count"][-1, j]), int(D[X["since"][-1, j]].strftime("%Y%m%d")) if X["since"][-1, j] >= 0 else None]
        o["w"] = "".join("-" if not np.isfinite(x) else str(min(int((x + .5) * 5), 4) + 1) for x in hist[:, j]); S[s] = o
    O = dict(v=1, last=int(D[-1].strftime("%Y%m%d")), made=time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), d=[int(x.strftime("%Y%m%d")) for x in D[b:]], week=[int(D[t].strftime("%Y%m%d")) for t in ts], shares=int(np.isfinite(m).sum()), stocks=S); s = json.dumps(O, separators=(",", ":")); open(os.path.join(out, "vol.json"), "w").write(s); print(f"vol.json: {len(s):,} bytes, {len(S)} of {len(want)} chart shares, {O['shares']} shares with a mark, last session {O['last']}, {len(O['d'])} sessions"); return O


def fetch(folder, days=1150):
    """Yahoo's daily bars; the list of shares is the one in the folder of the live price files (names only)"""
    from concurrent.futures import ThreadPoolExecutor
    sys.path.insert(0, os.path.join(HERE, "../research/edge26")); import yf
    os.makedirs(folder, exist_ok=True); syms = json.load(open(os.path.join(folder, "symbols.json"))); p1 = int(time.time()) - days * 86400
    def one(s):
        try: return s, yf.daily(s, folder, period1=p1)
        except Exception as e: return s, repr(e)[:80]
    with ThreadPoolExecutor(5) as ex: R = dict(ex.map(one, syms))
    bad = {k: v for k, v in R.items() if not isinstance(v, dict)}; last = pd.Series([v["last"] for v in R.values() if isinstance(v, dict)]).value_counts(); print(len(R) - len(bad), "of", len(syms), "read; last bars:", last.head(3).to_dict(), "| not read:", bad)


def check():
    import pickle, warnings; warnings.filterwarnings("ignore"); [sys.path.insert(0, os.path.join(HERE, "../research", p)) for p in ("r151", "r147", "tadawul")]
    import family151 as F, feet151 as FT
    S = pickle.load(open(os.path.join(os.environ["RE_WORK"], "r100_snapshot.pkl"), "rb")); C = S["PC"]; al = lambda x: x.reindex(index=C.index, columns=C.columns); k = 900; P = {a: al(S[b]).astype(float).iloc[-k:] for a, b in (("O", "O"), ("H", "H"), ("L", "L"), ("C", "PC"), ("V", "V"), ("VAL", "VAL"))}; el = (al(S["elig"]).fillna(False).astype(bool) & (P["VAL"].rolling(60, min_periods=20).median() >= 3e6)).iloc[-k:].values & P["C"].notna().values
    W = F.World(P["O"].values, P["H"].values, P["L"].values, P["C"].values, P["VAL"].fillna(0).values, el, P["C"].index, which=["m", "b"]); Q = FT.feet(W); ts = np.arange(k - 1, 400, -37)[::-1]; X = votes(P, ts); bad = 0
    for a, t in enumerate(ts):
        e, m, _, M = FT.evening(Q, None, el, t); e2, M2, m2 = mark(X, a, el[t]); d = [float(np.nanmax(np.abs(X[v][a, e] - Q[v][t, e]) / (1e-9 + np.nanmean(np.abs(Q[v][t, e]))))) for v in ("late", "day", "breaks")]; same = all((np.isfinite(X[v][a, e]) == np.isfinite(Q[v][t, e])).all() for v in ("late", "day", "breaks")) and all(np.isfinite(d)) and (np.isfinite(m) == np.isfinite(m2)).all() and np.nanmax(np.abs(FT.place(m) - m2)) < 1e-9 and max(d) < 1e-4; bad += not same
        if not same or a in (0, len(ts) - 1): print("ok " if same else "BAD", P["C"].index[t].date(), len(e), "shares, largest difference of a fact (late, day, breaks):", [f"{x:.1e}" for x in d])
    z = np.r_[0, 1, 37, 2_500, 1_870_982, 9e9]; c = code(z); back = np.array([np.expm1((A.index(c[2 * i]) * 90 + A.index(c[2 * i + 1])) / STEPS * TOP) for i in range(len(z))]); near = np.abs(back - z) <= .003 * z + .01; print("packing keeps every size within 0.3%:", bool(near.all())); bad += not near.all(); print("ALL GOOD" if not bad else f"{bad} BAD", len(ts), "evenings"); return bad


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["fetch"]: fetch(a[1], int(a[2]) if len(a) > 2 else 1150)
    elif a[:1] == ["make"]: make(*a[1:4])
    elif a[:1] == ["check"]: sys.exit(1 if check() else 0)
    else: print(__doc__)
