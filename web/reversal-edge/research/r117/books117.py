"""Round 117: the twins score as an account (engine of round 106: signals at the close, next open, 0.2% a side, free money in bills). Design years unless R117_OPEN=1.   python3 books117.py"""
import lib117 as L, numpy as np, pandas as pd, pickle, os, sys, time, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.join(L.HERE, "../r106")); import multi106 as MU
TAG = "open" if L.OPEN else "design"; E = [("12-15", "2012-01-01", "2015-12-31"), ("16-19", "2016-01-01", "2019-12-31")] + ([("20-26", "2020-01-01", "2026-12-23"), ("23-26", "2023-01-01", "2026-12-23")] if L.OPEN else []); START = "2012-01-01"


def perf(e, a, b):
    s = e.loc[:b].dropna(); q = s.loc[a:]
    if len(q) < 20: return dict(g=np.nan, dd=np.nan)
    k = s.index.get_loc(q.index[0]); q = s.iloc[max(0, k - 1):]; y = (q.index[-1] - q.index[0]).days / 365.25; return dict(g=(q.iloc[-1] / q.iloc[0]) ** (1 / y) - 1, dd=float((1 - q / q.cummax()).max()))
def f(e, E_=None): return "  ".join(f"{n} {100*p['g']:+5.1f}/{100*p['dd']:4.1f}" for n, p in ((n, perf(e, a, b)) for n, a, b in (E_ or E)))


def bill(idx, end=None): q = pd.read_csv(os.path.join(L.BASE, "r113", "funds", "rates", "IRX.csv"), index_col=0, parse_dates=True).close; q = q[q > -1].loc[:L.last(end)]; return ((q.reindex(q.index.union(idx)).ffill().reindex(idx).shift(1).fillna(0) - .25).clip(lower=0) / 100 / 252)


class World:
    def __init__(s, tax=0., end=None, score=None, minval=2e5, paying=True):
        Z = L.panel(end=end, tax=tax); s.Z = Z; s.el = L.usable(Z, minval); s.dates = Z["P"].index; s.names = np.array(Z["P"].columns)
        if paying: s.el = s.el & payer(Z)
        C = Z["A"]; s.C = C; s.P = dict(dates=s.dates, Of=s.fill(Z["O"]), Cl=C.values, Cf=C.ffill().values); s.C = C; s.co = np.array([L.company(x) for x in s.names]); s.rate = bill(s.dates, end).values
        s.score = score if score is not None else pickle.load(open(os.path.join(L.DATA, f"score_{TAG}.pkl"), "rb"))["score"]; r = np.log(C.ffill()).diff(); s.peer = (1 + (np.exp(r) - 1).where(s.el.shift(1).fillna(False)).mean(axis=1).fillna(0)).cumprod()

    def fill(s, O): return O.where(s.Z["V"].fillna(0) > 0).bfill(limit=10).fillna(s.C.ffill()).values         # on a day without a single trade the order waits for the next one

    def engine(s, name="both", buy=.9, sell=.5, slots=20, w=.025, per_day=4, mask=None, score=None, **k):
        q = (s.score[name] if score is None else score).where(s.el).rank(axis=1, pct=True).values; c = np.nan_to_num(q, nan=-1) >= buy; c = c & mask if mask is not None else c; return dict(cand=c, rank=np.nan_to_num(q, nan=-1.), exit=(np.nan_to_num(q, nan=0.) < sell) & np.isfinite(s.P["Cl"]), regime=None, slots=slots, w=w, per_day=per_day, cap=0, **k)

    def go(s, engines, start=START, side=.002, late=0, rate=True):
        e, i, t, miss = MU.account(s.P, engines, side=side, late=late, start=start, rate=s.rate if rate else None); e = e if isinstance(e, pd.Series) else pd.Series(e, s.dates); i = i if isinstance(i, (pd.DataFrame, pd.Series)) else pd.DataFrame(np.asarray(i).T, s.dates); return e, i, t

    def above(s, t, side=.002):
        """each finished trade after its costs against the average usable paper (no costs) over the same sessions."""
        p = s.peer.values; a = t.d1.values.astype(int); b = t.xo.values.astype(int); ok = b > 0; return pd.Series(np.where(ok, t.net.values - (p[np.where(ok, b, a) - 1] / p[a - 1] - 1), np.nan), t.index)


def payer(Z): paid = (Z["X"] > 0).astype(float).rolling(130, min_periods=1).sum() > 0; young = Z["P"].notna().cumsum() < 130; return paid | young


def row(W, nm, eng, **k):
    e, i, t = W.go(eng, **k); a = W.above(t); d = W.dates[t.d1.values.astype(int)]; print(f"{nm:46s}" + f(e) + " | " + "; ".join(f"{n}: {((d >= s1) & (d <= s2)).sum()/((pd.Timestamp(s2)-pd.Timestamp(s1)).days/365.25):3.0f} a year, {100*(t.net[(d >= s1) & (d <= s2)] > 0).mean():.0f}% won, {100*t.net[(d >= s1) & (d <= s2)].mean():+.2f}%, above {100*a[(d >= s1) & (d <= s2)].mean():+.2f}, in {100*i.loc[s1:s2].iloc[:, 0].mean():.0f}%" for n, s1, s2 in E) + f" | held {np.where(t.xo > 0, t.xo - t.d1, np.nan)[t.xo.values > 0].mean():.0f}", flush=True); return e, i, t


if __name__ == "__main__":
    t0 = time.time(); W = World(); b = (1 + pd.Series(W.rate, W.dates)).cumprod(); print("usable papers a day:", {y: int(W.el.loc[str(y)].sum(1).median()) for y in range(2010, int(W.dates[-1].year) + 1)}); print(f"{'bills':46s}{f(b)}\n{'average usable paper, always owned':46s}{f(W.peer)}")
    for nm in ("simple", "line", "tree", "both"): row(W, f"best tenth, out below the middle: {nm}", [W.engine(nm)])
    for k in (dict(buy=.95), dict(buy=.8), dict(sell=.3), dict(sell=.4), dict(sell=.6), dict(sell=.7), dict(w=.05), dict(per_day=2), dict(slots=10, w=.05)): row(W, f"both, {k}", [W.engine("both", **k)])
    row(W, "both, 0.8% costs", [W.engine("both")], side=.004); row(W, "both, a day late", [W.engine("both")], late=1); keep = W.P["Of"]; W.P["Of"] = W.fill(W.Z["M"]); row(W, "both, filled at the day's average price", [W.engine("both")]); W.P["Of"] = W.fill(W.C); row(W, "both, filled at the next close", [W.engine("both")]); W.P["Of"] = keep
    W5 = World(minval=5e5); row(W5, "both, papers with $0.5m a day", [W5.engine("both")]); W0 = World(paying=False); row(W0, "both, also papers that pay nothing", [W0.engine("both")]); print(f"{time.time()-t0:.0f}s")
