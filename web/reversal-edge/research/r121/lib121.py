"""Round 121 tools: the shares of Kuwait, Qatar and Dubai as clean tables, the 42 facts, the three schools, the book.  Nothing after 2019-12-31 is loaded unless R121_OPEN=1 is set."""
import os, sys, glob, json, pickle, time, numpy as np, pandas as pd, lightgbm as lgb, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.environ["RE_WORK"].rstrip("/"); TOP = os.path.dirname(WORK); ROOT = os.path.join(TOP, "r121")
for p in ("../../fable", "../r112", "../r106"): sys.path.insert(0, os.path.join(HERE, p))
import data106 as DA, rank106 as RK, multi106 as MU, leaders as LE, sim106 as S6
from engine import Book
import payouts121 as PO
FIX = os.environ.get("R121_FIX") == "1"                                                    # the repeat of 25 December 2026: every payout counted exactly once; results go to repaired/ and to another folder, the first run stays as it was
RAW, CODE = ROOT, HERE
if FIX: ROOT = os.path.join(TOP, "r121fix"); os.makedirs(ROOT, exist_ok=True); HERE = os.path.join(HERE, "repaired"); os.makedirs(HERE, exist_ok=True)
OPEN = os.environ.get("R121_OPEN") == "1"; END = min("2026-12-23" if OPEN else "2019-12-31", os.environ.get("R121_END", "2026-12-23")); TAG = "_open" if OPEN else ""; HZ = (5, 10, 20, 60); MK = ("kuwait", "qatar", "dubai"); FX = dict(kuwait=3.25 / 1000, qatar=1 / 3.64, dubai=1 / 3.6725); FUND = {"QETF.QA", "QATR.QA"}; JUMP = np.log(1.6)


def read(f):
    d = pd.read_csv(f, index_col=0, parse_dates=True); d = d[~d.index.duplicated(keep="last")].sort_index().loc[:END]; return d[(d.close > 0) & d.adjclose.notna() & (d.adjclose > 0)]


def clean(d):
    """Yahoo's Gulf files hold wrong units: rows of days without trades in dinars instead of fils (1000 times too small), some weeks 10 or 1000 times too large. All three exchanges have daily limits, so a one-day move above 60% is never the market.
    1. days without trades go; 2. a jump that is undone within six rows: those rows go; 3. a jump that stays and is close to a power of ten: the history before it is brought to the new unit;
    4. any other jump that stays (a split or capital cut Yahoo did not repair): the history before it is scaled to it and a new life starts (250 sessions of waiting)."""
    d = d[d.volume > 0].copy(); k = d.adjclose / d.close; d["c"] = d.adjclose; [d.__setitem__(a, d[b] * k) for a, b in (("o", "open"), ("h", "high"), ("l", "low"))]; n = [0, 0, 0]; c = d.c.values.copy(); keep = np.ones(len(d), bool); i = 1; last = 0
    while i < len(c):                                                                     # 2: spikes
        if abs(np.log(c[i] / c[last])) > JUMP:
            b = next((j for j in range(i + 1, min(i + 7, len(c))) if abs(np.log(c[j] / c[last])) < .4), None)
            if b is not None: keep[i:b] = False; n[0] += b - i; last = b; i = b + 1; continue
        last = i; i += 1
    d = d[keep]; r = np.log(d.c).diff(); seg = pd.Series(0, d.index)
    big = r.index[r.abs() > JUMP]; g = pd.Series(0., d.index)
    for t in big: q = r[t] / np.log(10); ten = round(q) != 0 and abs(q - round(q)) < .13; g.loc[t] = round(q) * np.log(10) if ten else r[t]; n[1 if ten else 2] += 1; seg.loc[t:] += 0 if ten else 1
    f = np.exp(g[::-1].cumsum()[::-1] - g)                                               # the factor of a day is the product of all later jumps; the day of a jump is already in the new unit
    for a in "ohlc": d[a] = d[a] * f
    d["seg"] = seg; return d, n


def panel(mk):
    """clean tables of one market: prices with dividends, a day without trades is empty, days on which almost nobody traded are left out (looking back only)."""
    D = {}; cut = np.zeros(3, int)
    for p in sorted(glob.glob(os.path.join(RAW, "raw", mk, "*.csv"))):
        s = os.path.basename(p)[:-4]; d = read(p)
        if s in FUND or (d.volume > 0).sum() < 60: continue
        if FIX: d = d[d.volume > 0].copy(); d["adjclose"] = d.close * PO.once(d, PO.listed(os.path.join(RAW, "div", f"{s}.csv"), END))[0]
        d, n = clean(d); d["v"] = d.volume; d["val"] = d.volume * d.close * FX[mk]; cut += n; D[s] = d
    idx = sorted(set().union(*[x.index for x in D.values()])); al = lambda c: pd.DataFrame({s: D[s][c] for s in D}).reindex(idx); C, O, H, L, V, VAL, SEG = (al(c) for c in ("c", "o", "h", "l", "v", "val", "seg"))
    bad = C.isna(); cnt = (~bad).sum(1); med = cnt.rolling(21, min_periods=1).median().shift(1).fillna(cnt); keep = ~((cnt < .3 * med) & (med >= 5)); C, O, H, L, V, VAL, SEG, bad = (x.loc[keep] for x in (C, O, H, L, V, VAL, SEG, bad))
    O = O.where((O / C - 1).abs() <= .25, C); H = H.where(H >= np.maximum(O, C), np.maximum(O, C)); L = L.where(L <= np.minimum(O, C), np.minimum(O, C)); seg = SEG.ffill().fillna(0); age = C.notna().cumsum(); start = age.where(seg.diff().fillna(0) > 0).ffill().fillna(0)
    val = VAL.fillna(0).rolling(60, min_periods=40).median(); el = C.notna() & (age - start >= 250) & ((~bad).astype(float).rolling(60, min_periods=40).mean() >= .8) & (val >= 1e5); el = el & (el.sum(1) >= 10).values[:, None]
    return dict(C=C, O=O, H=H, L=L, V=V, VAL=VAL, el=el, cut=cut.tolist(), n=len(D), seg=seg)


def table(mk):
    """one market: every eligible share on every day, 42 facts as places of the day, four targets as places of the day."""
    P = panel(mk); nm = lambda x: x.rename(columns={c: "00" + c for c in x.columns}).astype(float); F, _ = DA.base_features(nm(P["O"].fillna(P["C"])), nm(P["H"]), nm(P["L"]), nm(P["C"]), nm(P["V"]), nm(P["VAL"])); C = P["C"]; Of = P["O"].fillna(C); i, j = np.where(P["el"].values); D = pd.DataFrame(dict(date=C.index.values[i], ti=i, si=j)); D["mk"] = mk
    for k, v in F.items(): D[k] = v.values[i, j].astype("float32")
    FE = list(F); g = D.groupby("ti"); D[FE] = (g[FE].rank(pct=True) - .5).astype("float32")
    for h in HZ: y = np.log(Of.shift(-(h + 1)) / Of.shift(-1)).values[i, j]; D[f"q{h}"] = (pd.Series(y).groupby(D.ti.values).rank(pct=True) - .5).astype("float32").values
    return P, D, FE


def saudi_rows():
    """the live score's own training rows: the library before 2011, the live panel from 2011 (every second session), up to END."""
    a = pd.read_parquet(f"{WORK}/r106/ds.parquet"); FE = json.load(open(f"{WORK}/r106/feats.json")); a = a[a.date < "2011-01-01"]; a["ti"] = pd.factorize(a.date, sort=True)[0]; b = pd.read_parquet(f"{TOP}/r112/model/sa.parquet"); a = a[a.ti % 2 == 0]; b = b[b.ti % 2 == 0]; c = ["date"] + FE + [f"q{h}" for h in HZ]; D = pd.concat([a[c], b[c]], ignore_index=True); return D[D.date <= END], FE


_T = {}
def fit(a):
    """one school, one year, one holding time: learned from rows whose result was known before 1 January."""
    sc, y, h = a; FE = _T["FE"]; cut = pd.Timestamp(f"{y}-01-01") - pd.Timedelta(days=int((h + 2) * 7 / 5) + 10); tr = [d[(d.date <= cut) & d[f"q{h}"].notna()] for k, d in (("S", _T["sa"]), ("G", _T["gulf"])) if sc in (k, "B")]; X = np.concatenate([d[FE].values for d in tr]); Y = np.concatenate([d[f"q{h}"].values for d in tr])
    m = lgb.LGBMRegressor(**{**RK.LGB, "min_child_samples": 1000 if len(Y) > 60000 else max(100, len(Y) // 60)}).fit(X, Y); te = _T["te"][y]; return sc, y, h, m.predict(_T["X"][te]), len(Y)


def book(P):
    B = Book(C=P["C"], O=P["O"], elig=P["el"], week="W-SAT"); return B


def fifth(dates, k=4):
    """True on the fifth session of a Sunday-Saturday week (known at its own close)."""
    return pd.Series(1, index=range(len(dates))).groupby(np.asarray(pd.PeriodIndex(dates, freq="W-SAT").astype(str))).cumcount().values == k
