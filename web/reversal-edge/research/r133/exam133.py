"""Round 133, the exam of Q alone, six lines at 20 and at 40 sessions (PREREG.md, addendum). R131_OPEN=1: 2020-26 with the check 2023-26; without it the same code runs on 2013-19 and 2016-19 as a rehearsal.
python3 exam133.py"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", "../r132")]
import panel131 as P, learn131 as LN, judge131 as J, exam131 as E, basket131 as B, facts133 as W, judge133 as V


def main():
    t0 = time.time(); d = LN.rows(); w = np.load(f"{W.ROOT}/why.npz"); dt = d["dates"].values[d["ti"]]; WIN = E.WIN; (A, a0, _), (Z, *_) = WIN; z = np.full(len(dt), np.nan, "float32"); O = {}; mom = d["X"][:, J.F_MOM]
    for lo, hi in ((0, 1000), (1000, 2000)): g = np.flatnonzero((d["rk"] > lo) & (d["rk"] <= hi) & (dt >= np.datetime64(a0))); z[g] = V.votes(w["F"][g], w["names"], W.FACTS, d["ti"][g]) if len(g) else np.nan
    I = {n: np.flatnonzero((d["rk"] > a) & (d["rk"] <= b) & (dt >= np.datetime64(a0)) & np.isfinite(z)) for n, a, b in J.LISTS + [("1001-2000", 1000, 2000)]}
    def m(z, i, k): c = J.cells(d, z, i, J.simple(d["Y"], k)); t = d["dates"][c.index.values]; return {n: [float(c.fav[(t >= a) & (t <= b)].mean()), float(J.nw(c.fav[(t >= a) & (t <= b)].values)), float(c.link[(t >= a) & (t <= b)].mean())] for n, a, b in WIN}
    for h, k in ((20, 1), (40, 2)):
        for n, i in I.items():
            if not len(i): continue
            for lab, q in (("Q", z), ("12-month change", mom)): r = O[f"{lab}|{h}|{n}"] = m(q, i, k); print(f"  {h} sessions, {n:9s} {lab:16s}" + "   ".join(f"{e}: {v[0]:+.2f} (t {v[1]:+.1f}), link {v[2]:+.1f}" for e, v in r.items()))
    r, u = E.luck(d, z, I["1-1000"], J.simple(d["Y"], 1), WIN); O["luck"] = [float((u[:, j] < r[j]).mean()) for j in (0, 1)]; print("  better than", " / ".join(f"{100*x:.0f}%" for x in O["luck"]), "of 200 random scores with the same habits (20 sessions)")
    dates, cols, M = P.load("o", "c"); OO, C = B.prices(M); f = int(np.searchsorted(dates, np.datetime64(a0))); K = {}
    for hold in (20, 40):
        for lab, kw in (("0.4%", {}), ("0.8%", dict(cost=.008)), ("a day late", dict(late=1))):
            b, a, tn = B.run(OO, C, d["ti"], d["si"], d["rk"], z, first=f, hold=hold, **{**dict(cost=.004), **kw}); K[f"{hold}|{lab}"] = {e: [*B.yearly(b, dates, x, y), *B.yearly(a, dates, x, y)] for e, x, y in WIN}; print(f"  twenty favourites of the 200, changed every {hold} sessions, {lab:10s}" + "   ".join(f"{e}: {v[0]:+5.1f}% a year (worst fall {v[1]:.0f}%), the list {v[2]:+5.1f}% ({v[3]:.0f}%)" for e, v in K[f"{hold}|{lab}"].items()) + f"   changed each time {100*tn:.0f}%")
    O["basket"] = K; q = lambda n, h, l, e: O[f"{n}|{h}|{l}"][e]; H = (20, 40)
    L = {"1 1-1,000: above 0 at 20 (t 1.65) and at 40 sessions, and in the check years": q("Q", 20, "1-1000", A)[1] >= 1.65 and all(q("Q", h, "1-1000", e)[0] > 0 for h in H for e in (A, Z)), "2 the 200 most traded: above 0 in both windows at both": all(q("Q", h, "1-200", e)[0] > 0 for h in H for e in (A, Z))}
    if len(I["1001-2000"]): L["3 never seen, ranks 1,001 to 2,000: above 0 at 20 (t 1.65) and at 40"] = q("Q", 20, "1001-2000", A)[1] >= 1.65 and all(q("Q", h, "1001-2000", A)[0] > 0 for h in H)
    L["4 better than 95% of random scores"] = O["luck"][0] >= .95; L["5 better than the 12-month change alone at both"] = all(q("Q", h, "1-1000", A)[0] > q("12-month change", h, "1-1000", A)[0] for h in H); L["6 money: twenty favourites ahead of the average share after 0.4%, 0.8%, a day late"] = all(v[e][0] > v[e][2] for v in K.values() for e in (A, Z))
    print(); [print(f"  {'HOLDS' if v else 'FAILS'}  {k}") for k, v in L.items()]; print("  =>", "all lines hold" if all(L.values()) else f"{sum(map(bool, L.values()))} of {len(L)} lines hold: Q alone is no score for the map", f"| {time.time()-t0:.0f} s"); O["lines"] = {k: bool(v) for k, v in L.items()}; json.dump(O, open(os.path.join(HERE, f"exam133{'' if P.OPEN else '_rehearsal'}.json"), "w"), indent=0)


if __name__ == "__main__": main()
