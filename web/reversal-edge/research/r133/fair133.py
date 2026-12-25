"""Round 133, a check written after the gate: is the result only "companies that file 8-K against foreign ones"? Everything measured again among the known companies alone.   python3 fair133.py"""
import os, sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", "../r132")]
import panel131 as P, learn131 as LN, judge131 as J, facts133 as W, judge133 as Q
assert not P.OPEN; d = LN.rows(); w = np.load(f"{W.ROOT}/why.npz"); dt = d["dates"].values[d["ti"]]; kn = w["known"]; full = lambda g, x: (lambda z: (z.__setitem__(g, x), z)[1])(np.full(len(dt), np.nan, "float32")); fm = lambda x: f"{x.mean():+5.2f} (t {J.nw(x.values):+4.1f})"
for hz, k in ((5, 0), (20, 1), (40, 2)):
    y = J.simple(d["Y"], k); print(f"\n== {hz} sessions" + "".join(f"{e[0]:>16s}" for e in Q.ERAS))
    for ln, a, b in J.LISTS:
        al = np.flatnonzero((d["rk"] > a) & (d["rk"] <= b) & (dt >= np.datetime64("2005-01-01"))); g = al[kn[al]]; q = pd.DataFrame(dict(t=d["ti"][al], y=100 * y[al], k=kn[al])).dropna(); m = q.groupby(["t", "k"]).y.mean().unstack(); df = (m[True] - q.groupby("t").y.mean()).dropna()
        td = d["dates"].values[df.index.values]; print(f" {ln:9s} known companies minus the whole list   " + "   ".join(fm(df[(td >= np.datetime64(p)) & (td <= np.datetime64(e))]) for _, p, e in Q.ERAS))
        for v, spec in (("Q", W.FACTS), ("without the split", W.PLAIN), ("quiet5", {"quiet5": -1}), ("quiet20", {"quiet20": -1}), ("news20", {"news20": 1}), ("news60", {"news60": 1}), ("all5", {"all5": -1}), ("all20", {"all20": -1})):
            z = full(g, Q.votes(w["F"][g], w["names"], spec, d["ti"][g])); c = J.cells(d, z, g, y); t = d["dates"][c.index.values]; lo = J.cells(d, -z, g, y); print(f" {ln:9s} {v:18s} top fifth " + "   ".join(fm(c.fav[(t >= p) & (t <= e)]) for _, p, e in Q.ERAS) + "   | bottom fifth " + "   ".join(fm(lo.fav[(t >= p) & (t <= e)]) for _, p, e in Q.ERAS) + "   | link " + "   ".join(fm(c.link[(t >= p) & (t <= e)]) for _, p, e in Q.ERAS))
