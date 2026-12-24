"""Round 112 tools: the two markets, the 16 things to weigh (all known at each close), and the way they are judged.
Nothing after 2019-12-31 is loaded unless R112_OPEN=1 is set (only the registered exam sets it).
python3 lib112.py build sa_old | sa | us      -> <root>/r112/facts_<market>[_open].pkl"""
import os, sys, glob, json, pickle, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.environ["RE_WORK"].rstrip("/"); TOP = os.path.dirname(WORK); ROOT = os.path.join(TOP, "r112")
for p in ("../../fable", "../r111", "../r109", "../r108", "../r107", "../r106", "../r104", "../r100", "../tadawul", "../strat26"): sys.path.insert(0, os.path.join(HERE, p))
OPEN = os.environ.get("R112_OPEN") == "1"; CUT = "2019-12-31"; END = "2026-12-23" if OPEN else CUT; END = min(END, os.environ.get("R112_END", END)); STORM = -1.18      # R112_END can only cut earlier (the truncation test)
FACTS = ["pays", "raised", "yield", "steady", "shares", "alike", "alike5", "model", "mom", "high", "family", "steadyprice", "nojump", "month", "quiet", "deep"]
GROUP = dict(money=["pays", "raised", "yield", "steady", "shares"], alike=["alike", "alike5"], strength=["model", "mom", "high", "family", "steadyprice", "nojump"], habit=["month", "quiet"])
day = lambda x: x.astype("datetime64[D]")


# ------------------------------------------------------------------ the two markets
def sectors(cols):
    cwd = os.getcwd()
    try: os.chdir(os.path.join(WORK, "r27")); from sectors import industry
    finally: os.chdir(cwd)
    return pd.Series({s: industry(str(s).split("~")[0]) for s in cols})


def dividends_sa():
    o = {}
    for f in sorted(glob.glob(os.path.join(WORK, "edge26/data/div/*.SR.csv"))):
        d = pd.read_csv(f, parse_dates=["date"]); d = d[(d.type == "div")]; d = d[pd.to_numeric(d.value, errors="coerce") > 0].sort_values("date"); d = d[d.date <= END]; o[os.path.basename(f)[:-7]] = (day(d.date.values), d.value.astype(float).values)
    return o


def saudi_old():
    """2002-2012 from the user's library, price only, with the library's walk-forward ranker (round 106)."""
    PN = pickle.load(open(f"{WORK}/r106/panel.pkl", "rb")); C = PN["C"].loc[:"2013-04-30"]; al = lambda x: x.reindex(index=C.index, columns=C.columns); R = pd.read_parquet(f"{WORK}/r106/rank_long.parquet"); el = al(PN["elig"]).fillna(False).astype(bool)
    return dict(C=C, O=al(PN["O"]), V=al(PN["V"]), PX=C, el=el, ms=el, model=al(R.pivot(index="date", columns="sym", values="pred")), sector=sectors(C.columns), div=None, shares=None, name="sa_old")


def saudi():
    """2010-2026: the frozen live panel, ranker C from 2013."""
    S = pickle.load(open(f"{WORK}/r100_snapshot.pkl", "rb")); C = S["C"].loc[:END]; k = len(C); al = lambda x: x.reindex(index=C.index, columns=C.columns); el = pd.DataFrame(S["EL"][:k], C.index, S["cols"]).reindex(columns=C.columns).fillna(False).astype(bool)
    return dict(C=C, O=al(S["O"]), V=al(S["V"]), PX=al(S["PC"]), el=el, ms=al(S["elig"]).fillna(False).astype(bool), model=al(S["PCT"]), sector=sectors(C.columns), div=dividends_sa(), shares="sa", loss=S["LOSS"][:k], pm=S["pm"].reindex(C.index), name="sa")


def _us(a):
    import world111 as W1
    s, f = a; d = W1.read((s, f))[1].loc["1986-01-01":END]
    if len(d) < 60: return None
    k, _ = W1.CL.fix(d); _, b = W1.ST2.jumps(d.close * k, clean=True); return s, pd.DataFrame(dict(o=d.open * k, c=d.close * k, v=d.volume, val=d.volume * d.close, px=d.close, k=k)).astype("float64"), b


def us(top=200, minage=250, wait=250):
    """the complete US list (round 111): each evening's 200 most traded shares, the money lines of rounds 108-111 ($1m a day before June 2003, $20m after)."""
    import world111 as W1
    from concurrent.futures import ProcessPoolExecutor
    k0 = set(json.load(open(W1.KEEP))); a, b = W1.files(); F = [(s, f) for s, f in sorted({**a, **b}.items()) if s in k0]
    with ProcessPoolExecutor(4) as ex: R = [x for x in ex.map(_us, F, chunksize=16) if x]
    idx = next(d for s, d, _ in R if s == "IBM").index; al = lambda q: pd.DataFrame({s: d[q] for s, d, _ in R}).reindex(idx); C, O, V, X, PX, K = (al(q) for q in ("c", "o", "v", "val", "px", "k")); O = O.where((O > 0) & ((O / C - 1).abs() < .6), C)
    med = X.fillna(0).rolling(60, min_periods=40).median(); line = np.where(idx < pd.Timestamp("2003-06-01"), 1e6, 20e6)[:, None]; big = pd.DataFrame({s: x for s, _, x in R}).reindex(idx, fill_value=False).fillna(False).astype(float).rolling(wait, min_periods=1).max() > 0
    el = C.notna() & (C.notna().cumsum() >= minage) & (med.values >= line) & (V > 0) & ~big; el = el & (med.where(el).rank(axis=1, ascending=False) <= top); sec = json.load(open(os.path.join(TOP, "r107", "list111.json"))); div = {}
    for s in C.columns:                                          # cash dividends out of Yahoo's own dividend-adjusted close: the day the factor steps up
        k = K[s].dropna(); p = PX[s].reindex(k.index); q = 1 - (k.shift(1) / k); j = np.flatnonzero((q > 3e-5) & (q < .5)); div[s] = (day(k.index.values[j]), (p.shift(1) * q).values[j])
    return dict(C=C, O=O, V=V, PX=PX, el=el, ms=el, model=None, sector=pd.Series({s: (sec.get(s) or {}).get("sector") or "?" for s in C.columns}), div=div, shares="us", name="us")


# ------------------------------------------------------------------ the 16 things, before they become places
def z_of(r, k, sd): return r.rolling(k, min_periods=max(1, int(.8 * k))).sum() / (sd.shift(k) * np.sqrt(k))


def money_facts(M, T):
    """pays, raised, yield, steady: from ex-dates up to and including each day."""
    t = day(M["C"].index.values); N = M["C"].shape[1]; o = {k: np.full((T, N), np.nan, "float32") for k in ("pays", "raised", "yield", "steady")}; D = lambda n: np.timedelta64(n, "D"); px = M["PX"].values; first = {s: M["C"][s].first_valid_index() for s in M["C"].columns}; start = np.datetime64("2010-03-03") if M["name"] == "sa" else t[0]
    for j, s in enumerate(M["C"].columns):
        x, a = M["div"].get(str(s), (np.array([], "datetime64[D]"), np.array([]))); f0 = first[s]
        if f0 is None: continue
        born = max(np.datetime64(f0, "D"), start); n = lambda q: np.searchsorted(x, q, side="right"); have = n(t) - n(t - D(400)); known = t >= born + D(400); o["pays"][known, j] = (have > 0)[known]
        st = np.zeros(len(x), int)
        for i in range(len(x)):
            w = np.flatnonzero(np.abs((x[i] - x[:i]).astype(int) - 365) <= 45)
            if len(w): m = w[np.argmin(np.abs((x[i] - x[w]).astype(int) - 365))]; g = a[i] / a[m] - 1; st[i] = 1 if g > .02 else -1 if g < -.02 else 0
            elif not ((x[i] - x[:i]).astype(int) <= 410).any(): st[i] = 1
        li = n(t) - 1; ok = li >= 0; age = np.where(ok, (t - x[np.maximum(li, 0)]).astype(int), 99999) if len(x) else np.full(T, 99999); v = np.where(age <= 400, st[np.maximum(li, 0)] if len(x) else 0, np.where(age <= 800, -1, 0)); o["raised"][known, j] = v[known]
        cs = np.concatenate([[0.], np.cumsum(a)]); y = np.zeros(T)
        if len(x): lo = np.maximum(n(t - D(400)), n(x[np.maximum(li, 0)] - D(330))); y = np.where(have > 0, cs[np.maximum(li, 0) + 1] - cs[np.minimum(lo, np.maximum(li, 0) + 1)], 0.)
        with np.errstate(all="ignore"): y = np.minimum(y / px[:, j], .15)
        o["yield"][known, j] = y[known]; q = (have > 0) & (n(t - D(365)) - n(t - D(765)) > 0) & (n(t - D(730)) - n(t - D(1130)) > 0); k3 = t >= born + D(1130); o["steady"][k3, j] = q[k3]
    return o


def share_facts(M, T):
    """1 = no new shares in the last 12 months (3% line, splits and bonus shares taken out), 0 = it printed new ones, nan = unknown."""
    t = M["C"].index; o = np.full((T, M["C"].shape[1]), np.nan, "float32"); G = np.full_like(o, np.nan); M["count"] = K = np.full((T, M["C"].shape[1]), np.nan)
    for j, s in enumerate(M["C"].columns):
        f = os.path.join(ROOT, "shares", M["shares"], f"{s}.json")
        if not os.path.exists(f): continue
        q = json.load(open(f)); sh = q["shares"]
        if not sh: continue
        g = pd.Series([v for _, v in sh], pd.to_datetime([d for d, _ in sh])).loc[lambda q: q.index <= END].groupby(level=0); x = g.median()[g.max() <= 1.03 * g.min()].sort_index()      # a date with counts that disagree by more than 3% is dropped: Yahoo files later counts under older dates (2017)
        if len(x) < 2: continue                                     # one count says nothing about change: known only from the second count on
        cal = pd.date_range(x.index[0], t[-1]); raw = x.reindex(cal, method="ffill").rolling(60, min_periods=1).median(); k = pd.Series(1., cal); sp = [(pd.Timestamp(d), a / b) for d, a, b in q["splits"] if a > 0 and b > 0 and d <= END]
        for d, z in sp: k[cal < d] *= z                               # every count in today's shares
        K[:, j] = (raw * k).reindex(t).values; gr, ga = raw / raw.shift(365) - 1, (raw * k) / (raw * k).shift(365) - 1; near = pd.Series(False, cal)
        for d, z in sp: near |= (cal >= d) & (cal <= d + pd.Timedelta(days=430))      # known only from the split's own day on
        g = ga.where(~near, pd.concat([gr.abs(), ga.abs()], axis=1).min(axis=1).where(pd.concat([gr.abs(), ga.abs()], axis=1).min(axis=1) < .03, ga)); g = g.where(cal >= x.index[1]).reindex(t); G[:, j] = g.values; o[:, j] = np.where(np.isfinite(g.values), (g.values <= .03).astype("float32"), np.nan)
    return o, G


def lookalikes(r, el, dates, n=10, win=250, need=200):
    """at every month's last close: the n liquid stocks whose daily moves went most with each stock's own. Used from the next session on."""
    A = r.values; E = el.values; m = dates.to_period("M"); last = np.flatnonzero(np.r_[m[1:] != m[:-1], False]); out = []
    for t in last:
        if t < win: continue
        X = A[t - win + 1:t + 1]; j = np.flatnonzero(E[t] & (np.isfinite(X).sum(0) >= need))
        if len(j) < n + 5: continue
        Y = np.nan_to_num(X[:, j] - np.nanmean(X[:, j], 0)); Y /= np.sqrt((Y ** 2).sum(0)) + 1e-12; Q = Y.T @ Y; np.fill_diagonal(Q, -9); out.append((t, j, j[np.argsort(-Q, axis=1, kind="stable")[:, :n]]))
    return out


def gap(Z, peers, T, N):
    """the average reading of a stock's look-alikes minus its own."""
    o = np.full((T, N), np.nan, "float32"); z = Z.values if hasattr(Z, "values") else Z
    for k, (t, j, p) in enumerate(peers):
        b = peers[k + 1][0] if k + 1 < len(peers) else T - 1; seg = z[t + 1:b + 1]
        with warnings.catch_warnings(): warnings.simplefilter("ignore"); o[t + 1:b + 1][:, j] = np.nanmean(seg[:, p], 2) - seg[:, j]
    return o


def month_fact(X, dates, have, years=10, need=3, span=30):
    """the average gain over the market in the same 30 calendar days of past years."""
    T, N = X.shape; t = day(dates.values); tot = np.zeros((T, N)); cnt = np.zeros((T, N), int); d = pd.DatetimeIndex(dates)
    for y in range(1, years + 1):
        a = day((d - pd.DateOffset(years=y)).values); ia = np.searchsorted(t, a, side="right") - 1; ib = np.searchsorted(t, a + np.timedelta64(span, "D"), side="right") - 1; ok = ia >= 0; v = np.where(ok[:, None] & have[np.maximum(ia, 0)], X[np.maximum(ib, 0)] - X[np.maximum(ia, 0)], np.nan); g = np.isfinite(v); tot += np.where(g, v, 0); cnt += g
    return np.where(cnt >= need, tot / np.maximum(cnt, 1), np.nan).astype("float32")


def facts(M):
    from engine import stretch_z
    C, el = M["C"].astype(float), M["el"]; T, N = C.shape; r = np.log(C.where(C > 0)).diff().clip(-.25, .25); sd = r.rolling(60, min_periods=40).std(); Z = stretch_z(C); mr = r.where(M["ms"]).mean(1); msd = mr.rolling(60, min_periods=40).std(); ms = (mr.rolling(60, min_periods=48).sum() / (msd.shift(60) * np.sqrt(60))).values
    F = {}; lc = np.log(C.where(C > 0).ffill()); f = lambda x: (x.values if hasattr(x, "values") else x).astype("float32")
    if M["div"] is not None: F.update(money_facts(M, T))
    if M["shares"]: F["shares"], M["growth"] = share_facts(M, T)
    P = lookalikes(r, el, C.index); F["alike"] = gap(Z, P, T, N); F["alike5"] = gap(z_of(r, 5, sd), P, T, N)
    if M["model"] is not None: F["model"] = f(M["model"])
    old = C.notna().cumsum() >= 250; F["mom"] = f((lc.shift(21) - lc.shift(250)).where(old)); F["high"] = f(C / C.rolling(250, min_periods=120).max())
    m120 = (lc - lc.shift(120)).where(el & (C.notna().cumsum() > 120)).values; sec = M["sector"].reindex(C.columns).values; allm = np.nanmean(m120, 1); fam = np.full((T, N), np.nan, "float32")
    for s in set(sec) - {"?"}: j = np.flatnonzero(sec == s); x = m120[:, j]; g = np.isfinite(x); n = g.sum(1)[:, None] - g; fam[:, j] = np.where(n >= 3, (np.nansum(x, 1)[:, None] - np.where(g, x, 0)) / np.maximum(n, 1) - allm[:, None], np.nan)
    F["family"] = fam; F["steadyprice"] = -f(r.rolling(250, min_periods=120).std()); F["nojump"] = -f(r.rolling(20, min_periods=15).max()); X = (r.fillna(0).sub(mr.fillna(0), axis=0)).cumsum().values; F["month"] = month_fact(X, C.index, C.notna().values); V = M["V"].where(M["V"] > 0); F["quiet"] = -f(np.log(V.rolling(20, min_periods=15).mean() / V.rolling(250, min_periods=120).mean())); F["deep"] = -f(Z)
    return dict(dates=C.index, cols=list(C.columns), el=el.values, F=F, S=f(Z), ms=ms, Of=f(M["O"].fillna(C).ffill()), Cf=f(C.ffill()), vol=f(sd), sector=sec, peers=P, name=M["name"], growth=M.get("growth"), count=M.get("count"), PX=f(M["PX"]), loss=M.get("loss"), pm=None if M.get("pm") is None else M["pm"].values)


def place(x, el):
    """a fact as the stock's place among the day's liquid stocks, 0 to 1; unknown = the middle."""
    v = pd.DataFrame(np.where(el, x, np.nan)); n = v.notna().sum(1).values[:, None]; k = v.rank(axis=1).values; return np.where(np.isfinite(k), (k - .5) / np.maximum(n, 1), .5).astype("float32")


def file_of(mk): return os.path.join(ROOT, f"facts_{mk}{'_open' if OPEN and mk != 'sa_old' else ''}.pkl")
def load(mk):
    f = file_of(mk)
    if not os.path.exists(f):
        B = facts(dict(sa_old=saudi_old, sa=saudi, us=us)[mk]()); B["P"] = {k: place(v, B["el"]) for k, v in B["F"].items()}; pickle.dump(B, open(f, "wb"), protocol=4)
    return pickle.load(open(f, "rb"))


# ------------------------------------------------------------------ how a thing is judged
def result(B, h=40, late=0):
    """bought at the next open, sold at the open h sessions later, minus the average of that day's list."""
    O = B["Of"]; T = len(O); o = np.full(O.shape, np.nan, "float32"); a = 1 + late; o[:T - h - a] = O[a + h:] / O[a:T - h] - 1; o = np.where(B["el"], o, np.nan)
    with warnings.catch_warnings(): warnings.simplefilter("ignore"); return o - np.nanmean(o, 1)[:, None]


def weeks(B, a, b, h=40, weather=None, late=0):
    d = B["dates"]; i = np.arange(260, len(d) - h - 1 - late, 5); i = i[(d[i] >= a) & (d[i] <= b)]; m = B["ms"][i]; return i[np.isfinite(m)] if weather is None else i[m <= STORM] if weather == "storm" else i[m > STORM]


def judge(score, X, el, ii, only=None):
    """per week: the rank link, heavy third minus light third, both thirds."""
    o = []
    for t in ii:
        g = el[t] & np.isfinite(X[t]) & np.isfinite(score[t])
        if only is not None: g &= only[t]
        if g.sum() < 15: continue
        s, x = score[t][g], X[t][g]; u = np.unique(s)
        if len(u) < 2: continue
        rs, rx = pd.Series(s).rank().values, pd.Series(x).rank().values; hi, lo = (s == u[-1], s == u[0]) if len(u) <= 3 else (rs > len(s) * 2 / 3, rs <= len(s) / 3)
        if hi.sum() < 3 or lo.sum() < 3: continue
        o.append((t, np.corrcoef(rs, rx)[0, 1], x[hi].mean() - x[lo].mean(), x[hi].mean(), x[lo].mean(), g.sum()))
    return np.array(o) if o else np.zeros((0, 6))


def nw(x, lag=8):
    """t-value of an average when neighbouring weeks overlap (Newey-West)."""
    n = len(x)
    if n < 12: return np.nan
    e = x - x.mean(); v = (e @ e) / n
    for k in range(1, min(lag, n - 1) + 1): v += 2 * (1 - k / (lag + 1)) * (e[k:] @ e[:-k]) / n
    return x.mean() / np.sqrt(max(v, 1e-18) / n)


if __name__ == "__main__":
    t0 = time.time(); mk = sys.argv[2]; B = load(mk); y = pd.Series(range(len(B["dates"])), B["dates"]).groupby(B["dates"].year).last()
    print(f"{mk}: {len(B['dates'])} sessions {B['dates'][0].date()} to {B['dates'][-1].date()}, {len(B['cols'])} stocks, {time.time()-t0:.0f} s"); print("share of the day's liquid stocks for which each thing is known (no result is looked at here):"); yrs = [q for q in y.index if q % 2 == 0]
    print(" " * 13 + " ".join(f"{q:5d}" for q in yrs))
    for k in FACTS:
        if k in B["F"]: print(f"{k:13s}" + " ".join(f"{100*np.isfinite(B['F'][k][y[q]][B['el'][y[q]]]).mean():4.0f}%" if B["el"][y[q]].any() else "    -" for q in yrs))
    print("stocks       " + " ".join(f"{B['el'][y[q]].sum():5d}" for q in yrs))
