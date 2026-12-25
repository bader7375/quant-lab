"""Round 134, step 3: the judge. What did the highest marks do over the next two weeks, against the average share of the same evening's list?
python3 judge134.py              design years only: 2004-12 and 2013-19 (R also 1980-2003), the choice and the gate
python3 judge134.py joined R      the joined mark of the addendum"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
import facts134 as F, learn134 as LN
from judge131 import nw
P = F.P; K = F.NAMES.index; ERAS = [("2004-12", "2004-01-01", "2012-12-31"), ("2013-19", "2013-01-01", "2019-12-31"), ("2004-19", "2004-01-01", "2019-12-31")]; OLD = [("1980-89", "1980-01-01", "1989-12-31"), ("1990-99", "1990-01-01", "1999-12-31"), ("2000-03", "2000-01-01", "2003-12-31")]; COL = {5: 0, 10: 1, 20: 2}


def pos(z, g):
    """place inside the evening, 0 to 1 (g sorted)."""
    o = np.lexsort((z, g)); n = np.bincount(g); s = np.r_[0, np.cumsum(n)[:-1]]; r = np.empty(len(z)); r[o] = np.arange(len(z)); return (r - s[g] + .5) / n[g]


def cells(ti, z, y, top=.9, best=.975, groups=None):
    """one line per evening: favourites and picks against the average (points), rank link (x 100); groups: ranks taken inside groups of the evening."""
    ok = np.isfinite(z) & np.isfinite(y); ti, z, y = ti[ok], z[ok], y[ok]; u, g = np.unique(ti, return_inverse=True); n = np.bincount(g); r = pos(z, g); ry = pos(y, g); a = np.bincount(g, y) / n; m = lambda w: np.bincount(g, y * w) / np.maximum(np.bincount(g, w), 1) - a
    if groups is not None: w = groups[ok]; _, k = np.unique(g * 16 + w, return_inverse=True); c = np.bincount(k); r2 = r - (np.bincount(k, r) / c)[k]; ry2 = ry - (np.bincount(k, ry) / c)[k]
    else: r2, ry2 = r - .5, ry - .5
    link = np.bincount(g, r2 * ry2) / np.sqrt(np.bincount(g, r2 * r2) * np.bincount(g, ry2 * ry2)); return pd.DataFrame(dict(fav=100 * m((r > top) * 1.), pick=100 * m((r > best) * 1.), low=100 * m((r <= 1 - top) * 1.), link=100 * link, avg=100 * a, n=n), index=u)[lambda q: q.n >= 20]


def say(c, dates, eras, key="fav"):
    t = dates[c.index.values]; o = []
    for n, a, b in eras: x = c[(t >= np.datetime64(a)) & (t <= np.datetime64(b))]; o.append((float(x[key].mean()), float(nw(x[key].values, 20))) if len(x) > 60 else (np.nan, np.nan))
    return o


def load(name, first="2004-01-01"):
    d = np.load(f"{F.ROOT}/{name}.npz"); dates = d["dates"]; g = np.flatnonzero(dates[d["ti"]] >= np.datetime64(first)); m = {}; [m.update({k: z[k] for k in z.files}) for v in ("T", "TU", "TW") if os.path.exists(f"{F.ROOT}/marks_{v}.npz") for z in (np.load(f"{F.ROOT}/marks_{v}.npz"),)]; return dict(dates=dates, ti=d["ti"][g], si=d["si"][g], X=d["X"][g], Y=d["Y"][g], rk=d["rk"][g], A=d["A"], T={k.split("_")[0]: m[k][g] for k in m if k.endswith("_" + name)})


def versions(d):
    u = np.unique(d["ti"], return_inverse=True)[1]; R = pos(LN.rule(d["X"]), u); o = dict(R=R)
    if "T" in d["T"]: t = d["T"]["T"]; k = np.isfinite(t); T = np.full(len(t), np.nan); T[k] = pos(t[k], np.unique(u[k], return_inverse=True)[1]); o["T"] = T; q = R + T; z = np.full(len(t), np.nan); z[k] = pos(q[k], np.unique(u[k], return_inverse=True)[1]); o["RT"] = z
    for v in ("TU", "TW"):
        if v in d["T"]: o[v] = d["T"][v]
    o["strength alone"] = d["X"][:, K("up120")]; o["dip alone"] = -d["X"][:, K("z3")]; o["stretch alone"] = -d["X"][:, K("S")]; return o


def main():
    assert not P.OPEN, "design years only"; t0 = time.time(); O = {}; fm = lambda L: "".join(f"   {a:+6.2f} ({t:+5.1f})" for a, t in L); D = {n: load(n) for n in ("us200", "us1000")}; NAMES = ["R", "T", "RT"]
    for ln, src, lo in (("1-200", "us200", 0), ("201-1000", "us1000", 200), ("1-1000", "us1000", 0)):
        d = D[src]; V = versions(d); g = d["rk"] > lo; y = d["Y"][:, COL[10]]; C = {v: cells(d["ti"][g], z[g], y[g]) for v, z in V.items()}
        for key, w in (("fav", "favourites (highest tenth) minus average, points in 10 sessions (t)"), ("pick", "picks (highest 2.5%) minus average"), ("link", "rank link x 100")):
            print(f"\n== list {ln}: {w}" + "".join(f"{e[0]:>17s}" for e in ERAS))
            for v, c in C.items(): s = say(c, d["dates"], ERAS, key); O.update({f"{v}|{ln}|{e[0]}|{key}": [round(a, 3), round(t, 2)] for e, (a, t) in zip(ERAS, s)}); print(f"  {v:16s}" + fm(s))
        if ln == "1-1000":
            w = (np.clip(d["X"][:, K("wild")], 0, .999) * 3).astype(int) * 3 + (np.clip(d["X"][:, K("up250")], 0, .999) * 3).astype(int); print("\n== 1-1000, link inside groups of equal wildness and equal 12-month change")
            for v, z in V.items(): s = say(cells(d["ti"], z, y, groups=w), d["dates"], ERAS, "link"); O.update({f"{v}|groups|{e[0]}|link": [round(a, 3), round(t, 2)] for e, (a, t) in zip(ERAS, s)}); print(f"  {v:16s}" + fm(s))
        if ln != "201-1000":
            print(f"\n== list {ln}: other holding times, favourites / picks, 2004-12 and 2013-19"); A = d["A"]; dt = d["ti"] + 1; hb = d["Y"][:, 4]; e = np.where(np.isfinite(hb), dt + np.nan_to_num(hb).astype(int), 0); yb = np.where(np.isfinite(hb), d["Y"][:, 3] - (A[np.minimum(e, len(A) - 1)] / A[np.minimum(dt, len(A) - 1)] - 1), np.nan)
            for h, yy in (("5 sessions", d["Y"][:, 0]), ("20 sessions", d["Y"][:, 2]), ("sold at the bounce", yb)):
                for v in NAMES: c = cells(d["ti"], V[v], yy); print(f"  {h:20s}{v:4s}" + fm(say(c, d["dates"], ERAS[:2])) + "  |" + fm(say(c, d["dates"], ERAS[:2], "pick")))
            calm = d["X"][:, K("weather")] > F.CALM; print(f"== list {ln}: calm weather and other weather apart, favourites, 2004-12 and 2013-19")
            for v in NAMES: print(f"  {v:4s} calm" + fm(say(cells(d["ti"][calm], V[v][calm], y[calm]), d["dates"], ERAS[:2])) + "  | other" + fm(say(cells(d["ti"][~calm], V[v][~calm], y[~calm]), d["dates"], ERAS[:2])))
        print(f"{time.time()-t0:.0f} s", flush=True)
    print("\n== the older years, R and its parts, favourites" + "".join(f"{e[0]:>17s}" for e in OLD))
    for n in ("us200", "us1000"):
        d = np.load(f"{F.ROOT}/{n}.npz"); g = d["dates"][d["ti"]] < np.datetime64("2004-01-01"); X, ti, y = d["X"][g], d["ti"][g], d["Y"][g, 1]
        for v, z in (("R", LN.rule(X)), ("strength alone", X[:, K("up120")]), ("dip alone", -X[:, K("z3")])): print(f"  {n:7s}{v:16s}" + fm(say(cells(ti, z, y), d["dates"], OLD)) + "   picks" + fm(say(cells(ti, z, y), d["dates"], OLD, "pick")))
    G = lambda v, l, e, k="fav": O[f"{v}|{l}|{e}|{k}"]; best = max(G(v, "1-1000", "2004-19")[1] for v in NAMES); pick = next(v for v in NAMES if G(v, "1-1000", "2004-19")[1] >= best - .5); E = ("2004-12", "2013-19"); print("\nthe choice:", pick)
    GATE = {"a favourites above 0 in both eras, t 3 or more over 2004-19 (1-1,000)": all(G(pick, "1-1000", e)[0] > 0 for e in E) and G(pick, "1-1000", "2004-19")[1] >= 3, "b above 0 on the 200 most traded in both eras": all(G(pick, "1-200", e)[0] > 0 for e in E), "c link inside equal groups above 0 in both eras": all(G(pick, "groups", e, "link")[0] > 0 for e in E),
            "d better than strength alone and the dip alone": all(G(pick, "1-1000", "2004-19")[0] > G(x, "1-1000", "2004-19")[0] for x in ("strength alone", "dip alone")), "e the picks of the 200 beat the average by more than 0.4 points in both eras": all(G(pick, "1-200", e, "pick")[0] > .4 for e in E)}
    for k, v in GATE.items(): print(f"  {'HOLDS' if v else 'FAILS'}  {k}")
    print("  =>", "on to the exam" if all(GATE.values()) else "the round ends here"); O["pick"] = pick; O["gate"] = {k: bool(v) for k, v in GATE.items()}; json.dump(O, open(os.path.join(F.HERE, "judge134.json"), "w"), indent=0); print(f"{time.time()-t0:.0f} s")


def joined(pick):
    """the addendum: J = equal votes of round 133's place and the chosen version, 2005-19."""
    E = [("2005-12", "2005-01-01", "2012-12-31"), ("2013-19", "2013-01-01", "2019-12-31"), ("2005-19", "2005-01-01", "2019-12-31")]; O = {}; fm = lambda L: "".join(f"   {a:+6.2f} ({t:+5.1f})" for a, t in L); t0 = time.time()
    for ln, src, lo in (("1-200", "us200", 0), ("201-1000", "us1000", 200), ("1-1000", "us1000", 0)):
        d = load(src, "2005-01-01"); w = np.load(f"{F.ROOT}/why_{src}.npz"); z = np.load(f"{F.ROOT}/{src}.npz"); g = z["dates"][z["ti"]] >= np.datetime64("2005-01-01"); Q = w["Q"][g]; rep = w["report3"][g]; V = versions(d); u = np.unique(d["ti"], return_inverse=True)[1]; V = {"J": pos(Q + V[pick], u), "Q": Q, pick: V[pick], "strength alone": V["strength alone"], "dip alone": V["dip alone"], **{f"J with {k}": pos(Q + V[k], u) for k in ("R", "T", "RT") if k != pick and k in V}}; m = d["rk"] > lo
        for h, k in (("10 sessions", 1), ("20 sessions", 2), ("5 sessions", 0)):
            C = {v: cells(d["ti"][m], x[m], d["Y"][m, k]) for v, x in V.items()}
            for key in ("fav", "pick", "low", "link"):
                print(f"\n== {h}, list {ln}, {dict(fav='favourites (highest tenth)', pick='picks (highest 2.5%)', low='lowest tenth', link='link')[key]}" + "".join(f"{e[0]:>17s}" for e in E))
                for v, c in C.items(): s = say(c, d["dates"], E, key); O.update({f"{v}|{h}|{ln}|{e[0]}|{key}": [round(a, 3), round(t, 2)] for e, (a, t) in zip(E, s)}); print(f"  {v:16s}" + fm(s))
        if ln == "1-1000":
            gr = (np.clip(d["X"][:, K("wild")], 0, .999) * 3).astype(int) * 3 + (np.clip(d["X"][:, K("up250")], 0, .999) * 3).astype(int); print("\n== 1-1000, link inside equal groups, 10 sessions"); [(lambda s: (O.update({f"{v}|groups|{e[0]}": [round(a, 3), round(t, 2)] for e, (a, t) in zip(E, s)}), print(f"  {v:16s}" + fm(s))))(say(cells(d["ti"], V[v], d["Y"][:, 1], groups=gr), d["dates"], E, "link")) for v in ("J", "Q", pick)]
        for lab, q in (("the picks of " + pick + ", with a report in the last 3 sessions", rep == 1), ("the picks of " + pick + ", without one", rep == 0)):            # information: does the reason matter for the dips this round buys?
            y = d["Y"][:, 1]; a = pd.Series(y).groupby(u).transform("mean").values; h = m & q & (V[pick] > .95) & np.isfinite(y); x = pd.Series(100 * (y - a)[h]).groupby(d["ti"][h]).mean(); t = d["dates"][x.index.values]; print(f"  {ln}: {lab} (highest 5%), 10 sessions" + "".join(f"   {x[(t >= np.datetime64(p)) & (t <= np.datetime64(e))].mean():+5.2f} ({nw(x[(t >= np.datetime64(p)) & (t <= np.datetime64(e))].values, 20):+4.1f})" for _, p, e in E) + f"   [{int(h.sum())}]")
        print(f"{time.time()-t0:.0f} s", flush=True)
    G = lambda v, h, l, e, k="fav": O[f"{v}|{h}|{l}|{e}|{k}"]; e2 = ("2005-12", "2013-19"); H = "10 sessions"
    GATE = {"a favourites above 0 in both eras, t 3 or more over 2005-19 (1-1,000)": all(G("J", H, "1-1000", e)[0] > 0 for e in e2) and G("J", H, "1-1000", "2005-19")[1] >= 3, "b above 0 on the 200 most traded in both eras": all(G("J", H, "1-200", e)[0] > 0 for e in e2), "c link inside equal groups above 0 in both eras": all(O[f"J|groups|{e}"][0] > 0 for e in e2),
            "d better than strength alone and the dip alone": all(G("J", H, "1-1000", "2005-19")[0] > G(x, H, "1-1000", "2005-19")[0] for x in ("strength alone", "dip alone")), "e the picks of the 200 beat the average by more than 0.4 points in both eras": all(G("J", H, "1-200", e, "pick")[0] > .4 for e in e2),
            "f a higher average and a higher t than each of its two parts": all(G("J", H, "1-1000", "2005-19")[k] > G(v, H, "1-1000", "2005-19")[k] for v in ("Q", pick) for k in (0, 1))}
    print("\nthe joined mark J = Q +", pick)
    for k, v in GATE.items(): print(f"  {'HOLDS' if v else 'FAILS'}  {k}")
    print("  =>", "J goes into the exam" if all(GATE.values()) else "J is not taken"); O["gate"] = {k: bool(v) for k, v in GATE.items()}; json.dump(O, open(os.path.join(F.HERE, "joined134.json"), "w"), indent=0)


if __name__ == "__main__": joined(sys.argv[2]) if sys.argv[1:2] == ["joined"] else main()
