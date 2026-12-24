"""Round 108, step 11 (all data opened by now: US 1980-2026, 39 countries 2004-26). A guard against filling up in the first days of a crash: a cap on the money in calm-weather dips, fewer buys in one wave,
no buys while the whole market is falling hard. What does each cost in normal years, and what would it have saved in 1987, 2008, 2020 and 2025?
US list: the 100 most traded shares; trades at the next close before June 2003 and at the next open after; own weather gauge."""
import lab108 as L, stress108 as ST, size108 as Z, data107 as D, pool107 as P, final107 as F7, numpy as np, pandas as pd, sys, os, pickle
from concurrent.futures import ProcessPoolExecutor
import sim106 as S
E4 = [("80-89", "1980-01-01", "1989-12-31"), ("90-03", "1990-01-01", "2003-12-31"), ("04-12", "2004-01-01", "2012-12-31"), ("13-19", "2013-01-01", "2019-12-31"), ("20-26", "2020-01-01", "2026-12-23"), ("80-26", "1980-01-01", "2026-12-23")]
CR = [("1987", "1987-08-25", "1987-12-31"), ("1998", "1998-07-15", "1998-10-31"), ("2008", "2008-08-15", "2008-12-31"), ("2020", "2020-02-14", "2020-04-15"), ("2025", "2025-02-14", "2025-04-30")]
G_ = {"THE RULE (20 x 5% + 20 x 2.5%, 3 + 2 a day)": {}, "calm half 12 places": dict(slots=12), "calm half 10 places": dict(slots=10), "calm half 8 places": dict(slots=8), "calm half 6 places": dict(slots=6), "10 + 10 places": dict(slots=10, slots2=10), "8 + 8 places": dict(slots=8, slots2=8), "8 + 10 places": dict(slots=8, slots2=10),
      "2 + 1 buys a day": dict(per_day=2, per_day2=1), "1 + 1 buys a day": dict(per_day=1, per_day2=1), "no calm buys while market 5 days < -1": dict(c_and=lambda W, G: W["m5"] > -1), "no calm buys while market 5 days < -1.5": dict(c_and=lambda W, G: W["m5"] > -1.5), "no calm buys while market 5 days < -2": dict(c_and=lambda W, G: W["m5"] > -2), "no calm buys while market 5 days < -3": dict(c_and=lambda W, G: W["m5"] > -3),
      "8 places of 10% + 8 of 5%": dict(slots=8, w=.10, slots2=8, w2=.05), "5 places of 10% + 5 of 5%": dict(slots=5, w=.10, slots2=5, w2=.05), "6 places of 10% + 6 of 5%": dict(slots=6, w=.10, slots2=6, w2=.05), "4 places of 10% + 8 of 5%": dict(slots=4, w=.10, slots2=8, w2=.05), "10 places of 10% + 10 of 5%": dict(slots=10, w=.10, slots2=10, w2=.05), "5 of 10% + 5 of 5%, 1 + 1 a day": dict(slots=5, w=.10, slots2=5, w2=.05, per_day=1, per_day2=1)}


def long_us(n):
    """US 1980-2026 in one calendar: the old files with the $1m line, the new ones with the $20m line, each with its own list of the n most traded."""
    f = os.path.join(Z.KEEP, f"us_long{n}.pkl")
    if os.path.exists(f): return pickle.load(open(f, "rb"))
    a = ST.panel((), 1e6, n, start="1970-01-01", end="2003-12-31"); b = Z.us(n); cut = pd.Timestamp("2003-06-01"); o = {}
    for k in a: o[k] = pd.concat([a[k].loc[:cut - pd.Timedelta(days=1)], b[k].loc[cut:]]) if a[k].ndim == 1 else pd.concat([a[k].loc[:cut - pd.Timedelta(days=1)], b[k].loc[cut:]]).reindex(columns=sorted(set(a[k].columns) | set(b[k].columns)))
    o["el"] = o["el"].fillna(False).astype(bool); o["up"] = o["up"].fillna(False).astype(bool); pickle.dump(o, open(f, "wb")); return o


def lworld(n):
    W = P.World(["us"], {"us": long_us(n)}, start="1978-01-01"); i = int(np.searchsorted(W.dates.values, np.datetime64("2003-06-01"))); W.pan["Of"][:i] = W.pan["Cf"][:i]; return W, np.full((len(W.dates), 1), 9.)
def fall(e, a, b): x = e.loc[a:b]; return 100 * (1 - (x / x.cummax()).min())
def us(a):
    n, k = a; W, F = lworld(n); e, i, t = W.go(L.book(W, F, **G_[k]), start="1980-01-01"); q = [S.perf(e, a, b) for _, a, b in E4]; m = np.log(e.dropna()).resample("ME").last().diff().dropna(); av = np.mean([x["dd"] for x in q[:-1]])
    return f"{k:44s}" + " ".join(f"{100*x['g']:+5.1f}/{100*x['dd']:4.1f}" for x in q) + f" | Sharpe {m.mean()/m.std()*12**.5:4.2f} growth/average fall {q[-1]['g']/av:4.2f} | {len(t)/46.98:3.0f}/y {100*(t.net>0).mean():2.0f}% {100*t.net.mean():+5.2f}% use {100*float(i.loc['1980':].mean()):2.0f}% most {100*float(i.max()):3.0f}% | falls " + " ".join(f"{c}: {fall(e, a, b):4.1f}" for c, a, b in CR)
def world(a): s, k = a; W, G = L.world(s); e, i, t = W.go(L.book(W, G, **G_[k])); return L.line(k, e, t, i)


if __name__ == "__main__":
    if sys.argv[1] == "us":
        n = int(sys.argv[2]); long_us(n); print(f"== US, {n} most traded, 1980-2026\n" + " " * 44 + " ".join(f"{e[0]:>10s}" for e in E4))
        with ProcessPoolExecutor(3) as ex: print("\n".join(ex.map(us, [(n, k) for k in G_])))
    else: L.table(sys.argv[1], {k: v for k, v in G_.items() if "x" not in k or "RULE" in k}, workers=2)
