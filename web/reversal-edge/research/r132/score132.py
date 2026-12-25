"""Round 132, step 1: the company score and its judge, 2011-2019 only.
python3 score132.py       table per list and period, families alone, single facts, the choice and the gate -> score132.json; marks -> <root>/r132/design/marks132.npz"""
import os, sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r131"))
import panel131 as P, facts131 as F, learn131 as LN, judge131 as J, facts132 as C
NAMES = list(C.FACTS); FAM = {}; [FAM.setdefault(f, []).append(k) for k, (f, _) in C.FACTS.items()]; OWN_SECTOR = {"gpa", "cash", "roe", "accr", "ep", "fcfp", "sp", "rdp"}; HALVES = [("2011-15", "2011-01-01", "2015-12-31"), ("2016-19", "2016-01-01", "2019-12-31"), ("2011-19", "2011-01-01", "2019-12-31")]


def pl(x, by):
    """the place inside a group, -0.5 to 0.5; unknown stays unknown."""
    g = pd.Series(x).groupby(by); return (g.rank(pct=True) - .5 - .5 / g.transform("count").replace(0, np.nan)).values.astype("float32")


def families(T, ti, sec=None):
    """T: rows x facts (raw) of one list. Each fact becomes a place (with `sec`: inside the own sector where at least five are known), the facts of a family vote equally, the family becomes a place again. Unknown = the middle."""
    o = {}
    for f, ks in FAM.items():
        v = np.zeros(len(ti), "float32")
        for k in ks:
            x = T[:, NAMES.index(k)]; p = pl(x, ti)
            if sec is not None and k in OWN_SECTOR: by = pd.Series(ti.astype("int64") * 100 + sec); n = pd.Series(np.isfinite(x)).groupby(by).transform("sum").values; q = pl(x, by.values); p = np.where((n >= 5) & (sec > 0), q, p)
            v += np.nan_to_num(p) * C.FACTS[k][1] / len(ks)
        o[f] = np.nan_to_num(pl(np.where(v == 0, 0, v), ti))
    return o


def marks(d, T, i, sector):
    """C, CS, CN and the families for the rows i (one list)."""
    ti = d["ti"][i]; A = families(T[i], ti); B = families(T[i], ti, sector[d["si"][i]]); c = pl(sum(A.values()), ti); cs = pl(sum(B.values()), ti); w = np.minimum((pl(d["X"][i][:, J.F_VOL], ti) + .5) * 3 // 1, 2).astype(int); cn = pl(sum(B.values()), ti.astype("int64") * 10 + w); return dict(C=c, CS=cs, CN=cn), A, B


def line(M, d, i, y, names=None, groups=False, out=None, tag=""):
    for v, z in M.items():
        c = J.cells(d, z, i, y, groups); t = d["dates"][c.index.values]; r = ""
        for n, p, q in HALVES:
            x = c[(t >= p) & (t <= q)]; a = [x.fav.mean(), J.nw(x.fav.values), x.link.mean(), J.nw(x.link.values)]; r += f"   {a[0]:+5.2f} ({a[1]:+4.1f}) / {a[2]:+4.1f} ({a[3]:+4.1f})"
            if out is not None: out[f"{v}|{tag}|{n}"] = [round(float(u), 3) for u in a]
        print(f"  {v:18s}{r}")


def main():
    assert not P.OPEN, "design years only"; d = LN.rows(); T = np.load(f"{C.ROOT}/company.npz")["F"]; y = J.simple(d["Y"]); dt = d["dates"].values[d["ti"]]; names = sorted(set(F.sectors(d["cols"])) - {"?"}); sector = np.array([0 if s == "?" else 1 + names.index(s) for s in F.sectors(d["cols"])]); O = {}
    g = np.flatnonzero((d["rk"] <= 1000) & (dt >= np.datetime64("2011-01-01"))); M, A, B = marks(d, T, g, sector); full = lambda x: (lambda z: (z.__setitem__(g, x), z)[1])(np.full(len(dt), np.nan, "float32")); V = {k: full(v) for k, v in M.items()}
    S = dict(np.load(f"{P.DIR}/marks.npz")) if os.path.exists(f"{P.DIR}/marks.npz") else {}; pj = os.path.join(P.HERE, "judge131_marks.json"); pick = (json.load(open(pj)) if os.path.exists(pj) else {}).get("pick"); Z = {**V, **({f"price mark {pick}": S[pick]} if pick in S else {}), "12-month change": d["X"][:, J.F_MOM]}
    if pick in S:
        for k in ("C", "CS", "CN"): Z[f"{pick} + {k}"] = full(pl(np.nan_to_num(S[pick][g]) + np.nan_to_num(V[k][g]), d["ti"][g]))
    head = "favourites minus average, points in 40 sessions (t) / link x 100 (t)" + "".join(f"{h[0]:>26s}" for h in HALVES)
    for ln, a, b in J.LISTS: i = np.flatnonzero((d["rk"] > a) & (d["rk"] <= b) & (dt >= np.datetime64("2011-01-01"))); print(f"\n== list {ln}: {head}"); line(Z, d, i, y, out=O, tag=ln)
    i = g; print(f"\n== inside groups of equal wildness and equal 12-month change, 1-1000: {head}"); line(Z, d, i, y, groups=True, out=O, tag="groups")
    print(f"\n== the families alone (against the own sector where it applies), 1-1000: {head}"); line({f: full(v) for f, v in B.items()}, d, i, y, out=O, tag="family"); print(f"\n== the families alone, no sector, 1-1000: {head}"); line({f: full(v) for f, v in A.items()}, d, i, y, out=O, tag="family0")
    print(f"\n== every fact alone, in its fixed direction, 1-1000: {head}"); line({k: full(np.nan_to_num(pl(T[g][:, j], d['ti'][g])) * C.FACTS[k][1]) for j, k in enumerate(NAMES)}, d, i, y, out=O, tag="fact")
    lead = max(O[f"{v}|1-1000|2011-19"][1] for v in ("C", "CS", "CN")); ch = next(v for v in ("C", "CS", "CN") if O[f"{v}|1-1000|2011-19"][1] >= lead - .3); q = lambda v, l, h: O[f"{v}|{l}|{h}"][0]
    fam = "family0" if ch == "C" else "family"; G = {"above 0 in 2011-15 and in 2016-19": q(ch, "1-1000", "2011-15") > 0 and q(ch, "1-1000", "2016-19") > 0, "t 1.5 or more over nine years": O[f"{ch}|1-1000|2011-19"][1] >= 1.5, "above 0 on the 200 most traded": q(ch, "1-200", "2011-19") > 0, "three of four families above 0 alone": sum(q(f, fam, "2011-19") > 0 for f in FAM) >= 3}
    print("\nthe choice:", ch); [print(f"  {'HOLDS' if v else 'FAILS'}  {k}") for k, v in G.items()]; print("  =>", "the company score passed its gate" if all(G.values()) else "the company score did not pass its gate"); O["pick"] = ch; O["gate"] = {k: bool(v) for k, v in G.items()}
    json.dump(O, open(os.path.join(HERE, "score132.json"), "w"), indent=0); np.savez(f"{C.ROOT}/marks132.npz", rows=g, **M, **{"fam_" + k: v for k, v in B.items()}, **{"fam0_" + k: v for k, v in A.items()})


if __name__ == "__main__": main()
