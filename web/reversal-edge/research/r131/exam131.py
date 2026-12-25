"""Rounds 131 and 132, step 2: the exam. 2020-26 is opened once for the one score that passed its gate; 2023-26 is the check. Six lines, fixed in r131/PREREG.md.
python3 exam131.py <marks.npz> <column> [name]       R131_OPEN=1 needed; the same code runs on the design years for a rehearsal (no R131_OPEN: windows 2013-19 and 2016-19)"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
import panel131 as P, facts131 as F, learn131 as LN, judge131 as J, basket131 as B
WIN = [("2020-26", "2020-01-01", "2026-12-31"), ("2023-26", "2023-01-01", "2026-12-31")] if P.OPEN else [("2013-19", "2013-01-01", "2019-12-31"), ("2016-19", "2016-01-01", "2019-12-31")]; MAIN, CHECK = WIN


def grid(d, z, i, y):
    """evenings x places as matrices (marks, results), for the luck test."""
    q = pd.DataFrame(dict(t=d["ti"][i], j=d["si"][i], s=z[i], y=y[i])); return q.pivot(index="t", columns="j", values="s"), q.pivot(index="t", columns="j", values="y")


def fifth(S, Y):
    """favourites minus average of every evening (matrices, nan = not on the list or no result)."""
    g = np.isfinite(Y) & np.isfinite(S); s = np.where(g, S, -9.); n = g.sum(1); k = np.maximum((n * .2).round().astype(int), 1); o = np.argsort(-s, 1, kind="stable"); y = np.take_along_axis(np.where(g, Y, 0.), o, 1); c = np.cumsum(y, 1); return c[np.arange(len(n)), k - 1] / k - c[:, -1] / np.maximum(n, 1)


def luck(d, z, i, y, wins, draws=200, seed=131):
    """scores with the same habits: each share keeps, all the way, the score of another share."""
    S, Y = grid(d, z, i, y); t = d["dates"][S.index.values]; S, Y = S.values, Y.values; rng = np.random.default_rng(seed); g = [np.asarray((t >= a) & (t <= b)) for _, a, b in wins]; real = fifth(S, Y); out = []
    for _ in range(draws):
        Q = S[:, rng.permutation(S.shape[1])]; Q = np.where(np.isfinite(S) & ~np.isfinite(Q), rng.uniform(-.5, .5, S.shape), np.where(np.isfinite(S), Q, np.nan)); f = fifth(Q, Y); out.append([100 * np.nanmean(f[k]) for k in g])
    return [100 * np.nanmean(real[k]) for k in g], np.array(out)


def main(path, col, name="final"):
    t0 = time.time(); d = LN.rows(); q = np.load(path); z = np.asarray(q[col], "float32")
    if "rows" in q.files and len(z) != len(d["ti"]): full = np.full(len(d["ti"]), np.nan, "float32"); full[q["rows"]] = z; z = full
    y = J.simple(d["Y"]); dt = d["dates"].values[d["ti"]]; a0 = np.datetime64(MAIN[1]); mom = d["X"][:, J.F_MOM]; O = {}; L = {}
    def m(z, i, y=y, groups=False):
        c = J.cells(d, z, i, y, groups); t = d["dates"][c.index.values]; return {w: (lambda x: [float(x.fav.mean()), float(J.nw(x.fav.values)), float(x.link.mean()), float(J.nw(x.link.values)), int(len(x))])(c[(t >= a) & (t <= b)]) for w, a, b in WIN}
    I = {n: np.flatnonzero((d["rk"] > a) & (d["rk"] <= b) & (dt >= a0)) for n, a, b in J.LISTS + [("1001-2000", 1000, 2000)]}; say = lambda r: "   ".join(f"{w}: {r[w][0]:+.2f} (t {r[w][1]:+.1f}), link {r[w][2]:+.1f} ({r[w][3]:+.1f})" for w, *_ in WIN)
    for n in ("1-1000", "1-200", "201-1000"): O[n] = m(z, I[n]); O["12-month change " + n] = m(mom, I[n]); print(f"{n:9s} {name:10s} {say(O[n])}   | 12-month change {say(O['12-month change '+n])}")
    O["groups"] = m(z, I["1-1000"], groups=True); print(f"inside equal groups       {say(O['groups'])}")
    for k, h in enumerate(F.HZ): r = m(z, I["1-1000"], y=J.simple(d["Y"], k)); O[f"after {h}"] = r; print(f"after {h:3d} sessions {say(r)}")
    r, u = luck(d, z, I["1-1000"], y, WIN); O["luck"] = [float((u[:, 0] < r[0]).mean()), float((u[:, 1] < r[1]).mean())]; print("better than", " / ".join(f"{100*x:.0f}%" for x in O["luck"]), "of 200 random scores with the same habits")
    dates, cols, M = P.load("o", "c"); OO, C = B.prices(M); f = int(np.searchsorted(dates, a0)); K = {}
    for lab, kw in (("plain", {}), ("costs 0.8%", dict(cost=.008)), ("a day late", dict(late=1)), ("kept until below the middle", dict(keep=.5)), ("10 shares", dict(n=10)), ("40 shares", dict(n=40)), ("every 20 sessions", dict(hold=20)), ("every 60 sessions", dict(hold=60)), ("the 1,000 most traded", dict(top=1000))):
        b, a, tn = B.run(OO, C, d["ti"], d["si"], d["rk"], z, first=f, **{**dict(cost=.004), **kw}); K[lab] = {w: [*B.yearly(b, dates, x, e), *B.yearly(a, dates, x, e)] for w, x, e in WIN}; print(f"basket, {lab:28s}" + "   ".join(f"{w}: {v[0]:+5.1f}% a year (worst fall {v[1]:.0f}%), the list {v[2]:+5.1f}% ({v[3]:.0f}%)" for w, v in K[lab].items()) + f"   changed each time {100*tn:.0f}%")
    b, a, tn = B.run(OO, C, d["ti"], d["si"], d["rk"], mom, first=f); K["12-month change"] = {w: [*B.yearly(b, dates, x, e), *B.yearly(a, dates, x, e)] for w, x, e in WIN}; print(f"basket, {'12-month change alone':28s}" + "   ".join(f"{w}: {v[0]:+5.1f}% ({v[1]:.0f}%)" for w, v in K["12-month change"].items())); O["basket"] = K
    A, Z = MAIN[0], CHECK[0]; ahead = lambda k: all(K[k][w][0] > K[k][w][2] for w in (A, Z))
    L["1 favourites of the 1,000 most traded: above 0 with t 1.65, above 0 in the check years"] = O["1-1000"][A][0] > 0 and O["1-1000"][A][1] >= 1.65 and O["1-1000"][Z][0] > 0
    L["2 the 200 most traded: above 0 in both"] = O["1-200"][A][0] > 0 and O["1-200"][Z][0] > 0; L["3 never seen: "] = None
    L["4 better than 95% of random scores with the same habits"] = O["luck"][0] >= .95; L["5 better than 12-month change alone"] = O["1-1000"][A][0] > O["12-month change 1-1000"][A][0]
    L["6 twenty favourites of the 200 most traded ahead of the average share, after costs, with double costs, and a day late"] = all(ahead(k) for k in ("plain", "costs 0.8%", "a day late"))
    return d, z, m, I, O, L, t0


def close(O, L, name, t0):
    print(); [print(f"  {'HOLDS' if v else 'FAILS'}  {k}") for k, v in L.items()]; print("  =>", "all six lines hold" if all(L.values()) else f"{sum(bool(v) for v in L.values())} of {len(L)} lines hold: the score does not pass", f"| {time.time()-t0:.0f} s"); O["lines"] = {k: bool(v) for k, v in L.items()}; json.dump(O, open(os.path.join(P.HERE, f"exam_{name}{'' if P.OPEN else '_rehearsal'}.json"), "w"), indent=0)


def abroad(col):
    """line 3 for a price mark: the same yearly lessons, read in the other countries (world.npz)."""
    z = np.load(f"{P.DIR}/world.npz", allow_pickle=False); m = np.load(f"{P.DIR}/world_marks.npz")[col]; y = np.expm1(np.clip(z["Y"][:, 2], None, np.log(3.))); R = {}; day = z["day"]
    for k, nm in enumerate(z["names"]):
        g = (z["mk"] == k) & np.isfinite(m) & np.isfinite(y); q = pd.DataFrame(dict(t=day[g], s=m[g], y=y[g])); n = q.groupby("t").s.transform("count"); q = q[n >= 15]
        if len(q): h = q.groupby("t"); r = h.s.rank(pct=True, method="first"); R[str(nm)] = 100 * (q[r > .8].groupby("t").y.mean() - h.y.mean())
    D = pd.DataFrame(R); D.index = pd.DatetimeIndex(D.index); W = D.resample("W").mean(); o = {}
    for w, a, b in WIN: x = W[(W.index >= a) & (W.index <= b)]; p = x.mean(1); each = x.mean(); o[w] = [float(p.mean()), float(J.nw(p.values)), int((each > 0).sum()), int(each.notna().sum())]
    return o


if __name__ == "__main__":
    path, col = sys.argv[1:3]; name = sys.argv[3] if len(sys.argv) > 3 else "final"; d, z, m, I, O, L, t0 = main(path, col, name); k3 = "3 never seen: "; del L[k3]
    if os.path.exists(f"{P.DIR}/world_marks.npz") and "company" not in name: o = abroad(col); O["abroad"] = o; print("other countries:", o); L["3 other countries, never seen: t 1.65 pooled and above 0 in more than half"] = o[MAIN[0]][1] >= 1.65 and o[MAIN[0]][2] > o[MAIN[0]][3] / 2
    else: r = m(z, I["1001-2000"]); O["1001-2000"] = r; print("1001-2000", r); L["3 the shares ranked 1,001 to 2,000, never seen: above 0 with t 1.65"] = r[MAIN[0]][0] > 0 and r[MAIN[0]][1] >= 1.65
    close(O, L, name, t0)
