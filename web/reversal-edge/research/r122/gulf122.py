"""Round 122: Strategy A as it is, in Kuwait, Qatar and Dubai.   python3 gulf122.py   (up to 2019)      R121_OPEN=1 python3 gulf122.py   (2020-26, only if step 1 holds)"""
import os, sys, json, pickle, time, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r121"))
import lib121 as L, judge121 as J, exam121 as X
if L.FIX: HERE = os.path.join(HERE, "repaired"); os.makedirs(HERE, exist_ok=True)
OPEN = L.OPEN; PER = [("06-12", "2006-01-01", "2012-12-31"), ("13-16", "2013-01-01", "2016-12-31"), ("17-19", "2017-01-01", "2019-12-31"), ("13-19", "2013-01-01", "2019-12-31")] + ([("20-26", "2020-01-01", "2026-12-23"), ("23-26", "2023-01-01", "2026-12-23")] if OPEN else [])


def eng(P, B, s, z=-2.22, wl=-1.87):
    B.PCT = pd.DataFrame(np.where(B.EL, s, np.nan)).rank(axis=1, pct=True).values; a = L.LE.strategy_a(B, gated=False, zl=z, wl=wl); return B, dict(cand=a["cand"], rank=a["rank"], exit=np.zeros((B.T, B.N), bool), out=None)


def account(d, side=.004, late=0, a="2006-01-01", b=None, cap=40, slots=10, w=.025, per_day=2, **k):
    P, e = J.pool({mk: eng(*d[mk], **k) for mk in d}, slots=slots, w=w); e["per_day"] = per_day; e["cap"] = cap; r = L.MU.account(P, [e], start=a, end=b or L.END, side=side, late=late); return r, P, e


def twins(d, tr, ix, n=200, seed=122):
    """for each buy: random shares of the same market's list that evening, same entry open, same exit open."""
    g = np.random.default_rng(seed); off = {}; o = 0
    for mk in d: off[mk] = o; o += d[mk][1].N
    R = np.full((len(tr), n), np.nan)
    for q, (i, j, a, b) in enumerate(zip(tr.i.values, tr.j.values, tr.d1.values, tr.xo.values)):
        mk = [m for m in d if off[m] <= j][-1]; P, B, _ = d[mk]; t0 = B.dates.searchsorted(ix[a]); t1 = min(B.dates.searchsorted(ix[b]) if b >= 0 else B.T - 1, B.T - 1); c = np.flatnonzero(B.EL[t0 - 1]) if t0 > 0 else []
        if len(c) and t0 < B.T: x = g.choice(c, n); R[q] = B.Of[t1, x] / B.Of[min(t0, B.T - 1), x] * (.996 / 1.004) - 1
    return R


if __name__ == "__main__":
    t0 = time.time(); Q = pickle.load(open(os.path.join(L.ROOT, f"scores{L.TAG}.pkl"), "rb")); d = {mk: (Q["P"][mk], X.book(Q["P"][mk]), X.score(Q["P"][mk], Q["D"][Q["D"].mk == mk])) for mk in L.MK}; (e, inv, tr, miss), P, E = account(d); ix = P["dates"]; tr["buy"] = ix[tr.d1.values]; O = {}
    pf = lambda e: [J.perf(e, a, b) for _, a, b in PER]; print(f"{'growth a year / worst fall, 0.8% costs, idle money earns nothing':66s}" + "".join(f"{p:>13s}" for p, *_ in PER))
    def show(nm, e, t=""): q = pf(e); O[nm] = {p[0]: [float(v["g"]), float(v["dd"])] for p, v in zip(PER, q)}; print(f"  {nm:64s}" + "".join(f"{100*v['g']:+7.2f}/{100*v['dd']:4.1f} " for v in q) + t); return {p[0]: v for p, v in zip(PER, q)}
    m = show("Strategy A in three Gulf markets", e); [show("  only " + mk, account({mk: d[mk]})[0][0]) for mk in L.MK]; show("  costs 1.2%", account(d, side=.006)[0][0]); show("  a day late", account(d, late=1)[0][0]); both = show("  costs 1.2% and a day late", account(d, side=.006, late=1)[0][0]); show("  line -2.0 / -1.7", account(d, z=-2., wl=-1.7)[0][0]); show("  line -2.5 / -2.1", account(d, z=-2.5, wl=-2.1)[0][0]); show("  held 20 sessions", account(d, cap=20)[0][0]); show("  held 60 sessions", account(d, cap=60)[0][0])
    R = twins(d, tr, ix); tr["twin"] = np.nanmean(R, axis=1); print(f"\n  trades: {'':28s}" + "".join(f"{p:>13s}" for p, *_ in PER)); rows = {"how many": lambda z: f"{len(z)}", "won": lambda z: f"{100*(z.net > 0).mean():.0f}%", "average after costs": lambda z: f"{100*z.net.mean():+.2f}%", "random twins, average": lambda z: f"{100*z.twin.mean():+.2f}%", "better than the twins by (points)": lambda z: f"{100*(z.net - z.twin).mean():+.2f}"}
    for nm, f in rows.items(): print(f"  {nm:36s}" + "".join(f"{f(tr[(tr.buy >= a) & (tr.buy <= b)]):>13s}" if ((tr.buy >= a) & (tr.buy <= b)).any() else f"{'':>13s}" for _, a, b in PER))
    g = np.random.default_rng(5); w = tr.w.values; pick = R[np.arange(len(tr))[:, None], g.integers(0, R.shape[1], (len(tr), 200))]; beat = {}
    for p, a, b in PER: k = ((tr.buy >= a) & (tr.buy <= b)).values; beat[p] = float((np.nansum(pick[k] * w[k][:, None], 0) < (tr.net.values * w)[k].sum()).mean()) if k.any() else np.nan
    print("  share of 200 random accounts (same evenings, random shares) it beats: " + ", ".join(f"{p} {100*v:.0f}%" for p, v in beat.items())); tm = lambda p: tr[(tr.buy >= dict((q[0], q[1]) for q in PER)[p]) & (tr.buy <= dict((q[0], q[2]) for q in PER)[p])]; O["beat"] = beat
    print("  buys by year:", tr.groupby(tr.buy.dt.year).size().to_dict()); sa = pickle.load(open(os.path.join(L.TOP, "r107", "saudi_long109.pkl"), "rb"))["A"].loc[:L.END]
    def side_by_side(x, y): z = pd.concat([x.dropna(), y.dropna()], axis=1, sort=True).ffill().loc["2012-12-30":].dropna().pct_change().fillna(0); return (1 + z.sum(axis=1)).cumprod()
    print(); b0 = show("the Saudi plan alone", sa); b1 = show("the Saudi plan and the Gulf plan in one account", side_by_side(sa, e)) if True else None; rt = lambda q, p: q[p]["g"] / max(q[p]["dd"], 1e-9)
    if not OPEN: x = tm("13-19"); a_ = x.net.mean() > 0 and (x.net - x.twin).mean() >= .005; b_ = m["06-12"]["g"] > 0 and m["13-19"]["g"] > 0; print("\nstep 1 (a)", "HOLDS" if a_ else "FAILS", "(b)", "HOLDS" if b_ else "FAILS", "| step 2:", "yes" if a_ and b_ else "no, the round ends"); json.dump(O, open(os.path.join(HERE, "design122.json"), "w"), indent=0)
    else:
        x = tm("20-26"); LN = [("1 average trade above 0 and 0.5 points above its twins, 2020-26", x.net.mean() > 0 and (x.net - x.twin).mean() >= .005), ("2 better than 95% of 200 random accounts, 2020-26", beat["20-26"] >= .95), ("3 growth 1% or more with a fall of 8% or less in 2020-26, above 0 in 2023-26", m["20-26"]["g"] >= .01 and m["20-26"]["dd"] <= .08 and m["23-26"]["g"] > 0), ("4 above 0 at 1.2% costs and a day late, 2020-26", both["20-26"]["g"] > 0), ("5 with the Saudi plan: more growth per point of fall in 2013-19 and 2020-26", rt(b1, "13-19") > rt(b0, "13-19") and rt(b1, "20-26") > rt(b0, "20-26"))]
        print("\nLines"); [print(("HOLDS " if ok else "FAILS ") + nm) for nm, ok in LN]; O["lines"] = {nm: bool(ok) for nm, ok in LN}; json.dump(O, open(os.path.join(HERE, "exam122.json"), "w"), indent=0); tr.to_pickle(os.path.join(L.ROOT, "trades122.pkl")); e.to_pickle(os.path.join(L.ROOT, "acct122.pkl"))
    print(f"{time.time()-t0:.0f}s")
