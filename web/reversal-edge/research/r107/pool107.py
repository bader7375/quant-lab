"""Round 107: many markets in one calendar and one account. Readings are made inside each market on its own trading days, then laid side by side.
features(market) is kept in a pickle per market (design copies end 2019-12-31)."""
import lib107 as M, resid107 as R7, numpy as np, pandas as pd, sys, os, glob, pickle
from concurrent.futures import ProcessPoolExecutor
import multi106 as MU, sim106 as S
sys.path.insert(0, os.path.join(M.HERE, "../r72")); import wpanel
OLD = "australia brazil canada china egypt france germany hongkong india indonesia japan korea malaysia mexico qatar southafrica switzerland taiwan thailand turkey uk".split(); KEEP = os.path.join(os.path.dirname(M.DATA), "feat")
ER = [("04-08", "2004-01-01", "2008-12-31"), ("09-12", "2009-01-01", "2012-12-31"), ("13-16", "2013-01-01", "2016-12-31"), ("17-19", "2017-01-01", "2019-12-31"), ("04-19", "2004-01-01", "2019-12-31")]


def readings(C, O, H, L, V, el):
    """everything a dip rule needs, known at each close. MS: market momentum (60 sessions); m20: the market's last 20 sessions in units of its normal swing."""
    r, m, MS, Z = R7.readings(C, el); pc = lambda x: x.where(el).rank(axis=1, pct=True); z = {k: M.stretch(C, k) for k in (3, 5, 10, 20, 60)}; sd = m.rolling(60, min_periods=40).std(); f = lambda x: x.astype("float32")
    return dict(C=C, O=O.where(O > 0, C), el=el, m=m, MS=MS, m20=m.rolling(20, min_periods=16).sum() / (sd.shift(20) * np.sqrt(20)), m5=m.rolling(5).sum() / (sd.shift(5) * np.sqrt(5)), z3=f(z[3]), z5=f(z[5]), z10=f(z[10]), S=f((z[10] + z[20] + z[60]) / 3),
                mom6=f(pc(C / C.shift(120) - 1)), mom12=f(pc(C.shift(20) / C.shift(250) - 1)), vol=f(r.rolling(60, min_periods=40).std()), volp=f(pc(r.rolling(60, min_periods=40).std())), ibs=f((C - L) / (H - L).where(H > L)), hi=f(C / C.rolling(250, min_periods=200).max() - 1),
                r3=f(C / C.shift(3) - 1), own60=f(Z[60]), own5=f(Z[5]), up=C > C.rolling(200, min_periods=150).mean())


def features(mk):
    os.makedirs(KEEP, exist_ok=True); f = os.path.join(KEEP, mk + ".pkl")
    if os.path.exists(f): return pickle.load(open(f, "rb"))
    d = [d for d in glob.glob(f"{R7.W}/*/{mk}") + glob.glob(f"{R7.W}/{mk}") if os.path.isdir(d)][0]; P = {k: (v.loc[:M.CUT] if hasattr(v, "loc") else v) for k, v in wpanel.panel(d).items()}
    X = readings(*(P[k] for k in ("C", "O", "H", "L", "V", "elig"))); pickle.dump(X, open(f, "wb")); return X


class World:
    """all markets side by side; W[name] is a (days x stocks) array, market readings are spread over the market's stocks."""
    def __init__(s, mks, feats=None, start="2003-06-01"):
        X = feats or {m: features(m) for m in mks}; s.mks = list(X); idx = sorted(set().union(*[x["C"].index[x["C"].index >= start] for x in X.values()])); s.dates = pd.DatetimeIndex(idx); s.A = {}; s.names = [f"{m}:{c}" for m in s.mks for c in X[m]["C"].columns]; s.mk = np.concatenate([[i] * X[m]["C"].shape[1] for i, m in enumerate(s.mks)])
        for k in ("C", "O", "el", "z3", "z5", "z10", "S", "mom6", "mom12", "vol", "volp", "ibs", "hi", "r3", "own60", "own5", "up"):
            b = k in ("el", "up"); s.A[k] = np.concatenate([(X[m][k].reindex(s.dates, fill_value=False) if b else X[m][k].reindex(s.dates)).values for m in s.mks], axis=1)
            if b: s.A[k] = s.A[k].astype(bool)
        for k in ("MS", "m20", "m5"): s.A[k] = np.concatenate([np.repeat(X[m][k].reindex(s.dates).values[:, None], X[m]["C"].shape[1], 1) for m in s.mks], axis=1).astype("float32")
        Cf = pd.DataFrame(s.A["C"]).ffill().values; s.pan = dict(dates=s.dates, Of=np.where(s.A["O"] > 0, s.A["O"], Cf), Cl=s.A["C"], Cf=np.nan_to_num(Cf)); s.m = {m: X[m]["m"] for m in s.mks}

    def __getitem__(s, k): return s.A[k]

    def eng(s, cand, rank, hold, slots=10, w=.10, per_day=3, exit=None, size=None):
        e = dict(cand=cand & s.A["el"], rank=np.nan_to_num(np.asarray(rank, float), nan=-9e9), slots=slots, w=w, per_day=per_day, cap=hold)
        if exit is not None: e["exit"] = exit
        if size is not None: e["size"] = size
        return e

    def go(s, engs, side=.002, late=0, start="2004-01-01", end=None):
        eq, inv, tr, miss = MU.account(s.pan, engs if isinstance(engs, list) else [engs], side=side, late=late, start=start, end=end); return eq, inv.sum(1), tr


def row(nm, r, ER=ER, wide=56):
    eq, inv, tr = r; o = f"{nm:{wide}s}"
    for p, a, b in ER: q = S.perf(eq, a, b); o += f" {100*q['g']:+5.1f}/{100*q['dd']:4.1f}"
    e = eq.dropna(); y = max((e.index[-1] - e.index[0]).days / 365.25, .1); d = np.log(e).resample("ME").last().diff().dropna(); return o + f" | {len(tr)/y:4.0f}/y {100*(tr.net>0).mean():3.0f}% {100*tr.net.mean():+5.2f}% use {100*inv.loc[e.index].mean():3.0f}% | months: Sharpe {d.mean()/d.std()*12**.5:4.2f}"


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: list(ex.map(features, OLD))
    W = World(OLD); print(len(W.names), "stocks,", len(W.dates), "days")
