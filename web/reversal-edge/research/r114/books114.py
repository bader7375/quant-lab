"""Round 114: the gap score as an account (round 106's engine: signals in the evening, next open, 0.2% a side, free money earns nothing).  Design years unless R114_OPEN=1.
python3 books114.py explore"""
import lib114 as L, numpy as np, pandas as pd, pickle, os, sys, json
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(L.HERE, "../r106")); import multi106 as MU
TAG = "open" if L.OPEN else "design"; E = [("05-07", "2005-01-01", "2007-12-31"), ("08-12", "2008-01-01", "2012-12-31"), ("13-19", "2013-01-01", "2019-12-31")] + ([("20-26", "2020-01-01", "2026-12-23"), ("23-26", "2023-01-01", "2026-12-23")] if L.OPEN else [])
RULE = dict(buy=.95, sell=.50, slots=20, w=.05, per_day=4, cap=0)


def perf(e, a, b):
    s = e.loc[:b].dropna(); q = s.loc[a:]
    if len(q) < 20: return dict(g=np.nan, dd=np.nan)
    k = s.index.get_loc(q.index[0]); q = s.iloc[max(0, k - 1):]; y = (q.index[-1] - q.index[0]).days / 365.25; return dict(g=(q.iloc[-1] / q.iloc[0]) ** (1 / y) - 1, dd=float((1 - q / q.cummax()).max()))
f = lambda e, E_=None: "  ".join(f"{n} {100*p['g']:+5.1f}/{100*p['dd']:4.1f}" for n, p in ((n, perf(e, a, b)) for n, a, b in (E_ or E)))


class World:
    def __init__(s, tax=0., end=None, score=None):
        Z = L.panel(end=end, tax=tax); s.Z = Z; s.el = L.usable(Z); s.dates = Z["P"].index; s.names = np.array(Z["P"].columns); C = Z["A"]; O = Z["O"].where(C.notna()); s.P = dict(dates=s.dates, Of=O.values, Cl=C.values, Cf=C.ffill().values); s.O = O; s.C = C; s.grp = np.array([L.GROUP.get(x) for x in s.names])
        s.score = score if score is not None else pickle.load(open(os.path.join(L.BASE, "r114", f"score_{TAG}.pkl"), "rb"))["score"]; r = np.log(C.ffill()).diff(); s.peer = (1 + (np.exp(r) - 1).where(s.el.shift(1).fillna(False)).mean(axis=1).fillna(0)).cumprod(); m = np.log(Z["spy"]).diff(); sd = m.rolling(60, min_periods=40).std(); s.us = (m.rolling(60, min_periods=48).sum() / (sd.shift(60) * np.sqrt(60))).fillna(-9).values
        k = (np.exp(r) - 1).where(s.el.shift(1).fillna(False)).mean(axis=1).fillna(0); lk = np.log1p(k); sk = lk.rolling(60, min_periods=40).std(); s.own = (lk.rolling(60, min_periods=48).sum() / (sk.shift(60) * np.sqrt(60))).fillna(-9).values

    def engine(s, name="both", mask=None, regime=None, score=None, **k):
        r = {**RULE, **k}; q = (s.score[name] if score is None else score).where(s.el).rank(axis=1, pct=True).values; c = np.nan_to_num(q, nan=-1) >= r["buy"]; c = c & mask if mask is not None else c; x = (np.nan_to_num(q, nan=0.) < r["sell"]) & np.isfinite(s.P["Cl"])
        if regime is not None and r.get("leave", True): x = x | ~regime[:, None]
        return dict(cand=c, rank=np.nan_to_num(q, nan=-1.), exit=x, regime=regime, slots=r["slots"], w=r["w"], per_day=r["per_day"], cap=r["cap"])

    def go(s, engines, start="2005-01-01", side=.002, late=0, rate=None):
        e, i, t, miss = MU.account(s.P, engines, side=side, late=late, start=start, rate=rate); e = e if isinstance(e, pd.Series) else pd.Series(e, s.dates); i = i if isinstance(i, (pd.DataFrame, pd.Series)) else pd.DataFrame(np.asarray(i).T, s.dates); return e, i, t

    def above(s, t):
        """each finished trade against the average usable fund over the same sessions (before costs on both sides the same)."""
        p = s.peer.values; a = t.d1.values.astype(int); b = t.xo.values.astype(int); ok = b > 0; return pd.Series(np.where(ok, t.net.values + .004 - (p[np.where(ok, b, a) - 1] / p[a - 1] - 1), np.nan), t.index)


def row(W, nm, eng, **k):
    e, i, t = W.go(eng, **k); a = W.above(t); d = W.dates[t.d1.values.astype(int)]; yrs = (W.dates[-1] - pd.Timestamp("2005-01-01")).days / 365.25; o = f"{nm:44s}" + f(e) + f" | {len(t)/yrs:4.0f} trades a year, {100*(t.net > 0).mean():.0f}% won, {100*t.net.mean():+.2f}%, held {np.where(t.xo > 0, t.xo - t.d1, np.nan)[t.xo.values > 0].mean():.0f}, above peers after costs " + " ".join(f"{n} {100*(a[(d >= s1) & (d <= s2)].mean() - .004):+.2f}%" for n, s1, s2 in E); print(o, flush=True); return e, i, t


if __name__ == "__main__":
    W = World(); print("average of all usable funds (no costs)      " + f(W.peer.loc["2004-12-31":])); print("S&P 500 fund                                " + f(W.Z["spy"].loc["2004-12-31":])); calm = W.us > -.59; own = W.own > -.59; bondish = np.isin(W.grp, ["bond", "muni", "preferred"])[None, :]
    for nm in ("simple", "line", "tree", "both"): row(W, f"score {nm}", [W.engine(nm)])
    for k in (dict(buy=.90), dict(buy=.975), dict(sell=.3), dict(sell=.7), dict(sell=.8), dict(slots=10, w=.1), dict(slots=30, w=.0333), dict(cap=20), dict(cap=40)): row(W, f"both, {k}", [W.engine("both", **k)])
    row(W, "both, only bond-like funds", [W.engine("both", mask=np.broadcast_to(bondish, W.el.shape))]); row(W, "both, only share funds", [W.engine("both", mask=np.broadcast_to(~bondish, W.el.shape))])
    row(W, "both, out when US shares are in a storm", [W.engine("both", regime=calm)]); row(W, "both, no new buys in a storm", [W.engine("both", regime=calm, leave=False)]); row(W, "both, out when the funds are in a storm", [W.engine("both", regime=own)]); row(W, "both, no new buys when funds in a storm", [W.engine("both", regime=own, leave=False)])
    row(W, "both, 0.8% costs", [W.engine("both")], side=.004); row(W, "both, a day late", [W.engine("both")], late=1)
