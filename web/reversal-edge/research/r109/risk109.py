"""Round 109, after the exam: what following the capped rule feels like, and what could break it. US 1972-2026 as one account: closed years 1972-79 (next close), 1980 to May 2003 (next close), then the next open.
python3 risk109.py make | show"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../r108"))
import lab108 as L, guard108 as G8, exam109 as X9, stress108 as ST, data107 as D, clean107 as CL, pool107 as P, numpy as np, pandas as pd, pickle, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
import sim106 as S
TAG = os.environ.get("REB", "109"); F = os.path.join(D.ROOT, f"risk{TAG}.pkl");        # REB=111: the same questions for the complete list of round 111 (r111/risk111.py)
K = {"8 x 5% + 20 x 2.5%": dict(slots=8), "8 x 7.5% + 20 x 3.75%": dict(slots=8, w=.075, w2=.0375), "8 x 10% + 20 x 5%": dict(slots=8, w=.10, w2=.05)}
COST = (.002, .0005, .004, .0075); END = "2026-12-23"
E = [("72-79", "1972-01-01", "1979-12-31"), ("80-89", "1980-01-01", "1989-12-31"), ("90-99", "1990-01-01", "1999-12-31"), ("00-09", "2000-01-01", "2009-12-31"), ("10-19", "2010-01-01", "2019-12-31"), ("20-26", "2020-01-01", END), ("72-26", "1972-01-01", END)]


def job(a):
    k, c, late = a; o = []
    for W, st, en in ((WA, "1972-01-01", "1979-12-31"), (WB, "1980-01-01", END)): e, i, t = W.go(L.book(W, np.full((len(W.dates), 1), 9.), **K[k]), side=c, late=late, start=st, end=en); t = t.copy(); t["buy"] = W.dates[t.d1.values]; t["out"] = [W.dates[x] if x > 0 else pd.NaT for x in t.xo]; t["stock"] = [W.names[j] for j in t.j]; o.append((e, i, t))
    r = pd.concat([o[0][0].loc["1972":"1979"].pct_change().fillna(o[0][0].loc["1972":].iloc[0] - 1), o[1][0].loc["1980":].pct_change().fillna(o[1][0].loc["1980":].iloc[0] - 1)]); return a, (1 + r).cumprod(), pd.concat([o[0][1].loc["1972":"1979"], o[1][1].loc["1980":]]), pd.concat([o[0][2], o[1][2]])[["stock", "buy", "out", "net", "w", "k"]].reset_index(drop=True)


if __name__ == "__main__":
    if sys.argv[1] == "make":
        WA = X9.world("us70"); WB, _ = G8.lworld(100)
        with ProcessPoolExecutor(3, mp_context=mp.get_context("fork")) as ex: R = {a: (e, i, t) for a, e, i, t in ex.map(job, [(k, c, 0) for k in K for c in COST] + [(k, .002, 1) for k in K])}
        pickle.dump(R, open(F, "wb")); print(len(R), "accounts")
    else:
        R = pickle.load(open(F, "rb")); g = CL.read(os.path.join(D.ROOT, "bench/GSPC.csv")).close; v = CL.read(os.path.join(D.ROOT, "bench/VFINX.csv")); kk, _ = CL.fix(v); v = v.close * kk; x = pd.concat([g.pct_change().loc["1972":"1979"], v.pct_change().loc["1980":END].fillna(0)]).fillna(0); fund = (1 + x).cumprod(); pickle.dump(fund, open(os.path.join(D.ROOT, "fund109.pkl"), "wb"))
        f = lambda e: " ".join(f"{100*S.perf(e, a, b)['g']:+5.1f}/{100*S.perf(e, a, b)['dd']:4.1f}" for _, a, b in E)
        def feel(e):
            m = e.resample("ME").last(); mm = m.pct_change().dropna(); y12 = (m / m.shift(12) - 1).dropna(); y36 = ((m / m.shift(36)) ** (1 / 3) - 1).dropna(); y = e.resample("YE").last().pct_change().dropna(); d = e / e.cummax() - 1; u = (d < 0).astype(int); run = u.groupby((u == 0).cumsum()).cumsum(); lw = run.idxmax(); return f"worst month {100*mm.min():+.1f}%, worst 12 months {100*y12.min():+.1f}%, 12-month windows with a loss {100*(y12 < 0).mean():.0f}%, worst 3 years {100*y36.min():+.1f}% a year, losing years {(y < 0).sum()} of {len(y)} (worst {100*y.min():+.1f}% in {y.idxmin().year}), longest wait for a new top {run.max()/252:.1f} years (until {lw.date()})"
        print(" " * 58 + " ".join(f"{e[0]:>10s}" for e in E))
        for (k, c, late), (e, i, t) in R.items(): print(f"{k:24s} costs {200*c:.1f}%{' one more day late' if late else '':18s}       " + f(e) + (f" | {len(t)/54.98:.0f} trades a year, {100*(t.net > 0).mean():.0f}% won, mean {100*t.net.mean():+.2f}%, in use {100*float(i.mean()):.0f}% (most {100*float(i.max()):.0f}%)" if c == .002 and not late else ""))
        print(f"{'S&P 500 (index to 1979, fund with dividends after)':58s}" + f(fund)); print()
        for k in K: print(f"{k:24s} {feel(R[(k, .002, 0)][0])}")
        print(f"{'S&P 500':24s} {feel(fund)}"); print()
        e, i, t = R[("8 x 5% + 20 x 2.5%", .002, 0)]; dts = e.index
        for nm, q in (("without its 10 best trades", t.drop(t.net.nlargest(10).index)), ("without its 50 best trades", t.drop(t.net.nlargest(50).index)), ("without its best 1%", t[t.net < t.net.quantile(.99)]), ("without the best share", t[t.stock != t.groupby("stock").apply(lambda z: (z.net * z.w).sum()).idxmax()])): print(f"{nm:32s} {len(q)} trades, mean {100*q.net.mean():+.2f}% (all: {len(t)}, {100*t.net.mean():+.2f}%); money made {100*(q.net*q.w).sum():+.0f} against {100*(t.net*t.w).sum():+.0f} points")
        s = t.assign(m=t.net * t.w).groupby("stock").m.agg(["sum", "size"]).sort_values("sum"); print(f"shares traded: {len(s)}, of which {100*(s['sum'] > 0).mean():.0f}% made money; most helpful: " + ", ".join(f"{a[3:]} {100*b:+.1f}" for a, b in s["sum"].tail(6)[::-1].items()) + " | most harmful: " + ", ".join(f"{a[3:]} {100*b:+.1f}" for a, b in s["sum"].head(6).items()))
        h = (t.out - t.buy).dt.days; print(f"days held (calendar): middle {h.median():.0f}, longest {h.max():.0f}; winners {100*t.net[t.net > 0].mean():+.1f}% on average, losers {100*t.net[t.net <= 0].mean():+.1f}%; worst trade {100*t.net.min():+.0f}%; trades below -20%: {(t.net < -.2).sum()} of {len(t)}")
        n = t.groupby(t.buy.dt.to_period("W")).size(); wk = pd.period_range(t.buy.min(), t.buy.max(), freq="W"); print(f"weeks with a buy: {100*len(n)/len(wk):.0f}%; longest gap between buys {t.buy.sort_values().diff().dt.days.max()} days"); print()
        # bankruptcies: a share of the bad-weather trades (and a few calm ones) ends at zero
        P0 = e.pct_change().fillna(0); ei = pd.Series(range(len(dts)), dts)
        for k in K:
            e, i, t = R[(k, .002, 0)]; base = e.pct_change().fillna(0).values; xi = np.array([ei.get(o, len(dts) - 1) if pd.notna(o) else len(dts) - 1 for o in t.out]); bi = ei.reindex(t.buy).values.astype(int); lev = e.values
            for p1, p0 in ((.01, 0), (.02, 0), (.01, .002), (.02, .005)):
                G, DD = [], []
                for z in range(60):
                    rng = np.random.default_rng(z); hit = rng.random(len(t)) < np.where(t.k == 1, p1, p0); r = base.copy()
                    for q in np.flatnonzero(hit): r[xi[q]] -= t.w.values[q] * (1 + t.net.values[q]) * lev[max(bi[q] - 1, 0)] / lev[max(xi[q] - 1, 0)]
                    s1 = pd.Series((1 + r).cumprod(), dts); w = S.perf(s1, *E[-1][1:]); G.append(w["g"]); DD.append(w["dd"])
                print(f"{k:24s} {100*p1:.0f}% of bad-weather and {100*p0:.1f}% of calm trades end at zero (60 draws): growth 1972-2026 {100*np.median(G):+.1f}% (worst draw {100*min(G):+.1f}), worst fall {100*np.median(DD):.1f}% (worst draw {100*max(DD):.1f})")
