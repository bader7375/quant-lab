"""Round 128, line 5: Strategy A and rule A in one account.  R128_OPEN=1 R121_OPEN=1 python3 account128.py"""
import os, pickle, numpy as np, pandas as pd, lib128 as L
P = [("2013-19", "2013-01-01", "2019-12-31"), ("2020-26", "2020-01-01", "2026-12-23"), ("2023-26", "2023-01-01", "2026-12-23")]


def path(Pn, T, days, w=.025, top=20, side=.002):
    """daily value of the trades as parts of the account: a purchase takes w of the account of that morning (never more than `top` at once, the bigger payout first), valued at every close, sold at the open of D"""
    T = T.sort_values(["a", "y"], ascending=[True, False]); openp, r, done, held = [], np.zeros(len(Pn["d"])), 0, np.zeros(len(Pn["d"])); by = {k: g for k, g in T.groupby("a")}
    for t in range(1, len(Pn["d"])):
        keep = []
        for a, b, j, n in openp:
            if b == t: r[t] += n * Pn["C"][t - 1, j] * (Pn["O"][t, j] / Pn["C"][t - 1, j] - 1) - n * Pn["O"][t, j] * side; done += 1
            else: r[t] += n * (Pn["C"][t, j] - Pn["C"][t - 1, j]); keep.append((a, b, j, n))
        openp = keep
        for x in by.get(t, pd.DataFrame()).itertuples() if t in by else ():
            if len(openp) >= top: continue
            n = w / Pn["O"][t, x.j]; r[t] += n * (Pn["C"][t, x.j] - Pn["O"][t, x.j]) - w * side; openp.append((t, x.b, x.j, n))
        held[t] = w * len(openp)
    return pd.Series(r, Pn["d"]), done, pd.Series(held, Pn["d"])


def perf(r, a, z): v = (1 + r.loc[a:z]).cumprod(); y = (pd.Timestamp(z) - pd.Timestamp(a)).days / 365.25; return 100 * (v.iloc[-1] ** (1 / y) - 1), 100 * float((1 - v / np.maximum(v.cummax(), 1)).max())


if __name__ == "__main__":
    S = L.saudi(); E = L.events(S); E = E[(E.kind == "assembly") & (E.y >= .02) & (E.date >= "2013")]; X = pickle.load(open(os.path.join(L.TOP, "r107", "saudi_long109.pkl"), "rb")); A = X["A"].pct_change().fillna(0); day = pd.DatetimeIndex(S["d"][(S["d"] >= "2012-12-30") & (S["d"] <= "2026-12-23")]); a = A.groupby(day[np.minimum(day.searchsorted(A.index[A.index <= day[-1]]), len(day) - 1)]).sum() if False else X["A"].reindex(day, method="ffill").pct_change().fillna(0)
    Q = {}; 
    for m in ("kuwait", "qatar", "dubai"): g = L.gulf(m); e = L.events(g, (2, 1), (6, 30)); Q[m] = (g, e[(e.kind == "assembly") & (e.y >= .02) & (e.date >= "2013")])
    def book(w, top, cost=.004, late=0, gulf=False, only=False):
        r, n, h = path(S, L.trade(S, E, 7, 0, late=late), day, w, top, cost / 2); r = r.reindex(day).fillna(0); h = h.reindex(day).fillna(0)
        if gulf:
            for m, (g, e) in Q.items(): q, k, hh = path(g, L.trade(g, e, 7, 0, late=late), day, w, top, cost / 2); q = q.groupby(day[np.minimum(day.searchsorted(q.index), len(day) - 1)]).sum().reindex(day).fillna(0); r = r + q; n += k; h = h + hh.reindex(day, method="ffill").fillna(0)
        return r, n, h
    print(f"{'growth a year / worst fall':74s}" + "".join(f"{p[0]:>16s}" for p in P) + "   trades a year   most money in it"); sh = lambda nm, r, n=None, h=None: print(f"{nm:74s}" + "".join("{:+9.1f} /{:5.1f}".format(*perf(r, *p[1:])) for p in P) + (f"{n/14:12.0f}{100*h.max():16.0f}%" if n is not None else ""))
    sh("Strategy A alone (the live plan)", a); ok = []
    for nm, kw in (("the payout trades alone, 2.5% each, at most 20 at once", dict(w=.025, top=20)), ("the payout trades alone, 5% each, at most 10 at once", dict(w=.05, top=10))): r, n, h = book(**kw); sh(nm, r, n, h)
    for nm, kw in (("Strategy A + payout trades, 2.5% each (line 5)", dict(w=.025, top=20)), ("  with double costs on the payout trades", dict(w=.025, top=20, cost=.008)), ("  bought a day late", dict(w=.025, top=20, late=1)), ("Strategy A + payout trades, 5% each, at most 10", dict(w=.05, top=10)), ("Strategy A + payout trades in Saudi, Kuwait, Qatar and Dubai, 2.5% each", dict(w=.025, top=20, gulf=True)), ("  with double costs on the payout trades", dict(w=.025, top=20, gulf=True, cost=.008)), ("the four markets alone, 2.5% each", dict(w=.025, top=20, gulf=True, only=True))):
        r, n, h = book(**{k: v for k, v in kw.items() if k != "only"}); e = r if kw.get("only") else r + a; sh(nm, e, n, h)
        if "line 5" in nm: ok = [perf(e, *p[1:])[0] > perf(a, *p[1:])[0] and perf(e, *p[1:])[1] <= perf(a, *p[1:])[1] + 1 for p in P]
    print("line 5:", "HOLDS" if all(ok) else "FAILS", ok); r, n, h = book(.025, 20); yr = r.groupby(r.index.year).sum(); print("the Saudi payout trades by year, % of the account at 2.5% each: " + "  ".join(f"{y} {100*v:+.2f}" for y, v in yr.items()))
