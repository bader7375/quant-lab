"""Round 133, step 1: the judge, 2005-2019 only.
python3 judge133.py        -> judge133.json; marks -> <root>/r133/design/marks133.npz"""
import os, sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", "../r132")]
import panel131 as P, facts131 as F, learn131 as LN, judge131 as J, facts133 as W
ERAS = [("2005-12", "2005-01-01", "2012-12-31"), ("2013-19", "2013-01-01", "2019-12-31"), ("2005-19", "2005-01-01", "2019-12-31")]


def pl(x, by): g = pd.Series(x).groupby(by); return (g.rank(pct=True) - .5 - .5 / g.transform("count").replace(0, np.nan)).values.astype("float32")


def votes(Fr, names, spec, ti):
    """equal votes of the facts in `spec` (name -> direction), each as a place of the evening's list; unknown = the middle."""
    n = [str(x) for x in names]; return pl(sum(np.nan_to_num(pl(Fr[:, n.index(k)], ti)) * s for k, s in spec.items()), ti)


def fallen(d, w, i, y, eras):
    """among the shares with a stretch of -1.5 or lower: what followed a fall with results, with another report, with none, against the average of that evening's whole list."""
    q = pd.DataFrame(dict(t=d["ti"][i], y=y[i], z=w["Z"][i], k=w["last"][i], g=w["known"][i])).dropna(); q["x"] = 100 * (q.y - q.groupby("t").y.transform("mean")); f = q[(q.z <= -1.5) & q.g]; o = {}
    for n, a, b in eras:
        t = d["dates"][f.t.values]; h = f[(t >= a) & (t <= b)]; o[n] = {lab: (lambda m: [float(m.mean()), float(J.nw(m.values)), int(len(h[s(h)]))])(h[s(h)].groupby("t").x.mean()) for lab, s in (("all fallen", lambda u: u.k >= 0), ("no report", lambda u: u.k == 0), ("a report", lambda u: u.k == 1), ("results", lambda u: u.k == 2))}
        m = h.groupby(["t", h.k == 0]).x.mean().unstack(); df = (m[True] - m[False]).dropna() if True in m and False in m else pd.Series(dtype=float); o[n]["no report minus the rest"] = [float(df.mean()), float(J.nw(df.values)), len(df)]
    return o


def main():
    assert not P.OPEN, "design years only"; d = LN.rows(); w = np.load(f"{W.ROOT}/why.npz"); dt = d["dates"].values[d["ti"]]; g = np.flatnonzero((d["rk"] <= 1000) & (dt >= np.datetime64("2005-01-01"))); ti = d["ti"][g]; Fr = w["F"][g]; O = {}; full = lambda x: (lambda z: (z.__setitem__(g, x), z)[1])(np.full(len(dt), np.nan, "float32"))
    V = {"Q": full(votes(Fr, w["names"], W.FACTS, ti)), "the same without the split": full(votes(Fr, w["names"], W.PLAIN, ti)), **{f"{k} alone": full(votes(Fr, w["names"], {k: s}, ti)) for k, s in {**W.FACTS, "all5": -1, "all20": -1, "all60": 1}.items()}, "12-month change": d["X"][:, J.F_MOM]}
    for hz, k in ((20, 1), (40, 2), (5, 0)):
        y = J.simple(d["Y"], k)
        for ln, a, b in J.LISTS:
            i = np.flatnonzero((d["rk"] > a) & (d["rk"] <= b) & (dt >= np.datetime64("2005-01-01"))); print(f"\n== {hz} sessions, list {ln}: favourites minus average (t) / link (t)" + "".join(f"{e[0]:>26s}" for e in ERAS))
            for v, z in V.items():
                c = J.cells(d, z, i, y); t = d["dates"][c.index.values]; r = ""
                for n, p, q in ERAS: x = c[(t >= p) & (t <= q)]; o = [x.fav.mean(), J.nw(x.fav.values), x.link.mean(), J.nw(x.link.values)]; O[f"{v}|{hz}|{ln}|{n}"] = [round(float(u), 3) for u in o]; r += f"   {o[0]:+5.2f} ({o[1]:+4.1f}) / {o[2]:+4.1f} ({o[3]:+4.1f})"
                print(f"  {v:27s}{r}")
    for hz, k in ((5, 0), (20, 1), (40, 2)):
        o = fallen(d, w, g, J.simple(d["Y"], k), ERAS); O[f"fallen|{hz}"] = o; print(f"\n== shares with a stretch of -1.5 or lower, {hz} sessions later, against that evening's list, points (t) [share-evenings]"); [print(f"  {n}: " + "   ".join(f"{lab} {v[0]:+.2f} ({v[1]:+.1f}) [{v[2]}]" for lab, v in x.items())) for n, x in o.items()]
    q = lambda v, h, l, e: O[f"{v}|{h}|{l}|{e}"]; A, B, C = (e[0] for e in ERAS)
    G = {"20 sessions: above 0 in 2005-12 and 2013-19, t 2 or more over all years": q("Q", 20, "1-1000", A)[0] > 0 and q("Q", 20, "1-1000", B)[0] > 0 and q("Q", 20, "1-1000", C)[1] >= 2, "40 sessions: above 0 in both": q("Q", 40, "1-1000", A)[0] > 0 and q("Q", 40, "1-1000", B)[0] > 0, "the 200 most traded: above 0 over all years": q("Q", 20, "1-200", C)[0] > 0, "better than the same facts without the split": q("Q", 20, "1-1000", C)[0] > q("the same without the split", 20, "1-1000", C)[0]}
    print(); [print(f"  {'HOLDS' if v else 'FAILS'}  {k}") for k, v in G.items()]; print("  =>", "Q passed its gate" if all(G.values()) else "Q did not pass its gate"); O["gate"] = {k: bool(v) for k, v in G.items()}; json.dump(O, open(os.path.join(HERE, "judge133.json"), "w"), indent=0); np.savez(f"{W.ROOT}/marks133.npz", rows=g, Q=V["Q"][g])


if __name__ == "__main__": main()
