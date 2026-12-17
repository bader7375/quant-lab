"""Round 104 exploration, DESIGN YEARS ONLY: the live panel is cut at 2019-12-31 before anything is computed; the library covers
2004-12 (price only). Descriptive: which trend entries and exits work, and do profitable companies (dividend payers) trend better?
Usage: RE_WORK=<work> python3 explore104.py [part]   (part: base | shadow | book | all)"""
import sys, numpy as np, pandas as pd
import r104data as D, trendsim as TS
PART = sys.argv[1] if len(sys.argv) > 1 else "all"
LIVE = [("2013-19", "2013-01-01", "2019-12-31"), ("2013-16", "2013-01-01", "2016-12-31"), ("2017-19", "2017-01-01", "2019-12-31")]
OLD = [("2004-12", "2004-01-01", "2012-12-31"), ("2004-08", "2004-01-01", "2008-12-31"), ("2009-12", "2009-01-01", "2012-12-31")]


def sets(B, X):
    C = X["C"]; base = B.EL & (X["nb"] >= 250) & np.isfinite(C)
    U = {"all": base}
    if X["has_div"]: U.update(paid=base & X["paid"], steady=base & X["steady"], nonpay=base & ~X["paid"])
    up = C > X["sma200"]
    prev = lambda a: np.vstack([np.zeros((1, a.shape[1]), bool), a[:-1]])
    st = (X["sma50"] > X["sma200"]) & (C > X["sma50"])
    E = {"B55": (C >= X["hi55"]) & up, "B120": (C >= X["hi120"]) & up, "B250": (C >= X["hi250"]) & up, "XMA": st & ~prev(st)}
    return U, E


def eqw(B, mask):
    """equal-weight daily return of the stocks in `mask` at the previous close (no costs): the plain tilt, no trend timing."""
    r = B.r.values; m = np.vstack([np.zeros((1, B.N), bool), mask[:-1]]); x = np.where(m & np.isfinite(r), r, np.nan)
    rr = np.nanmean(np.where(m, np.expm1(np.nan_to_num(x)), np.nan), axis=1)
    return pd.Series(np.cumprod(1 + np.nan_to_num(rr)), index=B.dates)


def main():
    eras = [("live", D.live(end="2019-12-31"), LIVE)] + [("old", D.old(), OLD)]
    for nm, (B, X), P in eras:
        U, E = sets(B, X); print(f"\n######## {nm}: {B.dates[0].date()} .. {B.dates[-1].date()}, {B.N} stocks")
        if PART in ("base", "all"):
            print("\n# plain equal-weight holding of each group (daily rebalanced, no costs, no timing): growth a year / worst fall")
            for u, m in U.items():
                eq = eqw(B, m); print(f"  {u:7s}", " | ".join(f"{p}: {TS.perf(eq, a, b)['g']:+.1%} / {TS.perf(eq, a, b)['dd']:.0%}" for p, a, b in P))
            m = U["all"]; print("  members a day (mean):", {u: int(np.mean(v.sum(1)[np.searchsorted(B.dates, pd.Timestamp(P[0][1])):])) for u, v in U.items()})
        if PART in ("shadow", "all"):
            print("\n# every signal as its own trade (no slots), 0.4% round trip: trades | win | avg | held, by period")
            for en, sig in E.items():
                for ex, kw in (("ATR3", dict(exit_kind="atr", k_atr=3.0)), ("ATR5", dict(exit_kind="atr", k_atr=5.0)), ("MA100", dict(exit_kind="ma", ma_key="sma100"))):
                    for u, m in U.items():
                        tr = TS.shadow(B, X, sig & m, **kw, start=P[0][1])
                        s_ = []
                        for p, a, b in P:
                            q = TS.tstats(tr, B, a, b); s_.append(f"{p} {q['n']:4d} {q['win']:4.0%} {q['avg']:+6.1%} {q['held']:4.0f}" if q["n"] else f"{p}  n=0")
                        print(f"  {en:5s} {ex:6s} {u:7s} | " + " | ".join(s_))
        if PART in ("book", "all"):
            print("\n# the book: 20 positions of 5%, up to 3 buys a day, lowest volatility first; idle money earns nothing")
            rk = -np.nan_to_num(X["vol"], nan=9)
            for en in ("B55", "B120", "B250"):
                for ex, kw in (("ATR3", dict(exit_kind="atr", k_atr=3.0)), ("ATR5", dict(exit_kind="atr", k_atr=5.0)), ("MA100", dict(exit_kind="ma", ma_key="sma100"))):
                    for u in [k for k in ("all", "paid", "steady") if k in U]:
                        for rg, reg in (("-", None), ("notstorm", X["wx"] <= 1), ("idx>200", X["idx_up200"])):
                            eq, inv, tr = TS.simulate(B, X, E[en] & U[u], rk, **kw, regime=reg, start=P[0][1])
                            print(f"  {en:5s} {ex:6s} {u:7s} {rg:8s} | " + " || ".join(f"{p} {TS.fmt(TS.row(eq, inv, tr, B, a, b))}" for p, a, b in P[:1]))
                            print(f"  {'':31s} | " + " || ".join(f"{p} {TS.perf(eq, a, b)['g']:+.1%} DD {TS.perf(eq, a, b)['dd']:.1%}" for p, a, b in P[1:]))


if __name__ == "__main__":
    main()
