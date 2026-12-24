"""Round 109, information only (opened data, nothing chosen from it): the two-pot plan through real crashes, 2004-2026.
Saudi pot: 2004-12 from round 106's Tadawul library (Strategy A by its price rules and ranker, the Leaders; prices without dividends), 2013-26 the stored accounts. US pot: Rebound 100, own record. Set back to the shares every January.
Then the fall to be ready for: one market crashes as it did at its worst while the other stands still (New York 1987 with the unluckiest of 40 lists, third109.py; Riyadh 2006), and both at once.
python3 crash109.py"""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../r106")); sys.path.insert(0, os.path.join(H, "../../fable"))
import risk109 as RK, data107 as D, numpy as np, pandas as pd, pickle, json
import together108 as T, r106 as R6, leaders as LE
import sim106 as S
E = [("04-08", "2004-01-01", "2008-12-31"), ("09-12", "2009-01-01", "2012-12-31"), ("13-19", "2013-01-01", "2019-12-31"), ("20-26", "2020-01-01", "2026-12-23"), ("04-26", "2004-01-01", "2026-12-23")]
KS = {"A": ("A alone", None), "L50": ("A + Leaders 50%", .05), "L75": ("A + Leaders 75%", .075)}; US = {"1": "8 x 5% + 20 x 2.5%", "1.5": "8 x 7.5% + 20 x 3.75%", "2": "8 x 10% + 20 x 5%"}


def saudi():
    f = os.path.join(D.ROOT, "saudi_long109.pkl")
    if os.path.exists(f): return pickle.load(open(f, "rb"))
    B = R6.library_book(); A = LE.strategy_a(B, gated=False); q = pd.DataFrame(pickle.load(open(os.path.join(D.ROOT, "saudi_accounts.pkl"), "rb"))); o = {}
    for k, (c, w) in KS.items():
        e = LE.run(B, [A] if w is None else [A, LE.engine(B, w=w)], start="2004-01-01", end="2012-12-31")[0].dropna(); x = q[c].dropna(); x = x / x.iloc[0] if x.index[0] <= pd.Timestamp("2013-01-02") else x / x.loc[:"2013-01-01"].iloc[-1]; o[k] = pd.concat([e, x.loc["2013-01-01":] * float(e.iloc[-1])]); o[k] = o[k][~o[k].index.duplicated()]
    pickle.dump(o, open(f, "wb")); return o


def first(z): m = z.resample("ME").last(); y = (m / m.shift(12) - 1).dropna(); return round(float((y > 0).mean()), 3), round(float(y.min()), 4)          # twelve months after every month-end since 2004: how often ahead, and the worst


if __name__ == "__main__":
    SA = saudi(); R = pickle.load(open(RK.F, "rb")); us = {k: R[(v, .002, 0)][0].loc["2003-12-31":] for k, v in US.items()}; J = json.load(open(os.path.join(D.ROOT, f"third{RK.TAG}_old_100.json"))); fund = pickle.load(open(os.path.join(D.ROOT, "fund109.pkl"), "rb"))
    N = json.load(open(os.path.join(D.ROOT, f"third{RK.TAG}_new_100.json"))) if RK.TAG != "109" else None          # round 111: the deepest fall of any of the 40 lists in 1980-2003 or in 2004-26, not only October 1987
    cus = {k: max(J[k]["80-89"]["dd"][2], N[k]["all"]["dd"][2] if N else 0) / 100 for k in US}; csa = {k: S.perf(SA[k], "2004-01-01", "2008-12-31")["dd"] for k in SA}; low = lambda e, a, b: 100 * (1 - (e.loc[a:b] / e.loc[a:b].cummax()).min())
    print("crash number of each pot: US " + ", ".join(f"{k}x {100*v:.1f}%" for k, v in cus.items()) + " | Saudi " + ", ".join(f"{k} {100*v:.1f}%" for k, v in csa.items()))
    print(f"{'':40s}" + " ".join(f"{e[0]:>10s}" for e in E) + " | fall in 2006, 2008, 2020 | be ready: one market crashes, both at once")
    def line(nm, e, r=None): print(f"{nm:40s}" + " ".join(f"{100*S.perf(e, a, b)['g']:+5.1f}/{100*S.perf(e, a, b)['dd']:4.1f}" for _, a, b in E) + f" | {low(e, '2006-01-01', '2006-12-31'):4.1f} {low(e, '2008-01-01', '2009-03-31'):4.1f} {low(e, '2020-01-01', '2020-04-30'):4.1f}" + (f" | {100*r[0]:4.1f} {100*r[1]:4.1f}" if r else ""))
    for k in SA: line("Saudi pot " + k, SA[k], (csa[k], csa[k]))
    for k in us: line(f"US pot {k}x", us[k], (cus[k], cus[k]))
    line("S&P 500 fund", fund.loc["2003-12-31":]); out = {}
    for s in SA:
        for k in us:
            for h in range(0, 11):
                e = SA[s] if h == 0 else us[k] if h == 10 else T.mix([(1 - h / 10, SA[s]), (h / 10, us[k])]); one, both = max(h / 10 * cus[k], (1 - h / 10) * csa[s]), h / 10 * cus[k] + (1 - h / 10) * csa[s]; p = [S.perf(e, a, b) for _, a, b in E]; z = e.loc["2004-01-01":]; out[f"{s}|{k}|{h}"] = [round(v, 4) for x in p for v in (x["g"], x["dd"])] + [round(one, 4), round(both, 4), int((z / z.cummax()).idxmin().year), *first(z)]
                if h in (3, 4, 5, 6): line(f"{s} {10-h}0% + US {k}x {h}0%", e, (one, both))
    json.dump(dict(eras=[e[0] for e in E], us=cus, sa=csa, mix=out, sp=first(fund.loc["2004-01-01":])), open(os.path.join(H, "..", "r" + RK.TAG, f"crash{RK.TAG}.json"), "w"), separators=(",", ":"))
