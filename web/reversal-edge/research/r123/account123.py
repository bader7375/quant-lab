"""Round 123: before and after for whole accounts, information only (the exam's line 6 is in exam123).   R114_OPEN=1 python3 account123.py"""
import turn123 as T, exam123 as E, lib114 as L, os, sys, json, pickle, numpy as np, pandas as pd
[sys.path.insert(0, os.path.join(L.HERE, x)) for x in ("../r115", "../r120")]
P = [("05-12", "2005-01-01", "2012-12-31"), ("13-19", "2013-01-01", "2019-12-31"), ("20-26", "2020-01-01", "2026-12-23"), ("23-26", "2023-01-01", "2026-12-23"), ("05-26", "2005-01-01", "2026-12-23")]
if __name__ == "__main__":
    import explore114c as C3, explore114d as D4, whole115 as W5, promise120 as PR
    D = T.Data(); Y = T.years(D); bill = C3.bill(D.d).reindex(D.d).ffill().fillna(0).values; zero = bill * 0; b = pd.Series(bill, D.d); X = PR.engines(); st = "2004-12-31"
    pot, inv = E.account(D, Y, bill); pot0, _ = E.account(D, Y, zero); hard0, _ = E.account(D, T.years(D, side=.004, late=1), zero, side=.004); alone = lambda e: e.loc[st:] / e.loc[st:].iloc[0]
    F = {f: pd.read_csv(os.path.join(L.BASE, "r114", "fof", f + ".csv"), index_col=0, parse_dates=True) for f in ("PCEF", "XMPT")}; lz = pd.Series(0., D.d)
    for y, v in Y.iterrows():
        w = [f for f in F if F[f].index[0] < D.d[v.a]]
        for f in w:
            d = F[f].reindex(D.d); k = (d.adjclose / d.close); o, c = (d.open * k).values, d.adjclose.ffill().values; path = np.r_[c[v.a:v.b], o[v.b] * .998] / (o[v.a] * 1.002); lz.iloc[v.a:v.b + 1] += np.diff(np.log(np.r_[1., path])) / len(w)
    lazy0 = np.exp(lz.cumsum())
    def beside(e, q, share): z = pd.concat([e, q], axis=1, sort=True).ffill().loc[st:].bfill().pct_change().fillna(0); return (1 + z.iloc[:, 0] + share * z.iloc[:, 1]).cumprod()          # the waiting money of an account, `share` of it, in the basket
    A = {"live: Strategy A alone": X["A"], "Strategy A, 90% of the money in the January basket for five weeks": beside(X["A"], pot0, .9), "Strategy A, 50% of the money in it": beside(X["A"], pot0, .5), "Strategy A, 90% in the two-order version (from 2010)": beside(X["A"], lazy0, .9), "the basket alone, nothing earned between": alone(pot0), "the same at 0.8% costs and a day late": alone(hard0), "the two-order version alone (from 2010)": alone(lazy0), "the basket, bills between": alone(pot), "bills alone": (1 + b.loc[st:]).cumprod()}
    R = pickle.load(open(os.path.join(L.BASE, "r107", "risk111.pkl"), "rb")); e, i = R[("8 x 7.5% + 20 x 3.75%", .002, 0)][:2]; u0, u1 = D4.pot(e, i, bl=b), D4.pot(e, i, pot, inv, b); A["careful: half A + Leaders 50%, half Rebound x1.5"] = W5.mix([(.5, X["L50"]), (.5, u0)]); A["careful, with the January basket"] = W5.mix([(.5, X["L50"]), (.5, u1)])
    o = {}; print(f"{'growth a year / worst fall':70s}" + "".join(f"{p:>13s}" for p, *_ in P))
    for k, x in A.items(): o[k] = [[round(float(W5.perf(x, a, z)[q]), 5) for q in ("g", "dd")] for _, a, z in P]; print(f"  {k:68s}" + "".join(f"{100*g:+7.1f}/{100*d:4.1f} " for g, d in o[k]))
    Q = [q for q in P if q[0] != "05-12"]; o["grid"] = {nm: [[[round(float(W5.perf(beside(X["A"], q, s / 10), a, z)[k]), 5) for k in ("g", "dd")] for _, a, z in Q] for s in range(10)] for nm, q in (("forty", pot0), ("two", lazy0))}          # shares of the waiting money from 0 to 90%, for the page's slider
    print("share of the waiting money, 2020-26 (forty funds):", [f"{10*s}%: {100*g[1][0]:+.1f}/{100*g[1][1]:.1f}" for s, g in enumerate(o["grid"]["forty"])]); print("share of the year the money is at work:", round(100 * float((inv.loc["2005":] > 0).mean()), 1), "% of the sessions"); json.dump(o, open(os.path.join(L.HERE, "../r123/account123.json"), "w"), indent=0)
