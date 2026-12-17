"""Round 104 data: trend and profitable-company measures, point in time. Nothing here reads past the end date it is given.
live(end): the frozen live panel (<work>/r100_snapshot.pkl, prices adjusted for dividends) cut at `end`, plus the Yahoo dividend
           record (<work>/edge26/data/div, ex-dates since 2010) as the profitable-company proxy.
old(end):  the Tadawul library 2001-2012 (price only, no dividend record)."""
import os, sys, glob, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("../../fable", "../tadawul", "../r100"): sys.path.insert(0, os.path.join(HERE, _p))
from engine import Book
import swingbook as SBk
WORK = os.environ.get("RE_WORK", ""); SNAP = os.path.join(WORK, "r100_snapshot.pkl"); DIVDIR = os.path.join(WORK, "edge26/data/div")
DIVSNAP = os.path.join(WORK, "r104/r104_div.pkl")          # the dividend record frozen on 2026-12-17 (last ex-date 2026-12-10)


def dividends(until=None, frozen=True, divdir=None):
    """{code: (ex-dates as datetime64[D], amounts)} for cash dividends (type div, amount > 0). Research reads the frozen copy when it
    exists (frozen=True); the daily strategy book reads the live record (frozen=False, divdir = <work>/edge26/data/div).
    until: drop ex-dates after this date (the truncation test)."""
    if frozen and os.path.exists(DIVSNAP): raw = pickle.load(open(DIVSNAP, "rb"))
    else: raw = {os.path.basename(f)[:-7]: pd.read_csv(f, parse_dates=["date"]) for f in sorted(glob.glob(os.path.join(divdir or DIVDIR, "*.SR.csv")))}
    out = {}
    for c, d in raw.items():
        d = d[(d.type == "div") & (pd.to_numeric(d.value, errors="coerce") > 0)].sort_values("date")
        if until is not None: d = d[d.date <= pd.Timestamp(until)]
        out[c] = (d.date.values.astype("datetime64[D]"), pd.to_numeric(d.value).astype(float).values)
    return out


def div_flags(dates, cols, DV):
    """at each close (ex-dates up to and including that day only):
    paid  = a cash dividend went ex in the last 400 days (annual payers drift a few weeks from year to year);
    steady = paid, and also one in the 400 days before the last 365 (two years running);
    yrs   = years since the first ex-date on record (0 if none)."""
    t = dates.values.astype("datetime64[D]"); T, N = len(t), len(cols)
    paid = np.zeros((T, N), bool); steady = np.zeros((T, N), bool); first = np.full(N, np.datetime64("NaT"), "datetime64[D]")
    d400, d365, d765 = np.timedelta64(400, "D"), np.timedelta64(365, "D"), np.timedelta64(765, "D")
    for j, c in enumerate(cols):
        if c not in DV or len(DV[c][0]) == 0: continue
        x = DV[c][0]; first[j] = x[0]
        n = lambda a: np.searchsorted(x, a, side="right")
        p = n(t) - n(t - d400) > 0; q = n(t - d365) - n(t - d765) > 0
        paid[:, j] = p; steady[:, j] = p & q
    return paid, steady


def trend_feats(C, H, L, VAL):
    """trend measures at each close from prices up to that close (C, H, L adjusted for dividends on the live panel)."""
    Cp = C.where(C > 0); mp = lambda k, f=.8: int(f * k)
    sma = {k: Cp.rolling(k, min_periods=mp(k)).mean() for k in (50, 100, 200)}
    hi = {k: Cp.rolling(k, min_periods=mp(k, .9)).max() for k in (55, 120, 250)}
    tr = pd.concat([H - L, (H - Cp.shift()).abs(), (L - Cp.shift()).abs()]).groupby(level=0).max().reindex(C.index)
    atr = tr.rolling(20, min_periods=15).mean()
    nb = Cp.notna().cumsum()
    lr = np.log(Cp).diff().clip(-.25, .25); vol = lr.rolling(60, min_periods=40).std()
    m120 = Cp / Cp.shift(120) - 1; m12_1 = Cp.shift(20) / Cp.shift(250) - 1
    liq = VAL.rolling(60, min_periods=20).median()
    return dict(C=Cp.values, sma50=sma[50].values, sma100=sma[100].values, sma200=sma[200].values, hi55=hi[55].values, hi120=hi[120].values,
                hi250=hi[250].values, atr=atr.values, nb=nb.values, vol=vol.values, m120=m120.values, m12_1=m12_1.values, liq=liq.values)


def market(B, C, VAL, elig):
    """weather code (0 calm, 1 clouds, 2 storm, 3 deep), the equal-weight market of liquid stocks and whether it is above its
    200-session average."""
    import r100data as R0
    idx, _ = R0.turn_index(C, VAL, elig)
    idx = idx.reindex(B.dates); up = (idx > idx.rolling(200, min_periods=150).mean()).values
    return dict(wx=SBk.prep(B)["wx"], ms=B.MS, idx=idx.values, idx_up200=up)


def live(end=None, n=None):
    S = pickle.load(open(SNAP, "rb")); ix = S["dates"]
    k = n if n is not None else (int(np.searchsorted(ix.values, np.datetime64(end), side="right")) if end is not None else len(ix))
    cut = lambda x: x.iloc[:k]
    C, O, H, L, VAL, elig = cut(S["C"]), cut(S["O"]), cut(S["H"]), cut(S["L"]), cut(S["VAL"]), cut(S["elig"])
    el = pd.DataFrame(S["EL"][:k], index=ix[:k], columns=S["cols"])
    B = Book(C=C, O=O, elig=el, week="W-THU", pm=S["pm"], pct=S["PCT"], loss=S["LOSS"][:k], cash=S["cash"], ms_elig=elig)
    al = lambda x: x.reindex(index=B.dates, columns=B.cols)
    X = trend_feats(al(C), al(H), al(L), al(VAL)); X.update(market(B, al(C), al(VAL), al(elig)))
    paid, steady = div_flags(B.dates, B.cols, dividends(until=B.dates[-1])); X.update(paid=paid, steady=steady, has_div=True)
    X["loss"] = np.asarray(B.LOSS, bool)
    X["gate"] = (np.nan_to_num(B.PCT, nan=-1.0) >= .5) & (B.PM > 0)[:, None] & ~B.LOSS
    return B, X


def old(end="2012-12-31"):
    import library as LB
    P = LB.panel(start="2001-01-01", end=end); C, O, H, L, VAL, elig = P["C"], P["O"], P["H"], P["L"], P["VAL"], P["elig"]
    B = Book(C=C, O=O, elig=elig, week="W-THU")
    X = trend_feats(C, H, L, VAL); X.update(market(B, C, VAL, elig))
    X.update(paid=None, steady=None, has_div=False, gate=None, loss=np.zeros((B.T, B.N), bool))
    return B, X
