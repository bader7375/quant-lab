"""Round 116 A: the discount rebound (r114, untouched) with a crash protection: SH, the fund that moves against the S&P 500.
R114_OPEN=1 python3 hedge116.py [open]          design years; with the word open also 2020-26 (already opened for this rule: information)"""
import os, sys, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "../r114"), os.path.join(HERE, "../edge26")]
import lib114 as L, books114 as B, explore114c as C3, yf
OPEN = "open" in sys.argv; E = [("2007-12", "2007-01-01", "2012-12-31"), ("2013-19", "2013-01-01", "2019-12-31")] + ([("2020-26", "2020-01-01", "2026-12-23"), ("2023-26", "2023-01-01", "2026-12-23")] if OPEN else [])


def sh():
    d = os.path.join(L.BASE, "r116"); p = os.path.join(d, "SH.csv")
    if not os.path.exists(p): yf.daily("SH", d)
    q = pd.read_csv(p, index_col=0, parse_dates=True); a = q["adj"] / q["close"] if "adj" in q else q["adjclose"] / q["close"]; return q["open"] * a, q["close"] * a


def overlay(e, want, O, C, bill, cost=.001, gap=.01):
    """e: the rule's own account. want: share of the pot in SH wished at each close. The change is made at the next open. SH is paid from the money that waits in bills."""
    r = e.pct_change().fillna(0).values; on = (O / C.shift(1) - 1).values; day = (C / O - 1).values; w = np.nan_to_num(want.values); ok = np.isfinite(on) & np.isfinite(day); v = np.ones(len(e)); h = 0.; todo = None; H = np.zeros(len(e)); n = 0; turn = 0.
    for t in range(1, len(e)):
        g = r[t]
        if ok[t]:
            g += h * (on[t] - bill[t]); x = h * (1 + on[t])
            if todo is not None: g -= cost * abs(todo - x); turn += abs(todo - x); n += 1; x = todo
            g += x * day[t]; h = x * (1 + day[t]) / (1 + g)
        v[t] = v[t - 1] * (1 + g); todo = w[t] if ok[t] and abs(w[t] - h) > gap else None; H[t] = h
    return pd.Series(v, e.index), pd.Series(H, e.index), n, turn


def storm(ms):
    o = np.zeros(len(ms), bool); s = False
    for i, x in enumerate(ms): s = x <= -1.18 if not s else x <= -.59; o[i] = s
    return o


if __name__ == "__main__":
    W = B.World(); T, N = W.el.shape; bl = np.isin(W.grp, ["bond", "muni", "preferred"]); bill = C3.bill(W.dates).values; e, inv, t = W.go([W.engine("both", mask=np.broadcast_to(bl[None, :], (T, N)), w=.025)], rate=bill); inv = inv.iloc[:, 0] if isinstance(inv, pd.DataFrame) else inv; inv = inv.reindex(W.dates).fillna(0)
    m = W.Z["spy"].pct_change(); el = W.el.shift(1).fillna(False); rf = W.C.ffill().pct_change(); av = rf.loc[:, bl].where(el.loc[:, bl]).mean(axis=1); O, C = (x.reindex(W.dates) for x in sh()); slope = lambda x, n: (x.rolling(n, min_periods=n * 3 // 4).cov(m) / m.rolling(n, min_periods=n * 3 // 4).var()).clip(0, 1)
    Hd = np.zeros((T, N), bool)
    for x in t.itertuples(): Hd[int(x.d1):(int(x.xo) if x.xo > 0 else T), int(x.j)] = True
    own = pd.DataFrame({j: slope(rf.iloc[:, j], 120) for j in np.flatnonzero(Hd.any(0))}); hd = pd.DataFrame(Hd[:, own.columns], W.dates, own.columns); own = own.where(hd).mean(axis=1).fillna(0); b = {n: slope(av, n) for n in (60, 120, 250)}; st = pd.Series(storm(W.us), W.dates)
    e = e.loc["2005-01-01":]; ix = e.index; q = lambda s: s.reindex(ix); P = lambda s: "  ".join(f"{n} {100*p['g']:+5.1f}/{100*p['dd']:4.1f} ({p['g']/p['dd']:.2f})" for n, p in ((n, B.perf(s, a, z)) for n, a, z in E)); bi = pd.Series(bill, W.dates).reindex(ix).values
    print(f"slope of the average fund on the S&P 500 (120 sessions): " + ", ".join(f"{d} {b[120].asof(d):.2f}" for d in ("2007-06-29", "2008-08-29", "2008-12-31", "2009-12-31", "2015-12-31", "2019-12-31")) + (f", 2020-02-19 {b[120].asof('2020-02-19'):.2f}, 2020-03-31 {b[120].asof('2020-03-31'):.2f}, 2026-12-23 {b[120].iloc[-1]:.2f}" if OPEN else "")); print("growth a year / worst fall (growth per point of fall)\n" + f"{'without protection':52s}" + P(e))
    for nm, w in (("THE PLAN: slope of 120 sessions", b[120] * inv), ("slope of 60 sessions", b[60] * inv), ("slope of 250 sessions", b[250] * inv), ("half of it", .5 * b[120] * inv), ("slope of the held funds themselves", own * inv), ("only while the US market is in a storm", (b[120] * inv).where(st, 0)), ("only while it is not in a storm", (b[120] * inv).where(~st, 0)), ("a full 1 x the funds", inv)):
        v, H, n, tu = overlay(e, q(w), q(O), q(C), bi); print(f"{nm:52s}{P(v)}   | on average {100*H.loc['2007':'2019'].mean():.0f}% of the pot in SH, {n/((ix[-1]-ix[0]).days/365.25):.0f} orders a year")
    v, H, n, tu = overlay(e, q(b[120] * inv), q(O), q(C), bi)
    for a, z in (("2007-06-01", "2007-08-31"), ("2008-09-02", "2008-10-10"), ("2008-10-13", "2009-03-09"), ("2009-03-09", "2009-06-30"), ("2011-07-22", "2011-08-08"), ("2015-08-17", "2015-08-25"), ("2018-12-03", "2018-12-24")) + ((("2020-02-20", "2020-03-18"), ("2020-03-18", "2020-05-08"), ("2022-01-03", "2022-10-14")) if OPEN else ()): print(f"  {a} to {z}: S&P {100*(W.Z['spy'].asof(z)/W.Z['spy'].asof(a)-1):+.1f}%, the rule {100*(e.asof(z)/e.asof(a)-1):+.1f}%, with protection {100*(v.asof(z)/v.asof(a)-1):+.1f}%")
