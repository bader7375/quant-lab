"""Round 121 tools: the shares of Kuwait, Qatar and Dubai as clean tables, the 42 facts, the three schools, the book.  Nothing after 2019-12-31 is loaded unless R121_OPEN=1 is set."""
import os, sys, glob, json, pickle, time, numpy as np, pandas as pd, lightgbm as lgb, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.environ["RE_WORK"].rstrip("/"); TOP = os.path.dirname(WORK); ROOT = os.path.join(TOP, "r121")
for p in ("../../fable", "../r112", "../r106"): sys.path.insert(0, os.path.join(HERE, p))
import data106 as DA, rank106 as RK, multi106 as MU, leaders as LE, sim106 as S6
from engine import Book
OPEN = os.environ.get("R121_OPEN") == "1"; END = min("2026-12-23" if OPEN else "2019-12-31", os.environ.get("R121_END", "2026-12-23")); TAG = "_open" if OPEN else ""; HZ = (5, 10, 20, 60); MK = ("kuwait", "qatar", "dubai"); FX = dict(kuwait=3.25 / 1000, qatar=1 / 3.64, dubai=1 / 3.6725); FUND = {"QETF.QA", "QATR.QA"}; JUMP = np.log(1.6)


def read(f):
    d = pd.read_csv(f, index_col=0, parse_dates=True); d = d[~d.index.duplicated(keep="last")].sort_index().loc[:END]; return d[(d.close > 0) & d.adjclose.notna() & (d.adjclose > 0)]


def panel(mk):
    """clean tables of one market: prices with dividends, a day without trades is empty, days on which almost nobody traded are left out (looking back only)."""
    D = {}; cut = 0
    for f in sorted(glob.glob(os.path.join(ROOT, "raw", mk, "*.csv"))):
        s = os.path.basename(f)[:-4]; d = read(f)
        if s in FUND or len(d) < 60: continue
        big = np.log(d.adjclose).diff().abs(); big = big[big > JUMP]                         # a one-day move above 60%: a split Yahoo did not repair. Only the history after it is used, from the day after the jump on
        k = d.adjclose / d.close; q = pd.DataFrame(dict(o=d.open * k, h=d.high * k, l=d.low * k, c=d.adjclose, v=d.volume, val=d.volume * d.close * FX[mk])); q["seg"] = (np.log(d.adjclose).diff().abs() > JUMP).cumsum(); cut += len(big) > 0; D[s] = q
    idx = sorted(set().union(*[x.index for x in D.values()])); al = lambda c: pd.DataFrame({s: D[s][c] for s in D}).reindex(idx); C, O, H, L, V, VAL, SEG = (al(c) for c in ("c", "o", "h", "l", "v", "val", "seg"))
    bad = (V <= 0) | V.isna() | C.isna(); cnt = (~bad).sum(1); med = cnt.rolling(21, min_periods=1).median().shift(1).fillna(cnt); keep = ~((cnt < .3 * med) & (med >= 5)); C, O, H, L, V, VAL, SEG, bad = (x.loc[keep] for x in (C, O, H, L, V, VAL, SEG, bad))
    C, O, H, L, V = (x.mask(bad) for x in (C, O, H, L, V)); O = O.where((O / C - 1).abs() <= .25, C); H = H.where(H >= np.maximum(O, C), np.maximum(O, C)); L = L.where(L <= np.minimum(O, C), np.minimum(O, C)); seg = SEG.ffill().fillna(0); age = C.notna().cumsum(); start = age.where(seg.diff().fillna(0) > 0).ffill().fillna(0)
    val = VAL.mask(bad).fillna(0).rolling(60, min_periods=40).median(); el = C.notna() & (age - start >= 250) & ((~bad).astype(float).rolling(60, min_periods=40).mean() >= .8) & (val >= 1e5); el = el & (el.sum(1) >= 10).values[:, None]
    return dict(C=C, O=O, H=H, L=L, V=V, VAL=VAL.mask(bad), el=el, cut=cut, n=len(D))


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
