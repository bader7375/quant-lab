"""The discount rebound (research/r114; rule frozen on 2026-12-25): bond-type closed-end funds whose price fell far below their worth, chosen by a learned score.
Built and tested, NOT switched on: one line of its exam failed (inside Rebound 100's pot), so a paper book waits for the user's yes. No scheduled task runs this file.
  python3 discount.py fetch         prices and evening worths of the last 5 years for about 290 funds (Yahoo, about 1 minute) -> <work>/disc
  python3 discount.py list          -> <work>/fable/lab_discpaper.json: the scores, the orders for the next New York open, the paper account since the first evening
  python3 discount.py show          prints the same in plain words, writes nothing
  python3 discount.py full          the whole history (about 2 minutes), needed only for:
  python3 discount.py train 2027    once each January: learns the year's models from everything before it -> fable/discount_2027.json.gz
  python3 discount.py check         (research folder needed) this daily path gives the exam's scores and trades
The document carries the account, like Rebound 100's: what was said on an evening stays said, each run adds the evenings since the last one."""
import os, sys, json, gzip, time, datetime as dt, numpy as np, pandas as pd
from zoneinfo import ZoneInfo
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); RS = os.path.join(HERE, "..", "research"); os.environ["R114_OPEN"] = "1"
for p in ("r114", "edge26"): sys.path.insert(0, os.path.join(RS, p))
import lib114 as L, yf
WORK = os.environ["RE_WORK"]; DIR = os.path.join(WORK, "disc"); OUT = os.path.join(WORK, "fable", "lab_discpaper.json"); FUNDS = os.path.join(HERE, "discount_funds.json"); RESEARCH = L.BASE
FIRST = None                                                                               # the first evening of the paper account: set on the day the user says yes
BUY, SELL, SLOTS, PLACE, PER_DAY, SIDE, YEARS = .95, .50, 20, .025, 4, .002, 5.3; BOND = {"bond", "muni", "preferred"}
SHUT = {"2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24"}      # New York holidays
R = lambda x, n=2: None if x is None or not np.isfinite(x) else round(float(x), n)


def next_session(day):
    d = dt.date.fromisoformat(day)
    while True:
        d += dt.timedelta(1)
        if d.weekday() < 5 and d.isoformat() not in SHUT: return d.isoformat()


def here(folder=DIR): L.BASE = folder; L.DATA = os.path.join(folder, "r114", "cef")          # the same folders as in the research, under <work>/disc
def funds(): return json.load(open(FUNDS))


def fetch(full=False, threads=8):
    """-> (series that came, series asked for). A bar of a session that is not over is left out."""
    ny = dt.datetime.now(ZoneInfo("America/New_York")); today = ny.strftime("%Y-%m-%d"); open_ = ny.hour * 60 + ny.minute < 16 * 60 + 30 and today not in SHUT and ny.weekday() < 5; t0 = 0 if full else int(time.time() - YEARS * 365.25 * 86400); C = os.path.join(DIR, "r114", "cef"); jobs = [("SPY", "SPY", os.path.join(DIR, "r113", "funds", "etf")), ("^IRX", "IRX", os.path.join(DIR, "r113", "funds", "rates"))]
    for s, v in funds().items(): jobs += [(s, s, os.path.join(C, "price")), (v[2], f"X{s}X", os.path.join(C, "worth"))]
    for f in {j[2] for j in jobs}: os.makedirs(f, exist_ok=True)

    def one(j):
        t, name, folder = j; p = os.path.join(folder, name + ".csv"); old = open(p).read() if os.path.exists(p) else None          # the worth of a few funds stands under another symbol (ADX: XADEX)
        try:
            if yf.daily(t, folder, period1=t0) is None: return t
            q = os.path.join(folder, t.replace("^", "") + ".csv")
            if q != p: os.replace(q, p)
        except Exception:
            if old: open(p, "w").write(old)
            return t
        rows = open(p).read().rstrip().split("\n")
        if open_ and rows[-1].startswith(today): open(p, "w").write("\n".join(rows[:-1]) + "\n")
    with ThreadPoolExecutor(threads) as ex: bad = [b for b in ex.map(one, jobs) if b]
    print(f"closed-end funds: {len(jobs) - len(bad)} of {len(jobs)} series" + (f"; not refreshed: {', '.join(bad[:12])}{' ...' if len(bad) > 12 else ''}" if bad else "")); return len(jobs) - len(bad), len(jobs)


# ---- the learned score, without any extra package
def pack(m):
    """a LightGBM model as plain lists: feature, threshold, left, right (negative = leaf), where a missing value goes, leaf values."""
    f, t, l, r, d, v, roots = [], [], [], [], [], [], []
    def walk(n):
        if "leaf_value" in n: v.append(n["leaf_value"]); return -len(v)
        assert n["decision_type"] == "<=" and n["missing_type"] in ("None", "NaN"); i = len(f); f.append(n["split_feature"]); t.append(n["threshold"]); d.append(2 if n["missing_type"] == "None" else int(n["default_left"])); l.append(0); r.append(0); l[i] = walk(n["left_child"]); r[i] = walk(n["right_child"]); return i
    for q in m.dump_model()["tree_info"]: roots.append(walk(q["tree_structure"]))
    return dict(f=f, t=t, l=l, r=r, d=d, v=v, roots=roots)


def predict(q, X):
    X = np.asarray(X, float); f, t, l, r, d, v = (np.asarray(q[k]) for k in "ftlrdv"); out = np.zeros(len(X)); row = np.arange(len(X))
    for root in q["roots"]:
        at = np.full(len(X), root)
        while True:
            live = at >= 0
            if not live.any(): break
            a = at[live]; x = X[row[live], f[a]]; miss = np.isnan(x); go = np.where(miss, np.where(d[a] == 2, 0. <= t[a], d[a] == 1), np.nan_to_num(x) <= t[a]); at[live] = np.where(go, l[a], r[a])
        out += v[-at - 1]
    return out


def model(year):
    for y in range(year, 2025, -1):
        p = os.path.join(HERE, f"discount_{y}.json.gz")
        if os.path.exists(p): return y, json.load(gzip.open(p, "rt"))
    raise SystemExit("no learned models: run 'full' and 'train'")


def score(Z, days):
    """the score of every usable fund on the given days (0 to 1, 1 = best), exactly as in learn114/exam114; the models of the day's own year, or the last ones there are."""
    import learn114 as T4
    el = L.usable(Z); ix = Z["P"].index; pick = pd.Series(False, ix); pick.loc[pd.DatetimeIndex(days)] = True; F = T4.facts(Z, el); D, FA, FR = T4.table(Z, el & np.repeat(pick.values[:, None], el.shape[1], 1), F); yr = pd.DatetimeIndex(D.date).year; used = set()
    for y in sorted(set(yr)):
        u, m = model(y); used.add(u); k = np.flatnonzero(yr == y); assert m["FA"] == FA and m["FR"] == FR; XA, XR = D[FA].values[k], np.nan_to_num(D[FR].values[k])
        for h in m["hz"]: D.loc[k, f"line{h}"] = XR @ np.array(m["line"][str(h)]); D.loc[k, f"tree{h}"] = predict(m["tree"][str(h)], XA)
    for k in ("line", "tree"): D[k] = D.groupby("t")[[f"{k}{h}" for h in T4.HZ]].rank(pct=True).mean(axis=1)
    D["both"] = (D.groupby("t").line.rank(pct=True) + D.groupby("t").tree.rank(pct=True)) / 2; S = D.pivot(index="date", columns="sym", values="both").reindex(index=pd.DatetimeIndex(days), columns=Z["P"].columns).astype("float32"); return S.rank(axis=1, pct=True), F, max(used)


def train(year):
    """one year's models, as in the exam: everything before New Year, results that end later left out."""
    import learn114 as T4, lightgbm as lgb
    Z = L.panel(end=f"{year-1}-12-31"); el = L.usable(Z); D, FA, FR = T4.table(Z, el, T4.facts(Z, el)); X = Z["P"].index.values; o = dict(year=year, cut=str(Z["P"].index[-1].date()), funds=int(D.sym.nunique()), rows=len(D), hz=list(T4.HZ), FA=FA, FR=FR, line={}, tree={}, use={})
    for h in T4.HZ:
        cut = np.searchsorted(X, np.datetime64(f"{year}-01-01")) - (h + 2); tr = D[(D.t < cut) & (D.t % 3 == 0) & D[f"q{h}"].notna()]; A = np.nan_to_num(tr[FR].values); o["line"][h] = [float(x) for x in np.linalg.solve(A.T @ A + 50 * np.eye(A.shape[1]), A.T @ tr[f"q{h}"].values)]
        m = lgb.train(dict(objective="regression", learning_rate=.03, num_leaves=15, min_data_in_leaf=max(200, len(tr) // 100), feature_fraction=.5, bagging_fraction=.6, bagging_freq=1, lambda_l2=5, verbose=-1, num_threads=1, seed=114, deterministic=True), lgb.Dataset(tr[FA].values, tr[f"q{h}"].values), 250); o["tree"][h] = pack(m); g = m.feature_importance("gain")          # what the trees read, for the page
        for k, v in zip(FA, g / g.sum()): k = k[2:] if k.startswith("r_") else k; o["use"][k] = round(o["use"].get(k, 0) + float(v) / len(T4.HZ), 5)
        print(f"{year}, {h} sessions: {len(tr)} rows", flush=True)
    p = os.path.join(HERE, f"discount_{year}.json.gz"); f = gzip.GzipFile(p, "wb", mtime=0); f.write(json.dumps(o, separators=(",", ":")).encode()); f.close(); print(p, os.path.getsize(p), "bytes, learned from data to", o["cut"])


# ---- the paper account: the exam's own rules, one evening at a time
class Desk:
    def __init__(s): s.cash, s.eq, s.pos, s.buys, s.sells, s.trades = 1., 1., {}, [], set(), []

    def morning(s, t, O, have, rate, gone=()):
        """the orders of last evening at this open; then a day's interest on the free money. gone: held funds without a price for ten sessions (merged or closed): booked out at their last price."""
        for j in sorted(s.sells | {j for j in gone if j in s.pos}):
            p = s.pos.pop(j); s.cash += p["sh"] * O[j] * (1 - SIDE); s.trades.append((j, p["day"], t, O[j] * (1 - SIDE) / (p["px"] * (1 + SIDE)) - 1))
        s.sells = set(); amt = PLACE * s.eq
        for j in s.buys:
            if j in s.pos or len(s.pos) >= SLOTS or not have[j] or s.cash < amt * .999: continue
            s.cash -= amt; s.pos[j] = dict(sh=amt / (O[j] * (1 + SIDE)), px=O[j], day=t)
        s.buys = []; s.cash *= 1 + rate

    def night(s, t, C, q, may, have):
        """q: tonight's scores; a held fund without a score tonight is sold, as in the exam."""
        s.eq = s.cash + sum(p["sh"] * C[j] for j, p in s.pos.items()); q0 = np.nan_to_num(q, nan=0.); s.sells = {j for j in s.pos if q0[j] < SELL and have[j]}; n = min(PER_DAY, SLOTS - (len(s.pos) - len(s.sells))); c = [j for j in np.flatnonzero(may & (q0 >= BUY)) if j not in s.pos]; s.buys = sorted(c, key=lambda j: (-q0[j], j))[:max(n, 0)]


def bills(idx): q = pd.read_csv(os.path.join(L.BASE, "r113", "funds", "rates", "IRX.csv"), index_col=0, parse_dates=True).close; q = q[q > -1]; return (((q.reindex(q.index.union(idx)).ffill().reindex(idx).shift(1).fillna(0) - .25).clip(lower=0) / 100 / 252)).values


def stored():
    try: return json.load(open(OUT))
    except (OSError, ValueError): return {}


def tonight(Z):
    """the last evening on which the worths are in: at least 95 of 100 funds that were usable the evening before."""
    el = L.usable(Z); G = Z["G"]
    for t in range(len(G) - 1, len(G) - 6, -1):
        was = el.iloc[t - 1]; n = int(was.sum())
        if n and G.iloc[t][was].notna().mean() >= .95: return t
    raise SystemExit("the evening worths of the last five sessions are not there")


def run(Z, doc=None, first=None, at_=None):
    """adds every evening since the document's last one (or starts on 'first'). at_: when this was said (UTC); an evening added after its open is marked by it."""
    doc = doc or {}; st = doc.get("state"); last = tonight(Z); ix = Z["P"].index; D = [str(d.date()) for d in ix]; i0 = D.index(st["d"]) + 1 if st else D.index(first); at_ = at_ or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    if i0 > last: return doc
    lost = {p[0]: p[4] for p in st["pos"] if p[0] not in Z["P"].columns} if st else {}; Z = {k: v.assign(**{s: np.nan if k != "bad" else False for s in lost}) if lost and isinstance(v, pd.DataFrame) else v for k, v in Z.items()}          # a held fund whose file is gone keeps its last price
    nm = list(Z["P"].columns); at = {s: j for j, s in enumerate(nm)}; S, F, used = score(Z, ix[i0:last + 1]); C, O = Z["A"], Z["O"].where(Z["A"].notna()); have = np.isfinite(C.values); Cf, Of = C.ffill().values.copy(), O.ffill().values.copy(); may = np.array([L.GROUP.get(s) in BOND for s in nm]); el = L.usable(Z).values; rt = bills(ix); d = Desk(); said, eq, trades = list(doc.get("said", [])), list(doc.get("eq", [])), list(doc.get("trades", [])); N = {k: v[0] for k, v in funds().items()}
    for s, v in lost.items(): Cf[:, at[s]] = Of[:, at[s]] = v
    if st:
        d.cash, d.eq = st["cash"], st["eq"]; d.buys = [at[s] for s in st["buys"] if s in at]; d.sells = {at[s] for s in st["sells"]}
        for s, sh, px, day, _, _ in st["pos"]: o = O.iat[D.index(day), at[s]]; f = o / px if np.isfinite(o) and .5 < o / px < 2 else 1.; d.pos[at[s]] = dict(sh=sh / f, px=px * f, day=D.index(day))          # a distribution since then has lowered the old prices: the shares grow by the same factor
    was = {at[p[0]]: D.index(p[5]) for p in st["pos"]} if st else {}; seen = lambda j, t: max([was.get(j, -1)] + list(np.flatnonzero(have[:t + 1, j])[-1:]))          # the last session with a price
    for t in range(i0, last + 1):
        q = S.iloc[t - i0].values.astype(float); gone = [j for j in d.pos if t - seen(j, t) >= 10]
        if st or t > i0: d.morning(t, np.where(have[t], Of[t], Cf[t]), have[t], rt[t], gone)
        d.night(t, Cf[t], q, may & el[t], have[t]); trades += [dict(sym=nm[j], name=N.get(nm[j], nm[j]), bought=D[a], sold=D[b], net=R(n, 4)) for j, a, b, n in d.trades]; d.trades = []; said.append(dict(d=D[t], at=at_, buy=[nm[j] for j in d.buys], sell=[nm[j] for j in sorted(d.sells)])); eq.append([D[t], R(d.eq, 6)])
    g = Z["G"].ffill(limit=5); mean = g.rolling(250, min_periods=200).mean().iloc[last].values; z = F["gapz250"].iloc[last].values; row = lambda j: dict(sym=nm[j], name=N.get(nm[j], nm[j]), kind=L.GROUP.get(nm[j]), px=R(Z["P"].iat[last, j]), worth=R(Z["N"].iat[last, j]), gap=R(g.iat[last, j], 4), usual=R(mean[j], 4), z=R(z[j]), score=R(q[j], 3)); order = [j for j in np.argsort(-np.nan_to_num(q, nan=-1)) if np.isfinite(q[j])]
    pos = [dict(row(j), bought=D[p["day"]], entry=R(p["px"], 3), now=R(Cf[last, j] / p["px"] - 1, 4), held=last - p["day"] + 1, sell=j in d.sells, **({} if have[last, j] else dict(gone=1))) for j, p in d.pos.items()]; won = sum(x["net"] > 0 for x in trades)
    return dict(v=1, asof=D[last], next=next_session(D[last]), first=doc.get("first") or first, year=used, late=D[-1] if last < len(D) - 1 else None, funds=len(order), scores=[row(j) for j in order], buys=[row(j) for j in d.buys], sells=[p for p in pos if p["sell"]], pos=pos, trades=trades, count=len(trades), won=won, eq=eq, said=said,
                state=dict(d=D[last], cash=d.cash, eq=d.eq, pos=[[nm[j], p["sh"], p["px"], D[p["day"]], float(Cf[last, j]), D[seen(j, last)]] for j, p in d.pos.items()], buys=[nm[j] for j in d.buys], sells=[nm[j] for j in sorted(d.sells)]))


def words(z):
    b = "; ".join(f"{p['sym']} (gap {100*p['gap']:+.1f}%, usually {100*p['usual']:+.1f}%)" for p in z["buys"]); s = "; ".join(f"{p['sym']} ({100*p['now']:+.1f}%)" for p in z["sells"]); o = [f"The discount rebound on paper, close of {z['asof']}: {z['funds']} funds scored with the models of {z['year']}." + (f" The worths of {z['late']} are not in yet." if z.get("late") else ""), f"For the New York open of {z['next']}: buy {b or 'nothing'}; sell {s or 'nothing'}."]
    o.append(f"Holding {len(z['pos'])} of {SLOTS}. Finished trades since {z['first']}: {z['count']}" + (f", {z['won']} won" if z["count"] else "") + f". Paper account {100*(z['eq'][-1][1]-1):+.2f}%." + ("".join(f" No price for {p['sym']}: look at the news of this fund." for p in z["pos"] if p.get("gone")))); return "\n".join(o)


def check():
    """the daily path against the exam: scores from a 5.3-year window on several evenings, and every trade since 2024 followed evening by evening."""
    import pickle, books114 as B, explore114c as C3
    here(RESEARCH); full = pickle.load(open(os.path.join(RESEARCH, "r114", "score_open.pkl"), "rb"))["score"]; W = B.World(score=full); raw0 = L.raw; global model; n = 0; worst = 0; keep = model
    for end in ("2026-02-27", "2026-05-15", "2026-08-31", "2026-12-23"):
        a = pd.Timestamp(end) - pd.Timedelta(days=int(YEARS * 365.25)); L.raw = lambda f, a=a: raw0(f).loc[a:]; Z = L.panel(end=end); days = Z["P"].index[-5:]; S, _, _ = score(Z, days); L.raw = raw0; T = full["both"].where(W.el).rank(axis=1, pct=True).reindex(index=S.index, columns=S.columns); assert (S.notna() == T.notna()).all().all(), end; e = float((S - T).abs().max().max()); worst = max(worst, e); n += int(S.notna().sum().sum()); print(f"{end}: {int(S.iloc[-1].notna().sum())} funds, largest score difference {e:.4f}; same buys {bool(((S >= BUY) == (T >= BUY)).all().all())}, same sales {bool(((S < SELL) == (T < SELL)).all().all())}", flush=True)
    bl = np.broadcast_to(np.isin(W.grp, list(BOND))[None, :], W.el.shape); rt = C3.bill(W.dates).values; e, i, t = W.go([W.engine("both", mask=bl, w=PLACE)], rate=rt, start="2005-01-01"); q = full["both"].where(W.el).rank(axis=1, pct=True).values; d = Desk(); have = np.isfinite(W.P["Cl"]); s0 = int(np.searchsorted(W.dates.values, np.datetime64("2005-01-01"))); out = []
    for k in range(s0, len(W.dates)):
        if k > s0: d.morning(k, W.P["Of"][k], have[k], rt[k])
        d.night(k, W.P["Cf"][k], q[k], bl[0] & W.el.values[k], have[k]); out.append(d.eq)
    A = {(int(r.j), int(r.d1), int(r.xo)) for r in t.itertuples() if r.xo > 0}; M = {(int(j), a, b) for j, a, b, _ in d.trades}; print(f"evening by evening since 2005: {len(M)} trades, the exam {len(A)}, the same {len(A & M)}; largest account difference {float(np.abs(np.array(out) / e.iloc[s0:].values - 1).max()):.2e}")


if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "show"; here()
    if a == "fetch": fetch()
    elif a == "full": fetch(True)
    elif a == "train": here(RESEARCH) if "research" in sys.argv else None; train(int(sys.argv[2]))
    elif a == "check": check()
    else:
        z0 = stored(); first = z0.get("first") or FIRST or (sys.argv[2] if len(sys.argv) > 2 else None)
        if not first: raise SystemExit("not switched on: no first evening is set")
        z = run(L.panel(), z0, first)
        if a == "list": os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump(z, open(OUT, "w"), separators=(",", ":"), allow_nan=False); print(os.path.getsize(OUT), "bytes")
        print(words(z))
