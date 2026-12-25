"""Round 131: the honesty check on the choosing itself. Each January from 2002 on, choose the version again with the rule of PREREG.md, on the years up to then only, and use it for that one year.
python3 rechoice131.py [marks]"""
import sys, json, os, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
import panel131 as P, learn131 as LN, judge131 as J


def main(name="marks", start=2002, top=1000):
    d = LN.rows(); S = np.load(f"{P.DIR}/{name}.npz"); y = J.simple(d["Y"]); i = np.flatnonzero((d["rk"] <= top) & (d["yr"] >= 1994)); V = [v for v in ["E"] + [k + l + a for k in ("L", "M", "ML") for l in "ka" for a in "sl"] if v in S.files]; X = pd.DataFrame({v: J.cells(d, S[v], i, y).fav for v in V}); t = d["dates"][X.index.values]; yr = t.year.values; pick = {}; got = []
    for q in range(start, yr.max() + 1):
        first = np.searchsorted(yr, q); past = X.iloc[:max(0, first - 9)]                    # the last nine evenings before January still have open results
        s = {v: J.nw(past[v].values) for v in V}; best = max(s.values()); pick[q] = next(v for v in V if s[v] >= best - .3); got.append(X.loc[yr == q, pick[q]])
    g = pd.concat(got); tt = d["dates"][g.index.values]; print("chosen each January:", " ".join(f"{q}:{v}" for q, v in pick.items())); O = dict(pick=pick)
    for n, a, b in (("2002-12", "2002-01-01", "2012-12-31"), ("2013-19", "2013-01-01", "2019-12-31"), ("2020-26", "2020-01-01", "2026-12-31")):
        x = g[(tt >= a) & (tt <= b)]
        if len(x): m = X.loc[x.index]; O[n] = [float(x.mean()), float(J.nw(x.values)), float(m.mean(1).mean()), float(J.nw(m.mean(1).values))]; print(f"{n}: re-chosen {x.mean():+.2f} (t {J.nw(x.values):+.1f}); the average version {m.mean(1).mean():+.2f} ({J.nw(m.mean(1).values):+.1f})")
    json.dump(O, open(os.path.join(P.HERE, f"rechoice131_{name}.json"), "w"), indent=0)


if __name__ == "__main__": main(*sys.argv[1:2])
