"""Round 117, the exam (PREREG.md, addendum). Opened once.
R117_OPEN=1 python3 exam117.py train | judge | luck | cut 2022-06-30 2021 2022 | cut 2024-06-28 2023 2024"""
import lib117 as L, learn117 as T7, books117 as B, numpy as np, pandas as pd, pickle, os, sys, json, time, warnings; warnings.filterwarnings("ignore")
from concurrent.futures import ProcessPoolExecutor
E = [("20-26", "2020-01-01", "2026-12-23"), ("23-26", "2023-01-01", "2026-12-23"), ("16-19", "2016-01-01", "2019-12-31"), ("12-15", "2012-01-01", "2015-12-31")]; f = lambda e: B.f(e, E)


def world(end=None): Z = L.panel(end=end); el = L.usable(Z); al = L.alike(Z); D, T7.FA, T7.FR = T7.table(Z, el, T7.facts(Z, el, al)); T7._X = Z["P"].index.values; return Z, el, D
def wide(D, Z): return {k: D.pivot(index="date", columns="sym", values=k).reindex(index=Z["P"].index, columns=Z["P"].columns).astype("float32") for k in ("simple", "line", "tree", "both")}


_W = None
def _rb(a):
    global _W
    if _W is None: _W = B.World()
    t, n, seed = a; W = _W; g = np.random.default_rng(seed); T, N = W.el.shape; can = [np.flatnonzero(x) for x in W.el.values]; i = t.i.values.astype(int); x = np.where(t.xo.values > 0, t.xo.values, T + 5).astype(int); w = t.w.values; out = []
    for _ in range(n):
        c = np.zeros((T, N), bool); ex = np.zeros((T, N), bool); sz = np.full((T, N), np.nan); hold = {}
        for k in range(len(i)):
            q = can[i[k]]; j = -1
            for _t in range(12):
                j_ = int(q[g.integers(len(q))])
                if hold.get(j_, -1) < i[k] and not c[i[k], j_]: j = j_; break
            if j < 0: continue
            c[i[k], j] = True; sz[i[k], j] = w[k]; hold[j] = x[k]
            if x[k] - 1 < T: ex[x[k] - 1, j] = True
        e, _i, _t2 = W.go([dict(cand=c, rank=np.zeros((T, N)), exit=ex, regime=None, slots=200, w=.025, per_day=200, cap=0, size=sz)], start="2019-12-02"); out.append([(B.perf(e, a_, b_)["g"], B.perf(e, a_, b_)["dd"]) for _, a_, b_ in E[:2]])
    return out


def pot(e, i, book=None, inv=None, bl=None, start="2004-12-31", side=.002):
    e = e.loc[start:]; i = i.reindex(e.index); free = (1 - i).clip(0, 1); r = e.pct_change().fillna(0); b = bl.reindex(e.index).ffill().fillna(0); q = book.reindex(e.index).ffill().pct_change().fillna(0) if book is not None else b
    c = side * free.diff().abs().fillna(0) * (inv.reindex(e.index).ffill().fillna(0) if inv is not None else 0); return (1 + r + free.shift(1).fillna(1) * q - c).cumprod()


if __name__ == "__main__":
    assert L.OPEN, "set R117_OPEN=1"; t0 = time.time(); arg = sys.argv[1]
    if arg == "train":
        Z, el, D = world(); print(len(D), "rows", f"{time.time()-t0:.0f}s", flush=True); imp = T7.scores(D, range(2019, 2027)); S = wide(D, Z); old = pickle.load(open(os.path.join(L.DATA, "score_design.pkl"), "rb"))["score"]; d = S["both"].loc["2019"]; o = old["both"].reindex(index=d.index, columns=d.columns); print("2019 learned again from the open data against the design run: largest difference", float((d - o).abs().max().max()), "| same places filled:", int((d.notna() == o.notna()).all().all()), "| largest difference by month:", " ".join(f"{m}:{v:.3f}" for m, v in (d - o).abs().max(axis=1).groupby(d.index.month).max().items()))
        Q = D[D.date >= "2020-01-01"]; T7.E = E[:2]; pe = Q.groupby("t").y20.transform("mean")
        for k in ("simple", "line", "tree", "both"): s = T7.links(Q, k); r = Q.groupby("t")[k].rank(pct=True); print(f"{k:7s}" + "".join(f" | {n} link {s.loc[a:b].mean():+.3f}, best tenth {100*(Q.y20-pe)[(Q.date >= a) & (Q.date <= b) & (r > .9)].mean():+.2f}%, best fifth {100*(Q.y20-pe)[(Q.date >= a) & (Q.date <= b) & (r > .8)].mean():+.2f}%, worst tenth {100*(Q.y20-pe)[(Q.date >= a) & (Q.date <= b) & (r <= .1)].mean():+.2f}%" for n, a, b in E[:2]) + " | by year " + " ".join(f"{y}:{v:+.2f}" for y, v in s.groupby(s.index.year).mean().items()), flush=True)
        q = pd.Series(imp, T7.FA); q = q.groupby([c[2:] if c.startswith("r_") else c for c in T7.FA]).sum().sort_values(ascending=False); print("what the trees read in 2026: " + ", ".join(f"{k} {100*v/q.sum():.0f}%" for k, v in q.head(16).items()))
        for k in S: S[k] = pd.concat([old[k].reindex(columns=S[k].columns).loc[:"2018-12-31"], S[k].loc["2019-01-01":]]).astype("float32")
        pickle.dump(dict(score=S), open(os.path.join(L.DATA, "score_open.pkl"), "wb")); print(f"{time.time()-t0:.0f}s"); sys.exit()
    if arg == "cut":
        cut, years = sys.argv[2], [int(y) for y in sys.argv[3:]]; Z, el, D = world(cut); T7.scores(D, years); S = wide(D, Z)["both"]; full = pickle.load(open(os.path.join(L.DATA, "score_open.pkl"), "rb"))["score"]; W = B.World(score=full); a = f"{years[0]}-01-01"; x = full["both"].loc[a:cut]; y = S.reindex(columns=x.columns).loc[a:cut]; print(f"cut {cut}, {a} on: largest score difference {float((x - y).abs().max().max()):.2e}; places filled the same {bool((x.notna() == y.notna()).all().all())}", flush=True)
        W2 = B.World(end=cut, score={"both": S.combine_first(full["both"].loc[:pd.Timestamp(a) - pd.Timedelta(days=1)]).reindex(index=Z["P"].index, columns=Z["P"].columns)}); T1 = W.go([W.engine("both")])[2]; T2 = W2.go([W2.engine("both")])[2]
        k = lambda W, t: {(W.names[int(j)], str(W.dates[int(d)].date())): (str(W.dates[int(o)].date()) if 0 < o < len(W.dates) else "") for j, d, o in zip(t.j, t.d1, t.xo) if a <= str(W.dates[int(d)].date()) <= cut}; A, C = k(W, T1), k(W2, T2); ex = sum(1 for q in C if q in A and (A[q] == C[q] or (C[q] == "" and (A[q] == "" or A[q] > cut)))); print(f"   trades bought {a} to {cut}: full data {len(A)}, cut data {len(C)}, the same buys {len(set(A) & set(C))}, the same sales {ex}  {time.time()-t0:.0f}s"); sys.exit()
    W = B.World(); T, N = W.el.shape; rate = pd.Series(W.rate, W.dates); bi = (1 + rate).cumprod(); spy = W.Z["spy"].dropna(); eng = lambda **k: [W.engine(k.pop("name", "both"), **k)]; e, inv, t = W.go(eng()); inv = inv.iloc[:, 0]; d = W.dates[t.d1.astype(int)]
    if arg == "luck":
        n = 400; q = t[d >= "2019-12-02"].reset_index(drop=True)
        with ProcessPoolExecutor(4) as ex: R = np.array(sum(ex.map(_rb, [(q, n // 4, 700 + z) for z in range(4)]), []))
        out = {}
        for c, (z, a, b) in enumerate(E[:2]): p = B.perf(e, a, b); G = R[:, c, 0]; out[z] = [float((G < p["g"]).mean()), float(np.median(G)), float(np.quantile(G, .95)), float(G.max())]; print(f"{z}: the rule {100*p['g']:+.1f}/{100*p['dd']:.1f}; {n} random books: middle {100*np.median(G):+.1f}/{100*np.median(R[:, c, 1]):.1f}, best twentieth from {100*np.quantile(G, .95):+.1f}, best {100*G.max():+.1f}; beaten {100*(G < p['g']).mean():.1f}%")
        json.dump(out, open(os.path.join(L.HERE, "luck117.json"), "w")); print(f"{time.time()-t0:.0f}s"); sys.exit()
    pm = lambda s, d: "  ".join(f"{n} {100*s[(d >= a) & (d <= b)].mean():+.2f}" for n, a, b in E); ab = W.above(t); lines = {}; P = {n: B.perf(e, a, b) for n, a, b in E}; BI = {n: B.perf(bi, a, b) for n, a, b in E}; PE = {n: B.perf(W.peer, a, b) for n, a, b in E}
    print("usable papers a day:", {y: int(W.el.loc[str(y)].sum(1).median()) for y in range(2019, 2027)}); print(f"\n{'growth a year / worst fall':52s}\n{'bills':52s}{f(bi)}\n{'S&P 500 fund':52s}{f(spy)}\n{'average usable paper, always owned':52s}{f(W.peer)}")
    def st(nm, en, W_=W, mask=None, **k):
        x, iv, u = W_.go(en, **k); du = W_.dates[u.d1.astype(int)]; a = W_.above(u); o = (du >= "2020-01-01"); lines[nm] = dict(perf={n: [round(B.perf(x, a_, b_)["g"], 4), round(B.perf(x, a_, b_)["dd"], 4)] for n, a_, b_ in E}, above=[round(float(a[(du >= a_) & (du <= b_)].mean()), 5) for _, a_, b_ in E]); print(f"{nm:52s}{f(x)} | above the average paper {pm(a, du)} | {o.sum()/6.98:.0f} trades a year, {100*(u.net[o] > 0).mean():.0f}% won, {100*u.net[o].mean():+.2f}%", flush=True); return x, iv.iloc[:, 0], u
    st("THE RULE", eng()); o = d >= "2020-01-01"; print(f"   in papers {100*inv.loc['2020':].mean():.0f}% of the money (most {100*inv.loc['2020':].max():.0f}%), held {np.nanmean(np.where(t.xo[o] > 0, t.xo[o] - t.d1[o], np.nan)):.0f} sessions; by year (rule / average paper): " + " ".join(f"{y}:{100*(B.perf(e, f'{y}-01-01', f'{y}-12-31')['g']):+.0f}/{100*(B.perf(W.peer, f'{y}-01-01', f'{y}-12-31')['g']):+.0f}" for y in range(2013, 2026)) + "; above by year " + " ".join(f"{y}:{100*v:+.2f}" for y, v in ab.groupby(d.year).mean().items()))
    print("\nStress"); st("0.8% costs", eng(), side=.004); st("one session late", eng(), late=1); keep = W.P["Of"]; W.P["Of"] = W.fill(W.Z["M"]); st("filled at the day's average price", eng()); W.P["Of"] = W.fill(W.C); st("filled at the next close", eng()); W.P["Of"] = keep; st("0.8% costs and late", eng(), side=.004, late=1); WT = B.World(tax=.3, score=W.score); st("30% of payments lost to tax", [WT.engine("both")], WT)
    lp = np.log(W.C.ffill()); hi = (lp - lp.rolling(250, min_periods=100).max()).values; vol = np.nan_to_num(lp.diff().rolling(60, min_periods=40).std().values, nan=9); tw = np.array([(W.co == x).sum() > 1 for x in W.co])[None, :]; M = lambda m: np.broadcast_to(m, (T, N)); st("LINE 9: only papers at most 15% below the high", eng(mask=M(hi > -.15))); st("  the same, 0.8% costs", eng(mask=M(hi > -.15)), side=.004); st("only papers at most 7% below the high", eng(mask=M(hi > -.07))); st("daily swing at most 0.9%", eng(mask=M(vol < .009))); st("both limits (15%, 0.9%)", eng(mask=M((hi > -.15) & (vol < .009)))); st("only papers with a twin", eng(mask=M(tw)))
    rng = np.random.default_rng(117); gr = []
    for _ in range(40):
        q = rng.random(len(t)) < .01; m = pd.Series(1., W.dates); [m.__setitem__(W.dates[int(x)], m[W.dates[int(x)]] * (1 - .025 * (.8 + n_))) for x, n_ in zip(t.xo[q], t.net[q]) if x > 0]; gr.append([B.perf(e * m.cumprod(), a, b) for _, a, b in E[:2]])
    G = [(np.mean([x[z]["g"] for x in gr]), np.mean([x[z]["dd"] for x in gr])) for z in (0, 1)]; print(f"{'graves: 1% of the trades lose 80%':52s}" + "  ".join(f"{E[z][0]} {100*G[z][0]:+.1f}/{100*G[z][1]:.1f}" for z in (0, 1)))
    print("\nVariants")
    for nm, k in (("best 5%", dict(buy=.95)), ("best 20%", dict(buy=.8)), ("out below 0.3", dict(sell=.3)), ("out below 0.4", dict(sell=.4)), ("out below 0.6", dict(sell=.6)), ("out below 0.7", dict(sell=.7)), ("5% places", dict(w=.05)), ("2 buys a day", dict(per_day=2)), ("line only", dict(name="line")), ("tree only", dict(name="tree")), ("simple gap", dict(name="simple"))): st(nm, eng(**k))
    W5 = B.World(minval=5e5, score=W.score); st("papers with $0.5m a day", [W5.engine("both")], W5)
    nine = {(b_, s_): W.go(eng(buy=b_, sell=s_))[0].pct_change().fillna(0) for b_ in (.8, .9, .95) for s_ in (.4, .5, .6)}; wf = pd.Series(0., W.dates); ch = {}
    for y in range(2014, 2027): z = {k: B.perf((1 + v).cumprod(), "2012-01-01", f"{y-1}-12-31") for k, v in nine.items()}; b_ = max(z, key=lambda k: z[k]["g"] / max(z[k]["dd"], .01)); ch[y] = b_; wf.loc[str(y)] = nine[b_].loc[str(y)]
    print(f"{'yearly choice among nine neighbours':52s}{B.f((1 + wf.loc['2013-12-31':]).cumprod(), E[:3])}   chosen " + " ".join(f"{y}:{v[0]}/{v[1]}" for y, v in ch.items() if y >= 2019))
    x = t[o]; c = (x.net * x.w).groupby(W.co[x.j.astype(int)]).sum().sort_values(ascending=False); print("share of the 2020-26 profit by company:", {k: f"{100*v/c.sum():.0f}%" for k, v in c.head(12).items()}, "| losers", {k: f"{100*v/c.sum():.0f}%" for k, v in c.tail(6).items()}, "|", len(c), "companies"); dep = pd.Series(hi[x.i.astype(int), x.j.astype(int)], x.index); print("depth below the year's high when bought: " + "  ".join(f"{a}: {len(g)} trades {100*g.net.mean():+.2f}% above {100*ab[g.index].mean():+.2f}, {100*(g.net > 0).mean():.0f}% won" for a, g in x.groupby(pd.cut(dep, [-9, -.3, -.15, -.07, -.03, .01]))))
    print("worst trades:", [(W.names[int(r.j)], str(W.dates[int(r.d1)].date()), f"{100*r.net:+.0f}%") for r in x.sort_values("net").head(10).itertuples()])
    sys.path.insert(0, os.path.join(L.HERE, "../r114")); import lib114 as L4, books114 as B4; assert L4.OPEN, "set R114_OPEN=1 too"; import exam114 as X4, explore114c as C3; WD = B4.World(score=pickle.load(open(os.path.join(L.BASE, "r114", "score_open.pkl"), "rb"))["score"]); bl = np.broadcast_to(np.isin(WD.grp, X4.BT)[None, :], WD.el.shape); ed, idd, td = WD.go([WD.engine("both", mask=bl, **X4.RULE)]); idd = idd.iloc[:, 0]; EE = E + [("12-26", "2012-01-01", "2026-12-23")]
    p0 = pot(ed, idd, bl=rate, start="2011-12-30"); p1 = pot(ed, idd, e, inv, rate, start="2011-12-30"); m9 = W.go(eng(mask=M(hi > -.15))); p2 = pot(ed, idd, m9[0], m9[1].iloc[:, 0], rate, start="2011-12-30"); print("\nOne pot"); [print(f"{nm:52s}{B.f(p_, EE)}") for nm, p_ in (("discount book, rest in bills", p0), ("discount book, twins in its free money", p1), ("discount book, twins at most 15% below the high", p2))]; mc = lambda a, b: np.corrcoef(a.resample("ME").last().pct_change().loc["2020":].values[:-1], b.resample("ME").last().pct_change().loc["2020":].values[:-1])[0, 1]; print("link by month with the discount book 2020-26:", round(float(mc(e.loc["2019-11":], ed.loc["2019-11":].reindex(e.loc["2019-11":].index))), 2))
    lk = json.load(open(os.path.join(L.HERE, "luck117.json"))); q0 = {n: B.perf(p0, a, b) for n, a, b in E[:2]}; q1 = {n: B.perf(p1, a, b) for n, a, b in E[:2]}; l9 = lines["LINE 9: only papers at most 15% below the high"]; R = lines["THE RULE"]; two = ("20-26", "23-26"); ok5 = all(lines[k]["perf"]["20-26"][0] > BI["20-26"]["g"] for k in ("0.8% costs", "one session late", "filled at the day's average price"))
    z = [("1 growth at least 1 point above bills in both", all(P[n]["g"] >= BI[n]["g"] + .01 for n in two)), ("2 worst fall at most 20% and at most half of the average paper's", P["20-26"]["dd"] <= .2 and P["20-26"]["dd"] <= .5 * PE["20-26"]["dd"]), ("3 trades 0.3 points above the average paper after costs, both", all(v >= .003 for v in R["above"][:2])), ("4 beats 95% of 400 random books, both", all(lk[n][0] >= .95 for n in two)), ("5 above bills with 0.8% costs, late, average price", ok5), ("6 one pot with the discount book: more growth, and per point of fall not lower, both", all(q1[n]["g"] > q0[n]["g"] and q1[n]["g"] / q1[n]["dd"] >= q0[n]["g"] / q0[n]["dd"] for n in two)), ("7 graves: 2020-26 still above 0", G[0][0] > 0), ("9 only papers near their high: above bills and 0.3 above peers, both", all(l9["perf"][n][0] > BI[n]["g"] for n in two) and all(v >= .003 for v in l9["above"][:2]))]
    print("\nPass lines"); [print(("PASS  " if k else "FAIL  ") + nm) for nm, k in z]; json.dump(dict(rule=P, bills=BI, peer=PE, lines=lines, graves=G, pot={"before": q0, "after": q1}, passed={nm: bool(k) for nm, k in z}), open(os.path.join(L.HERE, "exam117.json"), "w"), indent=1); pickle.dump(dict(e=e, inv=inv, t=t, names=W.names, dates=W.dates, co=W.co), open(os.path.join(L.DATA, "rule_open.pkl"), "wb")); print(f"{time.time()-t0:.0f}s")
