"""Round 108, step 6 (arithmetic on accounts that were already tested): part of the money in the Saudi plan, part in Rebound on US shares. Each part runs its own rule with its own cash.
The shares of the two parts are set back once a year, at the first session of January. Idle money earns nothing. The riyal is fixed to the dollar, so no currency move is included."""
import lab108 as L, size108 as Z, pool107 as P, data107 as D, final107 as F7, numpy as np, pandas as pd, os, sys, pickle
import sim106 as S
sys.path.insert(0, os.path.join(L.HERE, "../r106")); sys.path.insert(0, os.path.join(L.HERE, "../../fable"))
E3 = [("13-19", "2013-01-01", "2019-12-31"), ("20-26", "2020-01-01", "2026-12-23"), ("23-26", "2023-01-01", "2026-12-23"), ("13-26", "2013-01-01", "2026-12-23")]


def mix(parts):
    """parts: [(share, daily account)], idle rest is cash. Set back to the shares every January."""
    X = pd.concat([e for _, e in parts], axis=1, sort=True).ffill(); X = X.loc[max(e.dropna().index[0] for _, e in parts):].ffill(); r = X.pct_change().fillna(0).values; w0 = np.array([s for s, _ in parts]); cash0 = 1 - w0.sum(); v = w0.copy(); c = cash0; o = np.empty(len(X)); y = X.index.year
    for t in range(len(X)):
        if t and y[t] != y[t - 1]: tot = v.sum() + c; v = w0 * tot; c = cash0 * tot
        v = v * (1 + r[t]); o[t] = v.sum() + c
    return pd.Series(o, X.index)


def show(nm, e, ER=E3, wide=66):
    m = np.log(e.loc["2013":]).resample("ME").last().diff().dropna(); w = [S.perf(e, a, b) for _, a, b in ER]; print(f"{nm:{wide}s}" + " ".join(f"{100*p['g']:+5.1f}/{100*p['dd']:4.1f}" for p in w) + f" | growth for 1% of fall {w[-1]['g']/w[-1]['dd']:4.2f} | months won {100*(m>0).mean():2.0f}%, worst {100*m.min():+5.1f}% | Sharpe {m.mean()/m.std()*12**.5:4.2f}")


if __name__ == "__main__":
    q = pd.read_csv(os.path.join(L.HERE, "../r106/r106_equity.csv"), index_col=0, parse_dates=True); print("round 106 accounts:", list(q.columns), q.index[0].date(), q.index[-1].date()); R = {}
    for nm, X in (("all", D.features("us")), ("200", Z.us(200)), ("100", Z.us(100))): W = P.World(["us"], {"us": X}); G = F7.gate(W, D.gauge()); R[nm] = W.go(L.book(W, G), start="2004-01-01")[0].dropna()
    pickle.dump((q, R), open(os.path.join(D.ROOT, "together.pkl"), "wb")); spy = L.X7.fund("SPY", W.dates)
    print(" " * 66 + " ".join(f"{e[0]:>10s}" for e in E3))
    for c in q.columns: show("Saudi: " + c, q[c].dropna())
    for k in R: show(f"US Rebound alone, {k} shares", R[k])
    show("S&P 500 fund", spy); x = pd.concat([q, pd.DataFrame(R)], axis=1, sort=True).ffill().loc["2013":].resample("ME").last().pct_change().dropna(); print("how much they move together (monthly, 1 = the same, 0 = not at all):\n" + x.corr().round(2).to_string())
    for c in q.columns:
        for k in R:
            for s in (.25, .5, .75): show(f"{100*(1-s):.0f}% Saudi ({c}) + {100*s:.0f}% US Rebound ({k})", mix([(1 - s, q[c].dropna()), (s, R[k])]))
