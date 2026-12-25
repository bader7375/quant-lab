"""Round 131, step 1: the judge. What came after the highest fifth of each mark, against the average of the same evening's list?
python3 judge131.py [marks]      design years 1994-2019 only (the exam has its own script)"""
import os, sys, json, itertools, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
import panel131 as P, facts131 as F
ERAS = [("1994-2003", "1994-01-01", "2003-12-31"), ("2004-12", "2004-01-01", "2012-12-31"), ("2013-19", "2013-01-01", "2019-12-31")]; LISTS = [("1-200", 0, 200), ("201-1000", 200, 1000), ("1-1000", 0, 1000)]


def nw(x, lag=8):
    x = np.asarray(x, float); x = x[np.isfinite(x)]; n = len(x)
    if n < 12: return np.nan
    e = x - x.mean(); v = (e @ e) / n
    for k in range(1, min(lag, n - 1) + 1): v += 2 * (1 - k / (lag + 1)) * (e[k:] @ e[:-k]) / n
    return x.mean() / np.sqrt(max(v, 1e-18) / n)


def cells(d, z, i, res, groups=False):
    """evening by evening inside the rows i: favourites minus average, top minus bottom third, rank link. groups: everything measured inside 3 x 3 groups of equal wildness and equal 12-month change."""
    q = pd.DataFrame(dict(t=d["ti"][i], s=z[i], y=res[i])).dropna(); g = q.groupby("t"); n = g.s.transform("count"); q = q[n >= 20]; g = q.groupby("t"); q["r"] = g.s.rank(pct=True, method="first"); q["ry"] = g.y.rank(pct=True)
    if groups:
        j = q.index.values; q["w"] = (d["X"][i][j, F_VOL] + .5).clip(0, .999) * 3 // 1; q["m"] = (d["X"][i][j, F_MOM] + .5).clip(0, .999) * 3 // 1; k = q.groupby(["t", "w", "m"]); q["r"] = q.r - k.r.transform("mean"); q["ry"] = q.ry - k.ry.transform("mean"); q["y"] = q.y - k.y.transform("mean"); g = q.groupby("t"); q["r"] = g.r.rank(pct=True, method="first"); g = q.groupby("t")
    m = g.y.mean(); f = q[q.r > .8].groupby("t").y.mean() - m; h = q[q.r > 2 / 3].groupby("t").y.mean() - q[q.r <= 1 / 3].groupby("t").y.mean(); a = q.r - g.r.transform("mean"); b = q.ry - g.ry.transform("mean"); l = (a * b).groupby(q.t).sum() / np.sqrt((a * a).groupby(q.t).sum() * (b * b).groupby(q.t).sum())
    return pd.DataFrame(dict(fav=100 * f, hl=100 * h, link=100 * l))


F_VOL, F_MOM = list(F.FACTS).index("vol250"), list(F.FACTS).index("mom12")


def simple(Y, k=2): return np.expm1(np.clip(Y[:, k], None, np.log(3.)))             # the plain result over 40 sessions, one share counted at most +200%


def pbo(M, blocks=16):
    """Bailey and Lopez de Prado: how often is the version that was best in one half of the blocks below the middle in the other half? M: evenings x versions."""
    b = np.array_split(np.arange(len(M)), blocks); s1 = np.array([np.nansum(M[i], 0) for i in b]); s2 = np.array([np.nansum(M[i] ** 2, 0) for i in b]); n = np.array([len(i) for i in b]); w = []
    for c in itertools.combinations(range(blocks), blocks // 2):
        a = np.zeros(blocks, bool); a[list(c)] = True; sh = []
        for g in (a, ~a): m = s1[g].sum(0) / n[g].sum(); sh.append(m / np.sqrt(s2[g].sum(0) / n[g].sum() - m * m))
        r = pd.Series(sh[1]).rank(pct=True).values[np.argmax(sh[0])]; w.append(r)
    return float((np.array(w) <= .5).mean())


FIRST13 = ["E"] + [k + l + a for k in ("L", "M", "ML") for l in "ka" for a in "sl"]; SECOND8 = ["AV", "A36", "A12", "A60", "WV", "W36", "W12", "W60"]          # simplest first


def main(name="marks"):
    import learn131 as LN
    assert not P.OPEN, "design years only"; d = LN.rows(); S = dict(np.load(f"{P.DIR}/{name}.npz")); second = name == "adapt"; ORDER = SECOND8 if second else FIRST13; NEED = 2.3 if second else 2.; y = simple(d["Y"]); dt = d["dates"].values[d["ti"]]; mom, hi = d["X"][:, F_MOM], d["X"][:, list(F.FACTS).index("high52")]
    MAY = ORDER; V = {**{k: S[k] for k in MAY if k in S}, **{k: S[k] for k in ("Tkl", "Nkl") if k in S}, "12-month change": mom, "near its high": hi}; O = {}; W = {}
    for ln, a, b in LISTS:
        i = np.flatnonzero((d["rk"] > a) & (d["rk"] <= b) & (dt >= np.datetime64("1994-01-01"))); print(f"\n== list {ln}: favourites minus average, points in 40 sessions (t) / link x 100" + "".join(f"{e[0]:>22s}" for e in ERAS) + "              1994-2019")
        for v, z in V.items():
            c = cells(d, z, i, y); t = d["dates"][c.index.values]; r = ""; W[v, ln] = c
            for n, p, q in ERAS + [("all", "1994-01-01", "2019-12-31")]: g = (t >= p) & (t <= q); x = c[g]; O[f"{v}|{ln}|{n}"] = [round(float(u), 3) for u in (x.fav.mean(), nw(x.fav.values), x.link.mean(), nw(x.link.values), x.hl.mean(), nw(x.hl.values))]; r += f"   {x.fav.mean():+5.2f} ({nw(x.fav.values):+4.1f}) / {x.link.mean():+4.1f}"
            print(f"  {v:18s}" + r)
    print("\n== inside groups of equal wildness and equal 12-month change, list 1-1000: favourites (t) / link (t)"); i = np.flatnonzero((d["rk"] <= 1000) & (dt >= np.datetime64("1994-01-01")))
    for v, z in V.items():
        c = cells(d, z, i, y, True); t = d["dates"][c.index.values]; r = ""
        for n, p, q in ERAS + [("all", "1994-01-01", "2019-12-31")]: g = (t >= p) & (t <= q); x = c[g]; O[f"{v}|groups|{n}"] = [round(float(u), 3) for u in (x.fav.mean(), nw(x.fav.values), x.link.mean(), nw(x.link.values))]; r += f"   {x.fav.mean():+5.2f} ({nw(x.fav.values):+4.1f}) / {x.link.mean():+4.1f} ({nw(x.link.values):+4.1f})"
        print(f"  {v:18s}" + r)
    e3 = [e[0] for e in ERAS]; ok = [v for v in MAY if v in V and all(O[f"{v}|1-1000|{e}"][0] > 0 for e in e3)]; order = {v: k for k, v in enumerate(ORDER)}
    if ok: top = max(O[f"{v}|1-1000|all"][1] for v in ok); pick = min((v for v in ok if O[f"{v}|1-1000|all"][1] >= top - .3), key=order.get)
    else: pick = None
    X = pd.DataFrame({v: W[v, "1-1000"].fav for v in MAY if v in V})
    if second: q = dict(np.load(f"{P.DIR}/marks.npz")); i = np.flatnonzero((d["rk"] <= 1000) & (dt >= np.datetime64("1994-01-01"))); X = X.join(pd.DataFrame({v: cells(d, q[v], i, y).fav for v in FIRST13}))      # luck is counted over both attempts
    X = X.dropna(); O["pbo"] = pbo(X.values); print(f"\nchance that this way of choosing picks luck (probability of backtest overfitting): {O['pbo']:.2f}   ({len(X.columns)} versions)"); print("above 0 in all three eras:", " ".join(ok), "| the choice:", pick)
    if pick:
        G = {f"a t {NEED:g} or more on 1-1000, above 0 in each era": O[f"{pick}|1-1000|all"][1] >= NEED, "b the 200 most traded: above 0 in two of three eras and over all": sum(O[f"{pick}|1-200|{e}"][0] > 0 for e in e3) >= 2 and O[f"{pick}|1-200|all"][0] > 0, "c link inside equal groups above 0 in all three eras": all(O[f"{pick}|groups|{e}"][2] > 0 for e in e3), "d better than 12-month change alone": O[f"{pick}|1-1000|all"][0] > O["12-month change|1-1000|all"][0]}
        [print(f"  {'HOLDS' if g else 'FAILS'}  {k}") for k, g in G.items()]; O["pick"] = pick; O["gate"] = {k: bool(g) for k, g in G.items()}; print("  =>", "on to the next step" if all(G.values()) else "the round ends here")
    json.dump(O, open(os.path.join(P.HERE, f"judge131_{name}.json"), "w"), indent=0)


if __name__ == "__main__": main(*(sys.argv[1:2]))
