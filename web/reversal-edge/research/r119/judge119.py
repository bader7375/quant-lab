"""Round 119: the blends against today's recipe.   R112_OPEN=1 python3 judge119.py [open]   (the switch only lets round 112's loader read its tables; without "open" nothing after 2019 is judged)"""
import os, sys, pickle, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, x)) for x in ("../r106", "../r112")]
import lib112 as L
OPEN = "open" in sys.argv; MOD = os.path.join(L.ROOT, "model"); PS = [("13-16", "2013-01-01", "2016-12-31"), ("17-19", "2017-01-01", "2019-12-31")]; PU = [("94-03", "1994-01-01", "2003-12-31"), ("04-12", "2004-01-01", "2012-12-31"), ("13-19", "2013-01-01", "2019-12-31"), ("94-19", "1994-01-01", "2019-12-31")]; NEW = [("20-26", "2020-01-01", "2026-12-31"), ("23-26", "2023-01-01", "2026-12-31")]
rk = lambda x: pd.DataFrame(x).rank(axis=1, pct=True).values; O = {}
for mk, PP in (("sa", PS + (NEW if OPEN else [])), ("us", PU + (NEW if OPEN else []))):
    B = L.load(mk); T = pickle.load(open(f"{MOD}/{mk}_pred.pkl", "rb"))["M0"]; Q = pickle.load(open(f"{MOD}/{mk}_pred119{'_open' if OPEN else ''}.pkl", "rb")); X = L.result(B, 40); fell = np.nan_to_num(B["S"], nan=9.) <= -1; t, l, n = rk(T), rk(Q["L"]), rk(Q["N"]); M = {"T": t, "L": l, "N": n, "T+L": (t + l) / 2, "T+N": (t + n) / 2, "T+L+N": (t + l + n) / 3}
    print(f"\n== {mk}: link x 100 / heavy third minus light third over 40 sessions; for blends the difference to T (t)" + "".join(f"{p:>10s}" for p, *_ in PP))
    for lab, only in (("all stocks", None), ("stocks that fell", fell)):
        q = {(k, p): (lambda z: pd.DataFrame(z[:, 1:3], z[:, 0].astype(int)).dropna())(L.judge(s, X, B["el"], L.weeks(B, a, b, 40), only)) for k, s in M.items() for p, a, b in PP}
        for k in M:
            r = f"  {lab:18s}{k:6s}"
            for p, *_ in PP:
                r += f"  {100*q[k, p][0].mean():+6.2f}/{100*q[k, p][1].mean():+5.2f}"; O[f"{mk}|{lab}|{k}|{p}"] = [100 * q[k, p][0].mean(), 100 * q[k, p][1].mean()]
                if k != "T": d = (q[k, p][0] - q["T", p][0]).dropna(); O[f"{mk}|{lab}|{k}-T|{p}"] = [100 * d.mean(), float(L.nw(d.values))]; r += f" ({100*d.mean():+.2f}, t{L.nw(d.values):+.1f})"
            print(r)
json.dump(O, open(os.path.join(HERE, f"judge119{'_open' if OPEN else ''}.json"), "w"), indent=0); d = lambda mk, k, p: O[f"{mk}|all stocks|{k}-T|{p}"]; print("\nStep 1")
for k in ("T+L", "T+N", "T+L+N"): s = d("sa", k, "13-16")[0] > 0 and d("sa", k, "17-19")[0] > 0; u = sum(d("us", k, p)[0] > 0 for p in ("94-03", "04-12", "13-19")); print(f"  {k:6s} Saudi above in both: {s}; US above in {u} of 3; {'GOES ON' if s and u >= 2 else 'stops'}; sum of t {d('sa', k, '13-16')[1] + d('sa', k, '17-19')[1] + d('us', k, '94-19')[1]:+.1f}")
