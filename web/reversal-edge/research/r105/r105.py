"""Round 105 (PREREG.md), H2: round 104's trend book buying only signals the stock ranker puts at 50%+. 2020-26 opened once.
Usage: RE_WORK=<work folder> python3 r105.py -> <work>/r105/r105_confirm.json (also printed)"""
import os, sys, json, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r104"))
import r104data as D, trendsim as TS
from r104 import entries, universe, EXITS
OUT = os.path.join(D.WORK, "r105"); os.makedirs(OUT, exist_ok=True)
PER = [("2013-19", "2013-01-01", "2019-12-31"), ("2020-26", "2020-01-01", "2026-12-31"), ("2023-26", "2023-01-01", "2026-12-31"), ("2013-26", "2013-01-01", "2026-12-31")]


def book(B, X, th, side=.002, late=0):
    sig = entries(X)["B120"] & universe(B, X, "paid"); storm = X["wx"] >= 2; rk = -np.nan_to_num(X["vol"], nan=9)
    if th is not None: sig = sig & (np.nan_to_num(B.PCT, nan=-1.0) >= th)
    return TS.simulate(B, X, sig, rk, **EXITS["MA100"], start="2013-01-01", slots=20, w=.05, per_day=3, side=side, late=late, force_exit=storm, regime=~storm)


def rows(B, eq, inv, tr):
    return {p: {k: (int(v) if k == "n" else round(float(v), 4)) for k, v in TS.row(eq, inv, tr, B, a, b).items()} for p, a, b in PER}


def main():
    B, X = D.live(); res = {}
    for th in (None, .30, .40, .45, .50, .55, .60, .70):
        k = "round 104 (no filter)" if th is None else f"ranker {th:.0%}+"; res[k] = rows(B, *book(B, X, th))
        print(f"  {k:22s} " + " | ".join(f"{p} {res[k][p]['g']:+.1%} / {res[k][p]['dd']:.1%} / {res[k][p]['ratio']:.2f} ({res[k][p]['n']} trades)" for p, _, _ in PER))
    for nm, kw in (("0.8% costs", dict(side=.004)), ("a day late", dict(late=1))):
        res["ranker 50%+, " + nm] = rows(B, *book(B, X, .50, **kw)); r = res["ranker 50%+, " + nm]
        print(f"  ranker 50%+, {nm:10s} 2020-26 {r['2020-26']['g']:+.1%} / {r['2020-26']['dd']:.1%} | 2023-26 {r['2023-26']['g']:+.1%} / {r['2023-26']['dd']:.1%}")
    _, _, TRf = book(B, X, .50); key = lambda r: (int(r.i), int(r.j), int(r.d1), round(float(r.entry), 6)); tru = {}
    for cut in ("2016-06-30", "2021-06-30", "2025-06-30"):
        Bc, Xc = D.live(end=cut); Tc = Bc.T; _, _, TRc = book(Bc, Xc, .50)
        fin = lambda r: r.xo is not None and np.isfinite(r.xo)
        df = {key(r) + (int(r.xo), round(float(r.exit), 6)) for r in TRf.itertuples() if fin(r) and r.xo <= Tc - 1}; dc = {key(r) + (int(r.xo), round(float(r.exit), 6)) for r in TRc.itertuples() if fin(r)}
        of = {key(r) for r in TRf.itertuples() if r.d1 <= Tc - 1 and (not fin(r) or r.xo >= Tc)}; oc = {key(r) for r in TRc.itertuples() if not fin(r)}
        tru[cut] = dict(ok=bool(df == dc and of == oc), sold=len(dc), open=len(oc)); print(f"  truncation {cut}: {len(dc)} sold, {len(oc)} open, identical {tru[cut]['ok']}")
    b0, h = res["round 104 (no filter)"], res["ranker 50%+"]
    t1 = all(h[p]["ratio"] > b0[p]["ratio"] and h[p]["g"] >= b0[p]["g"] - .01 for p in ("2020-26", "2023-26"))
    t2 = all(res[k]["2020-26"]["ratio"] > b0["2020-26"]["ratio"] for k in ("ranker 45%+", "ranker 55%+"))
    t3 = all(res["ranker 50%+, " + n]["2020-26"]["g"] > 0 for n in ("0.8% costs", "a day late")); t4 = all(v["ok"] for v in tru.values())
    v = dict(T1_better_both_periods=t1, T2_neighbours_45_55=t2, T3_costs_and_late=t3, T4_truncation=t4, PASS=bool(t1 and t2 and t3 and t4))
    print("\n" + "  ".join(f"{k}: {x}" for k, x in v.items()))
    json.dump(dict(results=res, truncation=tru, verdict=v), open(os.path.join(OUT, "r105_confirm.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
