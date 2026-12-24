"""Round 121: the schools compared, then the book of the chosen school.   python3 judge121.py            (years up to 2019)"""
import lib121 as L, os, sys, json, pickle, time, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
H = 40; SIDE = .004


def nw(x, k=9):
    """t-value of a mean of weekly numbers whose 40-session results overlap by eight weeks."""
    x = np.asarray(x, float); x = x[np.isfinite(x)]; n = len(x); e = x - x.mean(); v = (e @ e) / n + sum(2 * (1 - j / (k + 1)) * (e[j:] @ e[:-j]) / n for j in range(1, k + 1)); return x.mean() / np.sqrt(v / n)


def links(P, D, col):
    """one number a week: how well the order of the scores fits the order of the next 40 sessions, inside one market."""
    C, Of = P["C"], P["O"].fillna(P["C"]); y = np.log(Of.ffill().shift(-(H + 1)) / Of.shift(-1)).values; d = D.assign(y=y[D.ti.values, D.si.values]); w = np.asarray(pd.PeriodIndex(C.index, freq="W-SAT").astype(str)); last = pd.Series(range(len(C))).groupby(w).last().values; d = d[d.ti.isin(last) & d.y.notna() & d[col].notna()]
    a = d.groupby("date")[[col, "y"]].rank(); a["date"] = d.date.values; g = a.groupby("date"); n = g.size(); r = g[[col, "y"]].corr().iloc[0::2, 1].droplevel(1); hi = d[d.groupby("date")[col].rank(pct=True) > .8].groupby("date").y.mean(); al = d.groupby("date").y.mean(); return r[n >= 10], (hi - al)[n >= 10]


def engine(mk, P, D, col, buy=.90, sell=.50, day=4, out=None):
    B = L.book(P); s = np.full(P["C"].shape, np.nan); s[D.ti.values, D.si.values] = D[col].values; q = np.nan_to_num(pd.DataFrame(np.where(B.EL, s, np.nan)).rank(axis=1, pct=True).values, nan=-1.); fin = np.isfinite(B.Cl); o = L.LE.out_days(B) if out is None else out; when = L.fifth(B.dates, day); return B, dict(cand=B.EL & (q >= buy) & when[:, None], rank=q, exit=((q < sell) & fin & when[:, None]) | o[:, None], out=o)


def pool(E, slots=10, w=.075):
    """three markets as one pot: one calendar (a market that is closed keeps its last price and gives no signals), shares side by side."""
    ix = sorted(set().union(*[B.dates for B, _ in E.values()])); ix = pd.DatetimeIndex(ix); O_, C_, F_, ca, rk, ex = [], [], [], [], [], []
    for mk, (B, e) in E.items():
        at = ix.get_indexer(B.dates); full = lambda x, fill, ty: (lambda z: (z.__setitem__(at, x), z)[1])(np.full((len(ix), x.shape[1]), fill, ty)); c = full(B.Cl, np.nan, float); O_.append(pd.DataFrame(full(B.Of, np.nan, float)).ffill().values); C_.append(c); F_.append(pd.DataFrame(full(B.Cf, np.nan, float)).ffill().values)
        # an order given at a close is carried out at that market's next session: signals are moved to the evening before it
        nxt = np.r_[at[1:], len(ix)] - 1; z = np.zeros((len(ix), c.shape[1]), bool); z[nxt[nxt < len(ix)]] = e["cand"][nxt < len(ix)]; ca.append(z); x = np.zeros_like(z); x[nxt[nxt < len(ix)]] = e["exit"][nxt < len(ix)]; ex.append(x); r = np.full(z.shape, -1.); r[nxt[nxt < len(ix)]] = e["rank"][nxt < len(ix)]; rk.append(r)
    P = dict(dates=ix, Of=np.hstack(O_), Cl=np.hstack(C_), Cf=np.hstack(F_)); return P, dict(cand=np.hstack(ca), rank=np.hstack(rk), exit=np.hstack(ex), slots=slots, w=w, per_day=slots)


run = lambda E, a, b, side=SIDE, late=0, **k: (lambda P, e: L.MU.account(P, [e], start=a, end=b, side=side, late=late))(*pool(E, **k)); perf = lambda e, a, b: L.S6.perf(e.dropna(), a, b)
_S = {}
def rand(a):
    """a random book: the same days, weather, places and costs, but the score of every share is a slow random walk."""
    seed, a_, b_ = a; g = np.random.default_rng(seed); E = {}
    for mk, (P, D) in _S["d"].items():
        T, N = P["C"].shape; e = g.standard_normal((T, N)); x = np.empty_like(e); x[0] = e[0]
        for t in range(1, T): x[t] = .97 * x[t - 1] + np.sqrt(1 - .97 ** 2) * e[t]
        E[mk] = engine(mk, P, D.assign(r=x[D.ti.values, D.si.values]), "r", out=_S["o"][mk])
    e = run(E, a_, b_)[0]; return [perf(e, u, v)["g"] for _, u, v in _S["per"]]


if __name__ == "__main__":
    t0 = time.time(); Q = pickle.load(open(os.path.join(L.ROOT, "scores.pkl"), "rb")); PER = [("06-12", "2006-01-01", "2012-12-31"), ("13-16", "2013-01-01", "2016-12-31"), ("17-19", "2017-01-01", "2019-12-31"), ("13-19", "2013-01-01", "2019-12-31")]; R = {}; O = {}
    print(f"{'rank link x 100 with the next 40 sessions, weekly (t) / best fifth minus average share, %':92s}" + "".join(f"{p:>18s}" for p, *_ in PER))
    for s in ("S", "G", "B"):
        for mk in L.MK: R[s, mk] = links(Q["P"][mk], Q["D"][Q["D"].mk == mk], "s_" + s); print(f"  school {s}, {mk:82s}" + "".join((lambda z, h: f"{100*z.mean():+7.1f} ({nw(z):+.1f})/{100*h.mean():+4.1f}" if len(z) > 20 else f"{'':>18s}")(R[s, mk][0].loc[a:b], R[s, mk][1].loc[a:b]) for _, a, b in PER))
        al = pd.concat([R[s, mk][0].rename(mk).groupby(pd.PeriodIndex(R[s, mk][0].index, freq="W-SAT")).last() for mk in L.MK], axis=1).sort_index().mean(axis=1); al.index = al.index.start_time; R[s, "all"] = al; print(f"  school {s}, {'the three markets, equal weight':82s}" + "".join(f"{100*al.loc[a:b].mean():+7.1f} ({nw(al.loc[a:b]):+.1f})     " for _, a, b in PER))
        O[s] = dict(mean=float(np.mean([np.mean([R[s, mk][0].loc[a:b].mean() for mk in L.MK]) for _, a, b in PER[1:3]])), t=float(nw(al.loc["2013":"2019"])), windows=int(sum(R[s, mk][0].loc[a:b].mean() > 0 for mk in L.MK for _, a, b in PER[1:3])))
    best = max(O, key=lambda s: O[s]["mean"]); o = O[best]; a_ok = o["mean"] >= .05 and o["t"] >= 2 and o["windows"] >= 5; print("\nschools:", {k: {q: round(v, 3) for q, v in x.items()} for k, x in O.items()}, "| taken:", best, "| line a", "HOLDS" if a_ok else "FAILS")
    P3 = PER[1:]; d = {mk: (Q["P"][mk], Q["D"][Q["D"].mk == mk]) for mk in L.MK}; E = {mk: engine(mk, *d[mk], "s_" + best) for mk in L.MK}; e, inv, tr, miss = run(E, "2013-01-01", "2019-12-31"); print(f"\n{'the book, growth a year / worst fall, 0.8% costs':60s}" + "".join(f"{p:>14s}" for p, *_ in P3))
    show = lambda nm, e, x="": print(f"  {nm:58s}" + "".join((lambda p: f"{100*p['g']:+7.1f}/{100*p['dd']:5.1f} ")(perf(e, a, b)) for _, a, b in P3) + x); show("Gulf Leaders", e, f"| {len(tr)} trades, won {100*(tr.net > 0).mean():.0f}%, average {100*tr.net.mean():+.2f}%, held {float((tr.xo.where(tr.xo > 0) - tr.d1).mean()):.0f} sessions, money at work {100*inv.sum(axis=1).loc['2013':'2019'].mean():.0f}%")
    for mk in L.MK: show("only " + mk, run({mk: E[mk]}, "2013-01-01", "2019-12-31")[0])
    show("no costs", run(E, "2013-01-01", "2019-12-31", side=0)[0]); show("0.4% costs", run(E, "2013-01-01", "2019-12-31", side=.002)[0])
    for s in ("S", "G", "B"):
        if s != best: show(f"school {s} (not taken)", run({mk: engine(mk, *d[mk], "s_" + s) for mk in L.MK}, "2013-01-01", "2019-12-31")[0])
    hold = pd.concat([(lambda r, el, o: (r.where(el.shift(1).fillna(False)).mean(axis=1), r.where(el.shift(1).fillna(False)).mean(axis=1).where(~pd.Series(o, r.index).shift(2).fillna(True).astype(bool), 0)))(np.expm1(np.log(P["C"].ffill()).diff().clip(-.25, .25)), P["el"], E[mk][1]["out"])[i].rename((mk, i)) for mk, (P, _) in d.items() for i in (0, 1)], axis=1, sort=True).fillna(0)
    for i, nm in ((0, "all shares of the list, always held (no costs)"), (1, "all shares of the list, held only in calm weather (no costs)")): show(nm, (1 + hold[[c for c in hold.columns if c[1] == i]].mean(axis=1)).cumprod().loc["2012-12-31":])
    _S.update(d=d, o={mk: E[mk][1]["out"] for mk in L.MK}, per=P3)
    with ProcessPoolExecutor(4) as ex: Z = np.array(list(ex.map(rand, [(s, "2013-01-01", "2019-12-31") for s in range(200)], chunksize=5)))
    g = [perf(e, a, b)["g"] for _, a, b in P3]; beat = [(Z[:, i] < g[i]).mean() for i in range(len(P3))]; print(f"  {'200 random books: middle one':58s}" + "".join(f"{100*np.median(Z[:, i]):+7.1f}       " for i in range(len(P3))) + "\n" + f"  {'share of them the book beats':58s}" + "".join(f"{100*b:6.0f}%       " for b in beat))
    b_ok = g[-1] > 0 and beat[-1] >= .95; print("\nline b", "HOLDS" if b_ok else "FAILS", "| step 2:", "yes, with school " + best if a_ok and b_ok else "no, the round ends"); json.dump(dict(schools=O, taken=best, a=bool(a_ok), b=bool(b_ok), growth=g, beat=[float(x) for x in beat], go=bool(a_ok and b_ok)), open(os.path.join(L.HERE, "design121.json"), "w"), indent=0); print(f"{time.time()-t0:.0f}s")
