"""Round 135: the exam of the lean, part A, seven lines (PREREG.md). R131_OPEN=1: 2020-26 with the check 2023-26; without it a rehearsal on 2013-19 and 2016-19.
python3 exam135.py"""
import lean135 as L, os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
import exam134 as E4
F, J, P, K, nw = L.F, L.J, L.P, L.K, L.nw; WIN = E4.WIN; (A, a0, a1), (Z, z0, z1) = WIN; TEN = ("Q", "R", "T", "RT", "J", "J with T", "J with RT", "strength alone", "dip alone", "stretch alone")


def ten(folder, first):
    """favourites minus average of every evening for the ten marks of rounds 133 and 134, 1-1,000. folder: design or open."""
    root = F.ROOT; F.ROOT = os.path.join(P.TOP, "r134", folder)
    try:
        d = L.load("us1000", first); V = J.versions(d); u = d["u"]; m = {"Q": d["Q"], "J": d["J"], **{k: V[k] for k in ("R", "T", "RT", "strength alone", "dip alone", "stretch alone")}}
        for k in ("T", "RT"): g = np.isfinite(m[k]); x = np.full(len(g), np.nan); x[g] = J.pos((d["Q"] + m[k])[g], np.unique(u[g], return_inverse=True)[1]); m["J with " + k] = x
        o = {k: J.cells(d["ti"], m[k], d["Y"][:, 1]).fav for k in TEN}; return pd.DataFrame({k: pd.Series(v.values, pd.DatetimeIndex(d["dates"][v.index.values])) for k, v in o.items()})
    finally: F.ROOT = root


def rechoice():
    """every January the mark with the highest t so far (since 2005) is used for the next year."""
    S = ten("design", "2005-01-01"); S = pd.concat([S.loc[:"2019-12-31"], ten("open", "2020-01-01")]) if P.OPEN else S; out = []; who = {}
    for y in range(int(a0[:4]), int(a1[:4]) + 1):
        past = S.loc[:f"{y-1}-12-31"].iloc[:-11]; t = {k: nw(past[k].dropna().values, 20) for k in TEN}; b = max(t, key=t.get); who[y] = b; out.append(S.loc[str(y), b])
    x = pd.concat(out).dropna(); return who, {e: [float(x.loc[p:q].mean()), float(nw(x.loc[p:q].values, 20))] for e, p, q in WIN}, S


def abroad():
    """R in the other countries (they have no such reports): favourites of every market and evening, one line a week over all markets."""
    O = {}; fold = ["design", "open"] if P.OPEN else ["design"]; W = []
    for f in fold:
        z = np.load(f"{P.TOP}/r134/{f}/world.npz"); g = np.isfinite(z["Y"][:, 1]) & ((z["day"] >= np.datetime64("2020-01-01")) if f == "open" else True); X, y, mk, day = z["X"][g], z["Y"][g, 1], z["mk"][g], z["day"][g]; key = mk.astype("int64") * 100000 + z["ti"][g]; u = np.unique(key, return_inverse=True)[1]; o = np.argsort(u, kind="stable"); X, y, mk, day, u = X[o], y[o], mk[o], day[o], u[o]
        r = J.pos(L.LN.rule(X), u); n = np.bincount(u); a = np.bincount(u, y) / n; h = r >= .9; f_ = np.bincount(u, y * h) / np.maximum(np.bincount(u, h), 1) - a; first = np.r_[0, np.cumsum(n)[:-1]]; W.append(pd.DataFrame(dict(x=100 * f_, mk=z["names"][mk[first]], day=day[first]))[n >= 30])
    D = pd.concat(W); D["week"] = pd.DatetimeIndex(D.day).to_period("W").to_timestamp(); w = D.groupby("week").x.mean(); E = [("1997-2004", "1997", "2004"), ("2005-12", "2005", "2012"), ("2013-19", "2013", "2019")] + ([("2020-26", "2020", "2026"), ("2023-26", "2023", "2026")] if P.OPEN else [])
    for e, p, q in E: x = w.loc[p:q]; m = D[(D.week >= p) & (D.week <= q + "-12-31")].groupby("mk").x.mean(); O[e] = [float(x.mean()), float(nw(x.values, 6)), int((m > 0).sum()), int(len(m))]
    return O


def main():
    t0 = time.time(); O = {}; D = {n: L.load(n, a0) for n in ["us200p", "us1000"] + (["us2000"] if P.OPEN else [])}; fm = lambda s: "   ".join(f"{e[0]}: {a:+.2f} (t {t:+.1f})" for e, (a, t) in zip(WIN, s))
    for n, d in D.items():
        V = {"J": d["J"], "R": d["R"], "Q": d["Q"], "strength alone": d["X"][:, K("up120")], "dip alone": -d["X"][:, K("z3")]}
        for lab, z in V.items():
            for h, k in ((10, 1), (20, 2), (5, 0)):
                c = J.cells(d["ti"], z, d["Y"][:, k]); O[f"{lab}|{n}|{h}"] = {q: J.say(c, d["dates"], WIN, q) for q in ("fav", "pick", "low", "link")}
                if h == 10 or lab == "J": print(f"  {n:7s} {lab:15s}{h:>3d} sessions  favourites {fm(O[f'{lab}|{n}|{h}']['fav'])} | picks {fm(O[f'{lab}|{n}|{h}']['pick'])} | lowest tenth {fm(O[f'{lab}|{n}|{h}']['low'])} | link {fm(O[f'{lab}|{n}|{h}']['link'])}")
        c = J.cells(d["ti"], d["J"], d["Y"][:, 1]); y = pd.DatetimeIndex(d["dates"][c.index.values]).year; O[f"by year|{n}"] = {int(a): [round(float(x), 2) for x in b] for a, b in zip(sorted(set(y)), c[["fav", "low", "avg"]].groupby(y).mean().values)}; print(f"  {n:7s} J by year, favourites: " + "  ".join(f"{a} {b[0]:+.2f}" for a, b in O[f"by year|{n}"].items()))
        w = d["X"][:, K("weather")] > F.CALM; O[f"weather|{n}"] = {lab: J.say(J.cells(d["ti"][g], d["J"][g], d["Y"][g, 1]), d["dates"], WIN) for lab, g in (("calm", w), ("other", ~w))}; print(f"  {n:7s} J, calm weather {fm(O[f'weather|{n}']['calm'])} | other weather {fm(O[f'weather|{n}']['other'])}", flush=True)
    d = D["us1000"]; g = (np.clip(d["X"][:, K("wild")], 0, .999) * 3).astype(int) * 3 + (np.clip(d["X"][:, K("up250")], 0, .999) * 3).astype(int); O["groups"] = J.say(J.cells(d["ti"], d["J"], d["Y"][:, 1], groups=g), d["dates"], WIN, "link"); print("  link inside equal groups of wildness and strength", fm(O["groups"]))
    r, u = E4.luck(d, d["J"], d["Y"][:, 1], seed=135); O["luck"] = [float((u[:, k] < r[k]).mean()) for k in (0, 1)]; print("  better than", " / ".join(f"{100*x:.1f}%" for x in O["luck"]), "of 200 random marks with the same habits, best of them", " / ".join(f"{x:+.2f}" for x in u.max(0)), f"| {time.time()-t0:.0f} s", flush=True)
    who, re, S = rechoice(); O["rechoice"] = dict(who=who, **re); print("  chosen anew every January:", " ".join(f"{y}:{k}" for y, k in who.items()), "| favourites", "   ".join(f"{e}: {v[0]:+.2f} (t {v[1]:+.1f})" for e, v in re.items()))
    O["abroad"] = abroad(); print("  R in the other countries, one line a week: " + "   ".join(f"{e}: {v[0]:+.2f} (t {v[1]:+.1f}), above 0 in {v[2]} of {v[3]}" for e, v in O["abroad"].items()), flush=True)
    dates, of, cl, z3 = E4.prices(); q = D["us200p"]; f = int(np.searchsorted(dates.values, np.datetime64(a0))); O["account"] = {}
    for lab, kw in (("0.4%", {}), ("0.8%", dict(cost=.008)), ("a day late", dict(late=1)), ("0.1%", dict(cost=.001))): eq, tr = E4.book(of, cl, z3, q["A"], q["ti"], q["si"], q["J"], f, **kw); m = O["account"][lab] = E4.money(eq, tr, dates.values, f); print(f"  buying the picks on their own (not judged), {lab:11s}" + "   ".join(f"{w}: {v['growth']:+5.1f}% a year / worst fall {v['fall']:.0f}%, {v['trades']:.0f} trades a year, {v['won']:.0f}% won, mean {v['mean']:+.2f}%, against the average share {v['lead']:+.2f}" for w, v in m.items()))
    G = lambda lab, n, k="fav": O[f"{lab}|{n}|10"][k]
    X = {"1 1-1,000: favourites above 0 with t 2.5 or more, above 0 in the check years": G("J", "us1000")[0][0] > 0 and G("J", "us1000")[0][1] >= 2.5 and G("J", "us1000")[1][0] > 0, "2 the page's 200: favourites above 0 in both, lowest tenth below 0": all(x[0] > 0 for x in G("J", "us200p")) and G("J", "us200p", "low")[0][0] < 0}
    if P.OPEN: X["3 never seen, ranks 1,001 to 2,000: above 0 with t 1.65 or more, above 0 in the check years"] = G("J", "us2000")[0][0] > 0 and G("J", "us2000")[0][1] >= 1.65 and G("J", "us2000")[1][0] > 0
    X["4 better than 95% of random marks with the same habits"] = O["luck"][0] >= .95; X["5 better than strength alone, the dip alone and R alone"] = all(G("J", "us1000")[0][0] > G(k, "us1000")[0][0] for k in ("strength alone", "dip alone", "R")); X["6 the clean half alone: Q above 0 with t 1.65 or more, above 0 in the check years"] = G("Q", "us1000")[0][0] > 0 and G("Q", "us1000")[0][1] >= 1.65 and G("Q", "us1000")[1][0] > 0; X["7 chosen anew every January by the past alone: above 0"] = re[A][0] > 0
    print(); [print(f"  {'HOLDS' if v else 'FAILS'}  {k}") for k, v in X.items()]; print("  =>", "all lines hold: a lean for the map" if all(X.values()) else f"{sum(map(bool, X.values()))} of {len(X)} lines hold: no mark on the map", f"| {time.time()-t0:.0f} s"); O["lines"] = {k: bool(v) for k, v in X.items()}; json.dump(O, open(os.path.join(L.HERE, f"exam135{'' if P.OPEN else '_rehearsal'}.json"), "w"), indent=0, default=float)


if __name__ == "__main__": main()
