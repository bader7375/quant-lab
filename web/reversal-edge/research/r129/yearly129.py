"""Round 129: rule A of round 128 for yearly payers only.   R128_OPEN=1 R121_OPEN=1 python3 yearly129.py"""
import os, sys, pickle, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r128")); import lib128 as L, account128 as AC; import importlib; rng = np.random.default_rng(129)


def yearly(P, first, last):
    E = L.events(P, first, last); keep = []
    for s, g in E.groupby("s"):
        ds = g.date.values
        for x in g.itertuples():
            gap = (np.datetime64(x.date) - ds) / np.timedelta64(1, "D"); md = (x.date.month, x.date.day); old = [pd.Timestamp(d) for d, q in zip(ds, gap) if 330 < q <= 800]
            keep.append((x.Index, first <= md <= last and not ((gap > 0) & (gap <= 330)).any() and any(first <= (o.month, o.day) <= last for o in old) and not L.REIT(s)))
    k = pd.Series(dict(keep)).reindex(E.index).astype(bool); return E, E[k & (E.y >= .02)]


def closes(P, T):
    """the same trades sold at the close of D: after costs, and over the market (half of the market's day D)"""
    a, i, j = T.a.values, T.b.values, T.j.values; r = P["C"][i, j] / P["O"][a, j] - 1 - L.COST; m = np.exp(P["cum"][i] - P["cum"][a]) * np.sqrt(np.exp(P["cum"][i + 1] - P["cum"][i])) - 1; return T.assign(r=r, x=r - m)


def random_choice(P, E, T, n=500):
    near = np.zeros(P["el"].shape, bool); [near.__setitem__((slice(max(0, i - 10), i + 11), j), True) for i, j in zip(E.i, E.j)]; m = np.zeros(n); k = 0
    for a, b in zip(T.a.values, T.b.values):
        q = np.flatnonzero(P["el"][a - 1] & ~near[(a + b) // 2]); r = P["O"][b, q] / P["O"][a, q] - 1; r = r[np.isfinite(r) & ~P["jump"][a:b + 1, q].any(0)]
        if len(r) >= 5: m += rng.choice(r, n); k += 1
    return (1 + m / k) * (1 - L.COST) - 1


def line(T): return f"n {len(T):4d}, after costs {100*T.r.mean():+.2f}% each ({100*(T.r>0).mean():.0f}% above 0), over the market {100*T.x.mean():+.2f}% (t by weeks {L.tw(T):.1f})"


if __name__ == "__main__":
    assert L.OPEN; S = L.saudi(); E0, E = yearly(S, (3, 1), (6, 30)); E = E[E.date >= "2013"]; T = L.trade(S, E, 7, 0); ok = {}; a, b = T[T.date < "2020"], T[T.date >= "2020"]; h = lambda v: "HOLDS" if v else "FAILS"
    ok[1] = all(q.r.mean() > 0 and q.x.mean() > 0 for q in (a, b)) and L.tw(T) >= 2 and (T.r > 0).mean() >= .55
    print("1. Saudi yearly payers"); [print(f"   {nm:8s} {line(q)}") for nm, q in (("2013-19", a), ("2020-26", b), ("2023-26", T[T.date >= "2023"]), ("all", T))]; print("   by year (after costs / over the market): " + "  ".join(f"{y} {100*g.r.mean():+.1f}/{100*g.x.mean():+.1f} ({len(g)})" for y, g in T.groupby(T.date.dt.year))); print("   ->", h(ok[1]))
    G, Q, QC = {}, {}, {}
    for m in ("kuwait", "qatar", "dubai"): g = L.gulf(m); e0, e = yearly(g, (2, 1), (6, 30)); q = L.trade(g, e, 7, 0); q = q[q.date >= "2010"]; Q[m], QC[m] = q, closes(g, q); G[m] = (g, e)
    al, ac = pd.concat(Q.values()), pd.concat(QC.values()); ok[2] = al.x.mean() > 0 and L.tw(al) >= 2 and sum(q.x.mean() > 0 for q in Q.values()) >= 2 and al[al.date >= "2020"].x.mean() > 0 and ac.x.mean() > 0 and ac[ac.date >= "2020"].x.mean() > 0
    print("2. Gulf yearly payers 2010-26: " + line(al)); [print(f"   {m:7s} {line(q)}; from 2020 {100*q[q.date>='2020'].x.mean():+.2f}% | sold at the close of D: {100*QC[m].x.mean():+.2f}% (t {L.tw(QC[m]):.1f}), from 2020 {100*QC[m][QC[m].date>='2020'].x.mean():+.2f}%") for m, q in Q.items()]; print(f"   all, sold at the close of D: {line(ac)}; from 2020 {100*ac[ac.date>='2020'].x.mean():+.2f}% (t {L.tw(ac[ac.date>='2020']):.1f}) -> {h(ok[2])}")
    z = random_choice(S, E0, T); ok[3] = T.r.mean() > np.percentile(z, 95); print(f"3. random other shares on the same days: middle {100*np.median(z):+.2f}%, 95th place {100*np.percentile(z,95):+.2f}%, the rule {100*T.r.mean():+.2f}% -> {h(ok[3])}")
    d, l, c = L.trade(S, E, 7, 0, cost=.008), L.trade(S, E, 7, 0, late=1), closes(S, T); ok[4] = min(d.r.mean(), l.r.mean(), c.r.mean()) > 0; print(f"4. double costs {100*d.r.mean():+.2f}%, a day late {100*l.r.mean():+.2f}%, sold at the close of D {100*c.r.mean():+.2f}% (over the market {100*d.x.mean():+.2f}, {100*l.x.mean():+.2f}, {100*c.x.mean():+.2f}%; 2020-26 {100*d[d.date>='2020'].x.mean():+.2f}, {100*l[l.date>='2020'].x.mean():+.2f}, {100*c[c.date>='2020'].x.mean():+.2f}%) -> {h(ok[4])}")
    day = pd.DatetimeIndex(S["d"][(S["d"] >= "2012-12-30") & (S["d"] <= "2026-12-23")]); A = pickle.load(open(os.path.join(L.TOP, "r107", "saudi_long109.pkl"), "rb"))["A"].reindex(day, method="ffill").pct_change().fillna(0); res = {}; print(f"5. growth a year / worst fall{'':47s}" + "".join(f"{p[0]:>16s}" for p in AC.P))
    def bk(w, gulf=False, cost=.004):
        r = AC.path(S, T, day, w, 20, cost / 2)[0].reindex(day).fillna(0)
        if gulf:
            for m, (g, e) in G.items(): q = L.trade(g, e, 7, 0); q = q[q.date >= "2013"]; x = AC.path(g, q, day, w, 20, cost / 2)[0]; r = r + x.groupby(day[np.minimum(day.searchsorted(x.index), len(day) - 1)]).sum().reindex(day).fillna(0)
        return r
    for nm, r in (("Strategy A alone", A), ("with the Saudi yearly payouts, 2.5% each", A + bk(.025)), ("  5% each", A + bk(.05)), ("with Saudi and Gulf yearly payouts, 2.5% each", A + bk(.025, True)), ("  double costs on them", A + bk(.025, True, .008)), ("the Saudi payouts alone, 2.5% each", bk(.025)), ("Saudi and Gulf payouts alone, 2.5% each", bk(.025, True))): res[nm] = [AC.perf(r, *p[1:]) for p in AC.P]; print(f"   {nm:72s}" + "".join(f"{x:+9.1f} /{y:5.1f}" for x, y in res[nm]))
    p0, p1 = res["Strategy A alone"], res["with the Saudi yearly payouts, 2.5% each"]; ok[5] = all(y[0] > x[0] and y[1] <= x[1] + 1 for x, y in zip(p0, p1)); print("   ->", h(ok[5])); print("lines 1 to 5:", {k: h(v) for k, v in ok.items()})
    s = T[T.date >= "2014"].sample(20, random_state=129).sort_values("date"); print("6. the sample to look up, Saudi: " + "; ".join(f"{x.s} D {x.date.date()} (buy {S['d'][x.a].date()}, {x.div:.3f})" for x in s.itertuples())); gz = al[al.date >= "2014"].sample(10, random_state=129).sort_values("date"); print("   Gulf: " + "; ".join(f"{x.s} D {x.date.date()} (buy {x.buy.date()}, {100*x.y:.1f}%)" for x in gz.itertuples()))
