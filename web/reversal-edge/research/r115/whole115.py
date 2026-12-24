"""Round 115: the whole account, before and after. Every pot is a tested account; shares are set back each January (together108.mix). Information for your decision, nothing is chosen here.
R114_OPEN=1 python3 whole115.py"""
import os, sys, pickle, json, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r114"))
import lib114 as L, books114 as B, explore114c as C3, explore114d as D4
P = [("2005-08", "2005-01-01", "2008-12-31"), ("2009-12", "2009-01-01", "2012-12-31"), ("2013-19", "2013-01-01", "2019-12-31"), ("2020-26", "2020-01-01", "2026-12-23"), ("2023-26", "2023-01-01", "2026-12-23"), ("2005-26", "2005-01-01", "2026-12-23")]


def mix(parts):
    """parts: [(share, daily account)], the rest is cash without interest; set back to the shares every January (as in rounds 108-111)."""
    X = pd.concat([e for _, e in parts], axis=1, sort=True).ffill(); X = X.loc[max(e.dropna().index[0] for _, e in parts):].ffill(); r = X.pct_change().fillna(0).values; w0 = np.array([s for s, _ in parts]); c0 = 1 - w0.sum(); v = w0.copy(); c = c0; o = np.empty(len(X)); y = X.index.year
    for t in range(len(X)):
        if t and y[t] != y[t - 1]: tot = v.sum() + c; v = w0 * tot; c = c0 * tot
        v = v * (1 + r[t]); o[t] = v.sum() + c
    return pd.Series(o, X.index)


def perf(e, a, b): return B.perf(e.dropna(), a, b)


if __name__ == "__main__":
    assert L.OPEN; R = pickle.load(open(os.path.join(L.BASE, "r114", "rule_open.pkl"), "rb")); d, inv, bill = R["e"].loc["2004-12-31":], R["inv"], R["bill"]; po = pickle.load(open(os.path.join(L.BASE, "r107", "risk111.pkl"), "rb")); reb = {1.5: po[("8 x 7.5% + 20 x 3.75%", .002, 0)][:2], 2: po[("8 x 10% + 20 x 5%", .002, 0)][:2]}; SA = pickle.load(open(os.path.join(L.BASE, "r107", "saudi_long109.pkl"), "rb")); SA = {k: v.loc["2004-12-30":] for k, v in SA.items()}; spy = pd.read_csv(os.path.join(L.BASE, "r113", "funds", "etf", "SPY.csv"), index_col=0, parse_dates=True).adjclose.loc["2004-12-31":"2026-12-23"]
    W = B.World(); T, N = W.el.shape; bl = np.broadcast_to(np.isin(W.grp, ["bond", "muni", "preferred"])[None, :], (T, N)); D5 = W.go([W.engine("both", mask=bl, w=.05)], rate=bill.values); d5, i5 = D5[0].loc["2004-12-31":], D5[1].iloc[:, 0]
    rb = {s: D4.pot(*reb[s], bl=bill) for s in reb}; st = {s: D4.pot(*reb[s], d, inv, bill) for s in reb}; rows = [("S&P 500 fund", spy), ("LIVE: Strategy A alone", SA["A"]), ("Rebound 100 x1.5, rest in bills", rb[1.5]), ("the discount book, 20 x 2.5%, rest in bills", d), ("the discount book, 20 x 5%, rest in bills", d5), ("half Rebound x1.5, half discount book", mix([(.5, rb[1.5]), (.5, d)])), ("half Rebound x1.5, half discount book 5%", mix([(.5, rb[1.5]), (.5, d5)])), ("discount book inside Rebound x1.5's pot (failed line 6)", st[1.5]), None,
        ("half A, half discount book", mix([(.5, SA["A"]), (.5, d)])), ("half A, half discount book 5%", mix([(.5, SA["A"]), (.5, d5)])), ("half A, quarter Rebound x1.5, quarter discount book", mix([(.5, SA["A"]), (.25, rb[1.5]), (.25, d)])), ("half A, quarter Rebound x1.5, quarter discount book 5%", mix([(.5, SA["A"]), (.25, rb[1.5]), (.25, d5)])), None,
        ("careful: half A + Leaders 50%, half Rebound x1.5 (bills)", mix([(.5, SA["L50"]), (.5, rb[1.5])])), ("careful, US half shared with the discount book", mix([(.5, SA["L50"]), (.25, rb[1.5]), (.25, d)])), ("careful, US half shared with the discount book 5%", mix([(.5, SA["L50"]), (.25, rb[1.5]), (.25, d5)])), ("careful, a third each", mix([(1 / 3, SA["L50"]), (1 / 3, rb[1.5]), (1 / 3, d5)])), None,
        ("bold: half A + Leaders 75%, half Rebound x2 (bills)", mix([(.5, SA["L75"]), (.5, rb[2])])), ("bold, US half shared with the discount book 5%", mix([(.5, SA["L75"]), (.25, rb[2]), (.25, d5)])), ("bold, a third each", mix([(1 / 3, SA["L75"]), (1 / 3, rb[2]), (1 / 3, d5)]))]
    print(f"{'growth a year / worst fall, %':62s}" + "".join(f"{n:>13s}" for n, _, _ in P) + "   growth per point of fall, 2005-26"); out = {}
    for r in rows:
        if r is None: print(); continue
        q = [perf(r[1], a, b) for _, a, b in P]; out[r[0]] = [[round(x["g"], 4), round(x["dd"], 4)] for x in q]; print(f"{r[0]:62s}" + "".join(f"{100*x['g']:+7.1f}/{100*x['dd']:4.1f} " for x in q) + f"     {q[-1]['g']/q[-1]['dd']:.2f}")
    wk = pd.DataFrame({"A": SA["A"], "Leaders 50": SA["L50"], "Rebound": rb[1.5], "discount": d5, "S&P 500": spy}).ffill().loc["2005":].resample("W-FRI").last().pct_change().dropna(); print("\nweekly links 2005-26\n" + wk.corr().round(2).to_string()); json.dump(out, open(os.path.join(HERE, "whole115.json"), "w"), indent=1)
