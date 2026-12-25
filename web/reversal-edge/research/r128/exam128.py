"""Round 128, step 3.   python3 exam128.py rehearse   (Saudi 2013-19 in the place of 2020-26, Malaysia and Thailand in the place of the Gulf: only to see that the code works)
R128_OPEN=1 R121_OPEN=1 python3 exam128.py exam      (once, after the addendum)"""
import sys, json, numpy as np, pandas as pd, lib128 as L
MODE = sys.argv[1]; assert (MODE == "exam") == L.OPEN; RULE = dict(A=dict(kind="assembly", k=7, y=.02), B=dict(kind="board", k=2, y=0.)); rng = np.random.default_rng(128)


def pick(P, E, r, **kw): return L.trade(P, E[(E.kind == r["kind"]) & (E.y >= r["y"])], r["k"], 0, **kw)


def line(T): return f"n {len(T):4d}, after costs {100*T.r.mean():+.2f}% each ({100*(T.r>0).mean():.0f}% above 0), over the market {100*T.x.mean():+.2f}% (t by weeks {L.tw(T):.1f})"


def random_choice(P, E, T, n=500):
    """the same days, another share that can be traded and has no payout within ten sessions"""
    near = np.zeros(P["el"].shape, bool); [near.__setitem__((slice(max(0, i - 10), i + 11), j), True) for i, j in zip(E.i, E.j)]; m = np.zeros(n); skip = 0
    for a, b in zip(T.a.values, T.b.values):
        q = np.flatnonzero(P["el"][a - 1] & ~near[(a + b) // 2]); r = P["O"][b, q] / P["O"][a, q] - 1; bad = P["jump"][a:b + 1, q].any(0); r = r[np.isfinite(r) & ~bad]
        if len(r) < 5: skip += 1; continue                                                # (repair after the first run: on a few days nearly every share has a payout near; such a trade is left out of the comparison)
        m += rng.choice(r, n)
    if skip: print(f"   (random comparison without {skip} trades: no other share to choose from on those days)")
    return (1 + m / (len(T) - skip)) * (1 - L.COST) - 1


if __name__ == "__main__":
    S = L.saudi(); E0 = L.events(S); lo, hi = ("2020-01-01", "2026-12-24") if L.OPEN else ("2013-01-01", "2019-12-31"); out = {}
    if L.OPEN: G = {m: L.gulf(m) for m in ("kuwait", "qatar", "dubai")}; [print(f"{m}: payouts in Yahoo's list {g['fix'][0]}, counted {g['fix'][1]}, left out: listed twice {g['fix'][2]}, impossible {g['fix'][3]}") for m, g in {"saudi": S, **G}.items()]
    else:
        import learn128 as LN; G = {m: LN.country(m) for m in ("malaysia", "thailand", "taiwan")}
    EG = {m: L.events(g, (2, 1), (6, 30)) for m, g in G.items()}
    for nm, r in RULE.items():
        E = E0[(E0.date >= lo) & (E0.date <= hi)]; T = pick(S, E, r); print(f"\n=== rule {nm}: {r['kind']} payouts of {100*r['y']:.0f}% or more, bought at the open of D-{r['k']}, sold at the open of D ==="); ok = []
        ok.append(T.r.mean() > 0 and T.x.mean() > 0 and L.tw(T) >= 2 and (T.r > 0).mean() >= .55); print(f"1. Saudi {lo[:4]}-{hi[:4]}: {line(T)} -> {'HOLDS' if ok[-1] else 'FAILS'}")
        print("   by year: " + "  ".join(f"{y} {100*g.r.mean():+.2f}/{100*g.x.mean():+.2f} ({len(g)})" for y, g in T.groupby(T.date.dt.year)) + "   (after costs / over the market)"); T3 = T[T.date >= "2023"]; print("   2023-26: " + line(T3)) if len(T3) else None
        Q = {m: pick(G[m], EG[m], r) for m in G}; Q = {m: q[q.date >= "2010-01-01"] for m, q in Q.items()}; al = pd.concat(Q.values()); up = sum(q.x.mean() > 0 for q in Q.values() if len(q)); ok.append(len(al) >= 60 and al.x.mean() > 0 and L.tw(al) >= 2 and up >= 2)
        print(f"2. other markets, all years: {line(al) if len(al) else 'no trades'} -> {'HOLDS' if ok[-1] else 'FAILS'}"); [print(f"   {m:9s} {line(q)}" + (f"; to 2019 {100*q[q.date<'2020'].x.mean():+.2f}%, from 2020 {100*q[q.date>='2020'].x.mean():+.2f}%" if len(q) else "")) for m, q in Q.items() if len(q)]
        z = random_choice(S, E, T); ok.append(T.r.mean() > np.percentile(z, 95)); print(f"3. random other shares on the same days: middle {100*np.median(z):+.2f}%, 95th place {100*np.percentile(z,95):+.2f}%, the rule {100*T.r.mean():+.2f}% (better than {100*(z<T.r.mean()).mean():.0f}%) -> {'HOLDS' if ok[-1] else 'FAILS'}")
        d, l = pick(S, E, r, cost=.008), pick(S, E, r, late=1); ok.append(d.r.mean() > 0 and l.r.mean() > 0); print(f"4. double costs: {100*d.r.mean():+.2f}% (over the market {100*d.x.mean():+.2f}%); bought a day late: {100*l.r.mean():+.2f}% (over the market {100*l.x.mean():+.2f}%) -> {'HOLDS' if ok[-1] else 'FAILS'}")
        if L.OPEN: O = pick(S, E0[(E0.date >= "2010-06-01") & (E0.date < "2013-01-01")], r); print("   older years, 2010-12: " + line(O)); H = pick(S, E0[(E0.date >= "2013-01-01") & (E0.date < "2020-01-01")], r); print("   the practice years again, 2013-19: " + line(H))
        w = T.groupby(pd.Grouper(key="buy", freq="W-SAT")).size(); print(f"   trades a year {len(T)/((pd.Timestamp(hi)-pd.Timestamp(lo)).days/365.25):.0f}; most bought in one week {w.max()}; worst trade {100*T.r.min():+.1f}%, best {100*T.r.max():+.1f}%, middle {100*T.r.median():+.2f}%"); out[nm] = [bool(x) for x in ok]
    print("\nlines 1 to 4:", {k: ["holds" if x else "FAILS" for x in v] for k, v in out.items()})
