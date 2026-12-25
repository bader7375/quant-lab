"""Rounds 132 and 133: the final mark, made of what passed its gate (equal votes of the places).
python3 final132.py C Q      (or CS, CN; one or two names)     -> <root>/r132/<design|open>/final.npz (rows, final): input of r131/exam131.py"""
import os, sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", "../r133")]
import panel131 as P, facts131 as F, learn131 as LN, facts132 as C, score132 as S, facts133 as W, judge133 as Q


def build(parts, start, top):
    """the mark of every row of a list of the `top` most traded shares (places are places inside that list)."""
    d = LN.rows(); dt = d["dates"].values[d["ti"]]; g = np.flatnonzero((d["rk"] <= top) & (dt >= np.datetime64(start))); ti = d["ti"][g]; V = []; names = sorted(set(F.sectors(d["cols"])) - {"?"}); sector = np.array([0 if s == "?" else 1 + names.index(s) for s in F.sectors(d["cols"])])
    for p in parts:
        if p == "Q": w = np.load(f"{W.ROOT}/why.npz"); V.append(Q.votes(w["F"][g], w["names"], W.FACTS, ti))
        else: T = np.load(f"{C.ROOT}/company.npz")["F"]; V.append(S.marks(d, T, g, sector)[0][p])
    return g, V[0] if len(V) == 1 else S.pl(sum(np.nan_to_num(v) for v in V), ti)


if __name__ == "__main__":
    a = sys.argv[1:]; g, z = build(a, "2013-01-01" if not P.OPEN else "2019-06-01", 1000); d = LN.rows(); dt = d["dates"].values[d["ti"]]
    far = np.flatnonzero((d["rk"] > 1000) & (d["rk"] <= 2000) & (dt >= dt[g].min())); full = np.full(len(dt), np.nan, "float32"); full[g] = z                    # line 3: the shares ranked 1,001 to 2,000 are marked by the same recipe among themselves and the 1,000 above them
    g2, z2 = build(a, "2013-01-01" if not P.OPEN else "2019-06-01", 2000); m = d["rk"][g2] > 1000; full[g2[m]] = z2[m]; r = np.flatnonzero(np.isfinite(full)); np.savez(f"{C.ROOT}/final.npz", rows=r, final=full[r]); print(P.TAG, "final mark of", " + ".join(a), len(r), "rows")
