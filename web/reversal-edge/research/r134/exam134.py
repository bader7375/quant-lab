"""Round 134, step 4: the exam. 2020-26 is opened once (R131_OPEN=1), 2023-26 is the check. Without R131_OPEN the same code runs on 2013-19 and 2016-19 as a rehearsal.
python3 exam134.py J:R | R | T | RT | Q         (J:R = the joined mark with version R)"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
import facts134 as F, learn134 as LN, judge134 as J
from judge131 import nw
P, K = F.P, F.NAMES.index
WIN = [("2020-26", "2020-01-01", "2026-12-31"), ("2023-26", "2023-01-01", "2026-12-31")] if P.OPEN else [("2013-19", "2013-01-01", "2019-12-31"), ("2016-19", "2016-01-01", "2019-12-31")]; A0, Z0 = WIN[0][0], WIN[1][0]


def marks(d, src, name):
    """the mark (place 0 to 1 inside the evening's list) of every row."""
    V = J.versions(d); u = np.unique(d["ti"], return_inverse=True)[1]; z = np.load(f"{F.ROOT}/{src}.npz"); w = np.load(f"{F.ROOT}/why_{src}.npz"); g = z["dates"][z["ti"]] >= np.datetime64(WIN[0][1]); Q = w["Q"][g]
    return (J.pos(Q + V[name[2:]], u) if name.startswith("J:") else Q if name == "Q" else V[name]), V, Q


def grid(d, z, y):
    s = np.unique(d["si"]); t = np.unique(d["ti"]); a = np.searchsorted(t, d["ti"]); b = np.searchsorted(s, d["si"]); S = np.full((len(t), len(s)), np.nan, "float32"); Y = S.copy(); S[a, b] = z; Y[a, b] = y; return t, S, Y


def tenth(S, Y, q=.1):
    g = np.isfinite(Y) & np.isfinite(S); s = np.where(g, S, -9.); n = g.sum(1); k = np.maximum((n * q).round().astype(int), 1); o = np.argsort(-s, 1, kind="stable"); y = np.take_along_axis(np.where(g, Y, 0.), o, 1); c = np.cumsum(y, 1); return c[np.arange(len(n)), k - 1] / k - c[:, -1] / np.maximum(n, 1)


def luck(d, z, y, draws=200, seed=134):
    """marks with the same habits: each share keeps, all the way, the marks of another share."""
    t, S, Y = grid(d, z, y); day = d["dates"][t]; rng = np.random.default_rng(seed); g = [(day >= np.datetime64(a)) & (day <= np.datetime64(b)) for _, a, b in WIN]; real = tenth(S, Y); out = []; on = np.isfinite(S)
    for _ in range(draws): Q = S[:, rng.permutation(S.shape[1])]; Q = np.where(on & ~np.isfinite(Q), rng.uniform(0, 1, S.shape), np.where(on, Q, np.nan)); f = tenth(Q, Y); out.append([100 * np.nanmean(f[k]) for k in g])
    return [100 * np.nanmean(real[k]) for k in g], np.array(out)


def prices():
    dates, cols, M = P.load("o", "c"); c = F.F1.ffill(np.asarray(M["c"], "float32"), 60); o = np.asarray(M["o"], "float32"); of = pd.DataFrame(np.where(np.isfinite(o) & (o > 0), o, c)).bfill(limit=3).values.astype("float64"); lc = np.log(F.F1.ffill(np.asarray(M["c"], "float64"))); r = np.clip(np.diff(lc, axis=0, prepend=np.nan), -.25, .25); z3 = F.rolls(r, 3, 2) / (F.lag(F.std60(r), 3) * np.sqrt(3)); return dates, of, c.astype("float64"), z3


def book(of, cl, z3, A, ti, si, z, first, cut=.975, cost=.004, late=0, places=20, size=.05, a_day=3, hold=20):
    """buys the picks at the next open (best first), sells at the open after the bounce or after `hold` sessions. -> equity per session, trades (share, in, out, net result, the average share's result over the same days)."""
    T = len(of); by = {}; h = np.flatnonzero(z >= cut)
    for k in h[np.lexsort((si[h], -z[h], ti[h]))]: by.setdefault(int(ti[k]), []).append(int(si[k]))
    cash, pos, buys, sells, eq, tr = 1., {}, {}, {}, np.ones(T), []; e = 1.
    for t in range(first, T):
        for j in sells.pop(t, []):
            if j in pos: q = pos.pop(j); px = of[t, j] * (1 - cost / 2); cash += q[0] * px; tr.append((j, q[1], t, px / q[2] - 1, A[t] / A[q[1]] - 1))
        for j in buys.pop(t, []):
            amt = size * e
            if j in pos or len(pos) >= places or cash < amt * .999 or not of[t, j] > 0: continue
            px = of[t, j] * (1 + cost / 2); cash -= amt; pos[j] = [amt / px, t, px, False]
        e = cash + sum(q[0] * cl[t, j] for j, q in pos.items()); eq[t] = e
        for j, q in pos.items():
            if not q[3] and (z3[t, j] > 1 or t - q[1] + 1 >= hold): q[3] = True; sells.setdefault(t + 1 + late, []).append(j)
        n = min(a_day, places - sum(1 for q in pos.values() if not q[3])); buys.setdefault(t + 1 + late, []).extend([j for j in by.get(t, []) if j not in pos][:max(n, 0)])
    return eq[first:], pd.DataFrame(tr, columns=["j", "a", "b", "net", "avg"])


def money(eq, tr, days, first):
    o = {}
    for w, a, b in WIN:
        g = (days[first:] >= np.datetime64(a)) & (days[first:] <= np.datetime64(b)); e = eq[g]; i = np.flatnonzero(g)[0]; e = np.r_[eq[i - 1] if i else 1., e]; yrs = (len(e) - 1) / 252; d = 1 - (e / np.maximum.accumulate(e)).min(); x = tr[(days[tr.a.values] >= np.datetime64(a)) & (days[tr.a.values] <= np.datetime64(b))]
        o[w] = dict(growth=100 * ((e[-1] / e[0]) ** (1 / yrs) - 1), fall=100 * d, trades=len(x) / yrs, won=100 * float((x.net > 0).mean()), mean=100 * float(x.net.mean()), lead=100 * float((x.net - x.avg).mean()), avg=100 * float(x.avg.mean()), held=float((x.b - x.a).mean()))
    return o


def main(name):
    t0 = time.time(); D = {n: J.load(n, WIN[0][1]) for n in ["us200", "us1000"] + (["us2000"] if P.OPEN else [])}; O = {}; Z = {}; V = {}
    if not P.OPEN: D["us2000"] = None
    say = lambda c, key="fav": "   ".join(f"{e[0]}: {a:+.2f} (t {t:+.1f})" for e, (a, t) in zip(WIN, J.say(c, dts, WIN, key)))
    for n, d in D.items():
        if d is None: continue
        dts = d["dates"]; Z[n], V[n], q = marks(d, n, name)
        for lab, z in ((name, Z[n]), ("strength alone", V[n]["strength alone"]), ("dip alone", V[n]["dip alone"]), ("Q alone", q)) + tuple((k, V[n][k]) for k in ("R", "T", "RT") if k in V[n] and k != name):
            for h, k in (("10", 1), ("20", 2), ("5", 0)):
                c = J.cells(d["ti"], z, d["Y"][:, k]); O[f"{lab}|{n}|{h}"] = {key: J.say(c, dts, WIN, key) for key in ("fav", "pick", "low", "link")}
                if h == "10" or lab == name: print(f"{n:7s} {lab:15s}{h:>3s} sessions  favourites {say(c)} | picks {say(c, 'pick')} | lowest {say(c, 'low')} | link {say(c, 'link')}")
    d = D["us1000"]; dts = d["dates"]; g = (np.clip(d["X"][:, K("wild")], 0, .999) * 3).astype(int) * 3 + (np.clip(d["X"][:, K("up250")], 0, .999) * 3).astype(int); c = J.cells(d["ti"], Z["us1000"], d["Y"][:, 1], groups=g); O["groups"] = J.say(c, dts, WIN, "link"); print("inside equal groups, link", say(c, "link"))
    r, u = luck(d, Z["us1000"], d["Y"][:, 1]); O["luck"] = [float((u[:, k] < r[k]).mean()) for k in (0, 1)]; print("better than", " / ".join(f"{100*x:.0f}%" for x in O["luck"]), "of 200 random marks with the same habits, best of them", " / ".join(f"{x:+.2f}" for x in u.max(0)), f"| {time.time()-t0:.0f} s", flush=True)
    dates, of, cl, z3 = prices(); d = D["us200"]; f = int(np.searchsorted(dates.values, np.datetime64(WIN[0][1]))); B = {}
    for lab, kw in (("plain", {}), ("costs 0.8%", dict(cost=.008)), ("a day late", dict(late=1)), ("costs 0.1%", dict(cost=.001)), ("highest 5%", dict(cut=.95)), ("10 places of 10%", dict(places=10, size=.1)), ("sold after 10 sessions at most", dict(hold=10))):
        eq, tr = book(of, cl, z3, d["A"], d["ti"], d["si"], Z["us200"], f, **kw); B[lab] = money(eq, tr, dates.values, f); print(f"account, {lab:32s}" + "   ".join(f"{w}: {m['growth']:+5.1f}% a year / worst fall {m['fall']:.0f}%, {m['trades']:.0f} trades a year, {m['won']:.0f}% won, mean {m['mean']:+.2f}%, against the average share {m['lead']:+.2f}" for w, m in B[lab].items()))
    A = d["A"]; e = {}
    for w, a, b in WIN: g = np.flatnonzero((dates.values >= np.datetime64(a)) & (dates.values <= np.datetime64(b))); x = A[g]; e[w] = [100 * ((x[-1] / x[0]) ** (252 / len(g)) - 1), 100 * (1 - (x / np.maximum.accumulate(x)).min())]
    print("the average share of the 200, always held: " + "   ".join(f"{w}: {x[0]:+.1f}% / {x[1]:.0f}%" for w, x in e.items())); O["account"], O["average share"] = B, e; F10 = lambda lab, n: O[f"{lab}|{n}|10"]["fav"]
    L = {"1 the 1,000 most traded: favourites above 0 with t 2 or more, and above 0 in the check years": F10(name, "us1000")[0][0] > 0 and F10(name, "us1000")[0][1] >= 2 and F10(name, "us1000")[1][0] > 0, "2 the 200 most traded: above 0 in both": all(x[0] > 0 for x in F10(name, "us200"))}
    if P.OPEN: L["3 never seen, ranks 1,001 to 2,000: above 0 with t 1.65 or more, and above 0 in the check years"] = F10(name, "us2000")[0][0] > 0 and F10(name, "us2000")[0][1] >= 1.65 and F10(name, "us2000")[1][0] > 0
    L["4 better than 95% of random marks with the same habits"] = O["luck"][0] >= .95; L["5 better than strength alone and the dip alone"] = all(F10(name, "us1000")[0][0] > F10(x, "us1000")[0][0] for x in ("strength alone", "dip alone"))
    L["6 the picks of the 200 bought and sold: ahead of the average share after 0.4%, above 0 with 0.8% and a day late, the account makes money"] = all(B["plain"][w]["lead"] > 0 and B["costs 0.8%"][w]["mean"] > 0 and B["a day late"][w]["mean"] > 0 and B["plain"][w]["growth"] > 0 for w in (A0, Z0))
    print(); [print(f"  {'HOLDS' if v else 'FAILS'}  {k}") for k, v in L.items()]; print("  =>", "all lines hold" if all(L.values()) else f"{sum(map(bool, L.values()))} of {len(L)} lines hold: it does not pass", f"| {time.time()-t0:.0f} s"); O["lines"] = {k: bool(v) for k, v in L.items()}
    json.dump(O, open(os.path.join(F.HERE, f"exam134_{name.replace(':', '')}{'' if P.OPEN else '_rehearsal'}.json"), "w"), indent=0, default=float)


if __name__ == "__main__": main(sys.argv[1])
