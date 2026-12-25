"""Round 121, step 2: 2020-26, once.   R121_OPEN=1 python3 learn121.py B; R121_OPEN=1 python3 exam121.py           (R121_END=2022-06-30 ... cut: only prints the trades up to the cut, for the truncation test)"""
import judge121 as J, lib121 as L, os, sys, json, pickle, time, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
PER = [("06-12", "2006-01-01", "2012-12-31"), ("13-19", "2013-01-01", "2019-12-31"), ("20-26", "2020-01-01", "2026-12-23"), ("23-26", "2023-01-01", "2026-12-23")]; RULE = dict(buy=.90, sell=.30, day=4, smooth=0); _S = {}


def eng(P, B, s, buy=.90, sell=.30, day=4, smooth=0):
    s = pd.DataFrame(s, B.dates); s = s.rolling(smooth, min_periods=max(1, smooth // 2)).mean() if smooth else s; q = np.nan_to_num(pd.DataFrame(np.where(B.EL, s.values, np.nan)).rank(axis=1, pct=True).values, nan=-1.); o = L.LE.out_days(B); when = L.fifth(B.dates, day)
    return B, dict(cand=B.EL & (q >= buy) & when[:, None] & ~o[:, None], rank=q, exit=((q < sell) & (q >= 0) & np.isfinite(B.Cl) & when[:, None]) | o[:, None], out=o)


def book(P):
    B = L.book(P); O = P["O"].fillna(P["C"]); B.Of = O.bfill().ffill().values; return B                   # a day without a trade carries the price of the next trade: an order waits for it


def score(P, D, col="s_B"): s = np.full(P["C"].shape, np.nan); s[D.ti.values, D.si.values] = D[col].values; return s
def go(d, a="2013-01-01", b=None, side=J.SIDE, late=0, slots=10, w=.075, **k): return J.run({mk: eng(P, B, s, **{**RULE, **k}) for mk, (P, B, s) in d.items()}, a, b or L.END, side=side, late=late, slots=slots, w=w)


def rand(seed):
    g = np.random.default_rng(seed); d = {}
    for mk, (P, B, s) in _S["d"].items():
        T, N = B.T, B.N; e = g.standard_normal((T, N)); x = np.empty_like(e); x[0] = e[0]
        for t in range(1, T): x[t] = .97 * x[t - 1] + np.sqrt(1 - .97 ** 2) * e[t]
        d[mk] = (P, B, np.where(np.isfinite(s), x, np.nan))
    e = go(d)[0]; return [J.perf(e, a, b)["g"] for _, a, b in PER[1:]]


if __name__ == "__main__":
    assert L.OPEN; t0 = time.time(); Q = pickle.load(open(os.path.join(L.ROOT, "scores_open.pkl" if "R121_END" not in os.environ else f"scores_{L.END}.pkl"), "rb")); d = {mk: (Q["P"][mk], book(Q["P"][mk]), score(Q["P"][mk], Q["D"][Q["D"].mk == mk])) for mk in L.MK}; names = np.concatenate([d[mk][0]["C"].columns for mk in L.MK]); P2 = PER[1:]
    e, inv, tr, miss = go(d); ix = J.pool({mk: eng(P, B, s) for mk, (P, B, s) in d.items()})[0]["dates"]; tr["sym"] = names[tr.j.values]; tr["buy"] = ix[tr.d1.values]; tr["sold"] = [ix[x] if x >= 0 else pd.NaT for x in tr.xo]
    if "R121_END" in os.environ: tr[["sym", "buy", "sold", "entry", "exit"]].to_pickle(os.path.join(L.ROOT, f"cut_{L.END}.pkl")); print("cut at", L.END, len(tr), "trades"); sys.exit()
    R = {mk: J.links(d[mk][0], Q["D"][Q["D"].mk == mk], "s_B") for mk in L.MK}; al = pd.concat([r[0].rename(mk).groupby(pd.PeriodIndex(r[0].index, freq="W-SAT")).last() for mk, r in R.items()], axis=1).sort_index().mean(axis=1); al.index = al.index.start_time; O = {}
    print(f"{'rank link x 100, 40 sessions (t) / best fifth minus average, %':66s}" + "".join(f"{p:>20s}" for p, *_ in PER)); [print(f"  {mk:64s}" + "".join(f"{100*r[0].loc[a:b].mean():+9.1f} ({J.nw(r[0].loc[a:b]):+.1f})/{100*r[1].loc[a:b].mean():+4.1f}" for _, a, b in PER)) for mk, r in R.items()]; lk = {p: (al.loc[a:b].mean(), J.nw(al.loc[a:b])) for p, a, b in PER}; print(f"  {'the three markets':64s}" + "".join(f"{100*lk[p][0]:+9.1f} ({lk[p][1]:+.1f})     " for p, *_ in PER)); y = al.groupby(al.index.year).mean(); print("  by year:", {int(k): round(100 * v, 1) for k, v in y.items() if k >= 2013})
    print(f"\n{'growth a year / worst fall, 0.8% costs, idle money earns nothing':66s}" + "".join(f"{p:>14s}" for p, *_ in P2)); pf = lambda e: {p: J.perf(e, a, b) for p, a, b in P2}
    def show(nm, e, tail=""): q = pf(e); O[nm] = {p: [round(float(v["g"]), 4), round(float(v["dd"]), 4)] for p, v in q.items()}; print(f"  {nm:64s}" + "".join(f"{100*v['g']:+7.1f}/{100*v['dd']:5.1f} " for v in q.values()) + tail, flush=True); return q
    for p, a, b in P2: z = tr[(tr.buy >= a) & (tr.buy <= b)]; O["trades " + p] = [len(z), float((z.net > 0).mean()), float(z.net.mean())]
    z = tr[tr.buy >= "2020-01-01"]; m = show("Gulf Leaders, the rule", e, f"| 2020-26: {len(z)/7:.0f} trades a year, {100*(z.net > 0).mean():.0f}% won, {100*z.net.mean():+.2f}% each, winners {100*z.net[z.net > 0].mean():+.1f}%, losers {100*z.net[z.net <= 0].mean():+.1f}%, {float((z.xo.where(z.xo > 0) - z.d1).mean()):.0f} sessions, at work {100*inv.sum(axis=1).loc['2020':].mean():.0f}%")
    for mk in L.MK: show("only " + mk, go({mk: d[mk]})[0])
    show("costs 0.4%", go(d, side=.002)[0]); show("costs 1.2%", go(d, side=.006)[0]); show("a day late", go(d, late=1)[0]); both = show("costs 1.2% and a day late", go(d, side=.006, late=1)[0])
    nb = [show(f"neighbour: {k}", go(d, **k)[0]) for k in [dict(buy=.85), dict(buy=.95), dict(sell=.2), dict(sell=.4), dict(sell=.5), dict(slots=8, w=.09375), dict(slots=15, w=.05), dict(smooth=10)] + [dict(day=i) for i in range(4)]]; O["mean of five weekdays 20-26"] = [float(np.mean([m["20-26"][k]] + [x["20-26"][k] for x in nb[-4:]])) for k in ("g", "dd")]; print("  mean of the five weekdays, 2020-26:", [round(100 * v, 1) for v in O["mean of five weekdays 20-26"]])
    al_ = {mk: np.expm1(np.log(P["C"].ffill()).diff().clip(-.25, .25)).where(P["el"].shift(1).fillna(False)).mean(axis=1) for mk, (P, B, s) in d.items()}; h = pd.DataFrame(al_).sort_index().fillna(0).mean(axis=1); show("all shares of the list, always held, no costs", (1 + h).cumprod()); h = pd.DataFrame({mk: al_[mk].where(~pd.Series(L.LE.out_days(d[mk][1]), al_[mk].index).shift(2).fillna(True).astype(bool), 0) for mk in L.MK}).sort_index().fillna(0).mean(axis=1); show("all shares of the list, only in calm weather, no costs", (1 + h).cumprod())
    _S.update(d=d)
    with ProcessPoolExecutor(4) as ex: Z = np.array(list(ex.map(rand, range(200), chunksize=5)))
    beat = {p: float((Z[:, i] < m[p]["g"]).mean()) for i, (p, *_) in enumerate(P2)}; print("  200 random books, middle one: " + ", ".join(f"{p} {100*np.median(Z[:, i]):+.1f}%" for i, (p, *_) in enumerate(P2)) + " | beaten: " + ", ".join(f"{p} {100*v:.0f}%" for p, v in beat.items()))
    os.environ["R114_OPEN"] = "1"; [sys.path.insert(0, os.path.join(L.CODE, x)) for x in ("../r114", "../r115", "../r120")]; import promise120 as PR, whole115 as W5
    X = PR.engines().loc["2012-12-31":]; g = e.dropna(); g = (g / g.iloc[0]).reindex(g.index.union(X.index)).ffill().loc["2012-12-31":].bfill(); print("\nwhole account, set back each January, growth a year / worst fall")
    A = {"half A + Leaders 50%, half Rebound 100 x1.5": [(.5, X["L50"]), (.5, X["R1.5"])], "40 / 40 / 20 Gulf Leaders": [(.4, X["L50"]), (.4, X["R1.5"]), (.2, g)], "half Strategy A, half Gulf Leaders": [(.5, X["A"]), (.5, g)], "Strategy A alone (live)": [(1., X["A"])], "a quarter each: A + Leaders 50%, Rebound x1.5, discount, Gulf": [(.25, X["L50"]), (.25, X["R1.5"]), (.25, X["D2.5"]), (.25, g)], "a third each without Gulf": [(1 / 3, X["L50"]), (1 / 3, X["R1.5"]), (1 / 3, X["D2.5"])]}; W = {k: show(k, W5.mix(v)) for k, v in A.items()}
    wk = pd.concat([X["L50"], X["R1.5"], X["D2.5"], g.rename("Gulf")], axis=1).ffill().resample("W-FRI").last().pct_change().dropna(); print("weekly link with the Gulf book, 2013-26:", wk.corr()["Gulf"].round(2).to_dict()); rt = lambda q, p: q[p]["g"] / q[p]["dd"]; b0, b1 = list(W.values())[:2]
    LN = [("1 link 0.04 or more with t 2 or more in 2020-26, above 0 in 2023-26", lk["20-26"][0] >= .04 and lk["20-26"][1] >= 2 and lk["23-26"][0] > 0), ("2 growth 5% a year or more in 2020-26, above 0 in 2023-26", m["20-26"]["g"] >= .05 and m["23-26"]["g"] > 0), ("3 worst fall in 2020-26 at most 20%", m["20-26"]["dd"] <= .20), ("4 better than 95% of 200 random books in 2020-26", beat["20-26"] >= .95), ("5 above 0 in 2020-26 at 1.2% costs and a day late together", both["20-26"]["g"] > 0), ("6 whole account: a fifth in the Gulf book raises growth per point of fall in 2013-19 and 2020-26", rt(b1, "13-19") > rt(b0, "13-19") and rt(b1, "20-26") > rt(b0, "20-26")), ("7a 80% of the neighbours above 0 in 2020-26", np.mean([x["20-26"]["g"] > 0 for x in nb]) >= .8)]
    print("\nLines"); [print(("HOLDS " if ok else "FAILS ") + nm) for nm, ok in LN]; O["lines"] = {nm: bool(ok) for nm, ok in LN}; O["link"] = {p: [float(a), float(b)] for p, (a, b) in lk.items()}; O["beat"] = beat; O["random"] = {p: float(np.median(Z[:, i])) for i, (p, *_) in enumerate(P2)}
    pickle.dump(dict(e=e, inv=inv, tr=tr, link=al), open(os.path.join(L.ROOT, "book_open.pkl"), "wb")); json.dump(O, open(os.path.join(L.HERE, "exam121.json"), "w"), indent=0); print(f"{time.time()-t0:.0f}s")
