"""Round 114, the exam (PREREG.md, addendum). Opened once.
R114_OPEN=1 python3 exam114.py train | judge | luck | cut 2021-06-30 2020 2021 | cut 2024-06-28 2022 2023 2024"""
import lib114 as L, learn114 as T4, books114 as B, explore114c as C3, explore114d as D4, numpy as np, pandas as pd, pickle, os, sys, json, time
from concurrent.futures import ProcessPoolExecutor
BASE = os.path.join(L.BASE, "r114"); E = [("20-26", "2020-01-01", "2026-12-23"), ("23-26", "2023-01-01", "2026-12-23"), ("13-19", "2013-01-01", "2019-12-31"), ("08-12", "2008-01-01", "2012-12-31"), ("05-26", "2005-01-01", "2026-12-23")]; f = lambda e: B.f(e, E); BT = ["bond", "muni", "preferred"]; RULE = dict(w=.025)


def scores(D, Z, years):
    """the registered models for the given years; day ranks as in learn114.main."""
    T4._D = D; jobs = [(Y, h, k) for Y in years for h in T4.HZ for k in ("line", "tree")]
    P = {f"{k}{h}": np.full(len(D), np.nan) for h in T4.HZ for k in ("line", "tree")}
    with ProcessPoolExecutor(4) as ex:
        for (Y, h, k), i, p in ex.map(T4.fit, jobs[::-1]): P[f"{k}{h}"][i] = p
    for c, v in P.items(): D[c] = v
    for k in ("line", "tree"): D[k] = D.groupby("t")[[f"{k}{h}" for h in T4.HZ]].rank(pct=True).mean(axis=1).where(D[f"{k}20"].notna())
    D["both"] = (D.groupby("t").line.rank(pct=True) + D.groupby("t").tree.rank(pct=True)) / 2; D["simple"] = -D["gapz60"]; return {k: D.pivot(index="date", columns="sym", values=k).reindex(index=Z["P"].index, columns=Z["P"].columns).astype("float32") for k in ("line", "tree", "both", "simple")}


def world(end=None):
    Z = L.panel(end=end); el = L.usable(Z); D, T4.FA, T4.FR = T4.table(Z, el, T4.facts(Z, el)); T4._X = Z["P"].index.values; return Z, el, D


def pots(): R = pickle.load(open(os.path.join(L.BASE, "r107", "risk111.pkl"), "rb")); return {s: R[(l, .002, 0)][:2] for s, l in ((1, "8 x 5% + 20 x 2.5%"), (1.5, "8 x 7.5% + 20 x 3.75%"), (2, "8 x 10% + 20 x 5%"))}


def above(W, t, side, peer): W.peer = peer; return W.above(t) - 2 * side                 # gross trade against gross peers, then the trade's own costs


if __name__ == "__main__":
    assert L.OPEN, "set R114_OPEN=1"; t0 = time.time(); arg = sys.argv[1]
    if arg == "train":
        Z, el, D = world(); print(len(D), "rows", f"{time.time()-t0:.0f}s", flush=True); S = scores(D, Z, range(2019, 2027)); old = pickle.load(open(os.path.join(BASE, "score_design.pkl"), "rb"))["score"]; d = S["both"].loc["2019"]; o = old["both"].reindex(index=d.index, columns=d.columns); print("2019 learned again from the open data against the design run: largest difference", float((d - o).abs().max().max()), "| same places filled:", int((d.notna() == o.notna()).all().all()))
        for k in ("line", "tree", "both"): S[k] = pd.concat([old[k].reindex(columns=S[k].columns).loc[:"2018-12-31"], S[k].loc["2019-01-01":]]).astype("float32")
        pickle.dump(dict(score=S), open(os.path.join(BASE, "score_open.pkl"), "wb")); D["both"] = D.both; Q = D[D.date >= "2019-01-01"]; pe = Q.groupby("t").y20.transform("mean")
        for k in ("simple", "line", "tree", "both"): s = T4.links(Q, k); r = Q.groupby("t")[k].rank(pct=True); print(f"{k:7s}" + "".join(f" | {n} link {s.loc[a:b].mean():+.3f}, best tenth {100*(Q.y20-pe)[(Q.date >= a) & (Q.date <= b) & (r > .9)].mean():+.2f}%, best twentieth {100*(Q.y20-pe)[(Q.date >= a) & (Q.date <= b) & (r > .95)].mean():+.2f}%, worst tenth {100*(Q.y20-pe)[(Q.date >= a) & (Q.date <= b) & (r <= .1)].mean():+.2f}%" for n, a, b in E[:2]) + " | by year " + " ".join(f"{y}:{v:+.2f}" for y, v in s.loc["2020":].groupby(s.loc["2020":].index.year).mean().items()), flush=True)
        print(f"{time.time()-t0:.0f}s"); sys.exit()
    if arg == "cut":
        cut, years = sys.argv[2], [int(y) for y in sys.argv[3:]]; Z, el, D = world(cut); S = scores(D, Z, years)["both"]; full = pickle.load(open(os.path.join(BASE, "score_open.pkl"), "rb"))["score"]; W = B.World(score=full); a, b = f"{years[0]}-01-01", cut; x = full["both"].loc[a:b]; y = S.reindex(columns=x.columns).loc[a:b]; print(f"cut {cut}, {a} to {b}: largest score difference {float((x - y).abs().max().max()):.2e}; days {len(x)}; places filled the same {bool((x.notna() == y.notna()).all().all())}", flush=True)
        g = np.isin(W.grp, BT)[None, :]; bl = np.broadcast_to(g, W.el.shape); W2 = B.World(end=cut, score={"both": S.combine_first(full["both"].loc[:pd.Timestamp(a) - pd.Timedelta(days=1)]).reindex(index=Z["P"].index, columns=Z["P"].columns)}); bl2 = np.broadcast_to(np.isin(W2.grp, BT)[None, :], W2.el.shape); T1 = W.go([W.engine("both", mask=bl, **RULE)])[2]; T2 = W2.go([W2.engine("both", mask=bl2, **RULE)])[2]
        k = lambda W, t: {(W.names[int(j)], str(W.dates[int(d)].date())): (str(W.dates[int(o)].date()) if 0 < o < len(W.dates) else "") for j, d, o in zip(t.j, t.d1, t.xo) if a <= str(W.dates[int(d)].date()) <= b}; A, C = k(W, T1), k(W2, T2); ex = sum(1 for q in C if q in A and (A[q] == C[q] or (C[q] == "" and (A[q] == "" or A[q] > b)))); print(f"   trades bought {a} to {b}: full data {len(A)}, cut data {len(C)}, the same buys {len(set(A) & set(C))}, the same sales {ex}  {time.time()-t0:.0f}s"); sys.exit()
    W = B.World(); rs = C3.bill(W.dates); rt = rs.values; T, N = W.el.shape; g = lambda *k: np.broadcast_to(np.isin(W.grp, k)[None, :], (T, N)); bl = g(*BT); r = np.log(W.C.ffill()).diff(); allp = W.peer.copy(); mk = lambda m: (1 + (np.exp(r) - 1).where((W.el & m).shift(1).fillna(False)).mean(axis=1).fillna(0)).cumprod(); bp = mk(bl); eng = lambda **k: [W.engine(k.pop("name", "both"), **{"mask": bl, **RULE, **k})]; bi = (1 + rs).cumprod(); spy = W.Z["spy"].dropna(); per = E[:2]
    e, inv, t = W.go(eng(), rate=rt); inv = inv.iloc[:, 0]
    if arg == "luck":
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 400; q = t[W.dates[t.d1.astype(int)] >= "2019-12-01"].reset_index(drop=True)
        with ProcessPoolExecutor(4) as ex: R = list(ex.map(C3._rb, [(q, bl, n // 4, 500 + z, rt) for z in range(4)]))
        G = np.vstack([x[0] for x in R]); DD = np.vstack([x[1] for x in R]); nm = [x[0] for x in B.E]; out = {}
        for z in ("20-26", "23-26"):
            c = nm.index(z); p = B.perf(e, *[(a, b) for m, a, b in B.E if m == z][0]); out[z] = [float((G[:, c] < p["g"]).mean()), float(np.median(G[:, c])), float(np.quantile(G[:, c], .9)), float(np.median(DD[:, c]))]; print(f"{z}: the rule {100*p['g']:+.1f}/{100*p['dd']:.1f}; {n} random books: middle {100*np.median(G[:, c]):+.1f}/{100*np.median(DD[:, c]):.1f}, best tenth from {100*np.quantile(G[:, c], .9):+.1f}, best {100*G[:, c].max():+.1f}; beaten {100*(G[:, c] < p['g']).mean():.1f}%")
        json.dump(out, open(os.path.join(L.HERE, "luck114.json"), "w")); print(f"{time.time()-t0:.0f}s"); sys.exit()
    d = W.dates[t.d1.astype(int)]; ab = above(W, t, .002, bp); aa = above(W, t, .002, allp); pm = lambda s, d=d: "  ".join(f"{n} {100*s[(d >= a) & (d <= b)].mean():+.2f}%" for n, a, b in E[:4]); print(f"usable bond-type funds a day: " + " ".join(f"{y}:{int((W.el & bl).loc[str(y)].sum(1).median())}" for y in range(2019, 2027)))
    print(f"\n{'growth a year / worst fall':46s}\n{'government bills':46s}{f(bi)}\n{'S&P 500 fund':46s}{f(spy)}\n{'average bond-type fund, always owned':46s}{f(bp.loc['2004-12-31':])}\n{'average of all funds, always owned':46s}{f(allp.loc['2004-12-31':])}\n{'THE RULE (20 x 2.5%, bills)':46s}{f(e)}   {len(t[d >= '2020-01-01'])/6.98:.0f} trades a year, {100*(t.net[d >= '2020-01-01'] > 0).mean():.0f}% won, average {100*t.net[d >= '2020-01-01'].mean():+.2f}%, invested {100*inv.loc['2020':].mean():.0f}%")
    print(f"{'  average trade above bond-type peers':46s}{pm(ab)}\n{'  average trade above all funds':46s}{pm(aa)}"); yr = e.resample("YE").last().pct_change(); yb = bp.resample("YE").last().pct_change(); ys = spy.resample("YE").last().pct_change(); print("  by year (rule / average bond-type fund / S&P 500): " + " ".join(f"{x.year}:{100*yr[x]:+.0f}/{100*yb[x]:+.0f}/{100*ys[x]:+.0f}" for x in yr.loc["2006":].index)); print("  above peers by year: " + " ".join(f"{y}:{100*v:+.2f}" for y, v in ab.groupby(d.year).mean().items())); k = W.grp[t.j.astype(int)]; o = d >= "2020-01-01"; print("  above peers by kind, 2020-26: " + " ".join(f"{x}:{100*ab[o & (k == x)].mean():+.2f}% ({(o & (k == x)).sum()})" for x in BT))
    lines = {}; P = {n: B.perf(e, a, b) for n, a, b in E}; S = {n: B.perf(spy, a, b) for n, a, b in E}; BI = {n: B.perf(bi, a, b) for n, a, b in E}; po = pots(); print("\nStress")
    def st(nm, en, W_=W, **k): x, iv, u = W_.go(en, rate=rt, **k); du = W_.dates[u.d1.astype(int)]; s = k.get("side", .002); a = above(W, u, s, bp); lines[nm] = dict(perf={n: [round(B.perf(x, a_, b_)["g"], 4), round(B.perf(x, a_, b_)["dd"], 4)] for n, a_, b_ in E}, above=[round(float(a[(du >= a_) & (du <= b_)].mean()), 5) for _, a_, b_ in E[:2]]); print(f"{nm:46s}{f(x)} | above peers {pm(a, du)}", flush=True); return x, iv.iloc[:, 0], a[(du >= '2020-01-01')].mean()
    h = st("0.8% costs", eng(), side=.004); l = st("one session late", eng(), late=1); st("0.8% costs and late", eng(), side=.004, late=1); keep = W.P["Of"].copy(); W.P["Of"] = W.C.values; st("filled at the next close", eng()); W.P["Of"] = keep; WT = B.World(tax=.3, score=W.score); st("30% of distributions lost", [WT.engine("both", mask=bl, **RULE)], WT)
    rng = np.random.default_rng(114); gr = []
    for _ in range(40):
        q = rng.random(len(t)) < .02; m = pd.Series(1., W.dates); [m.__setitem__(W.dates[int(x)], m[W.dates[int(x)]] * (1 - .025 * (.8 + n_))) for x, n_ in zip(t.xo[q], t.net[q]) if x > 0]; gr.append([B.perf(e * m.cumprod(), a, b) for _, a, b in per])
    print(f"{'graves: 2% of the trades lose 80%':46s}" + "  ".join(f"{n} {100*np.mean([x[z]['g'] for x in gr]):+.1f}/{100*np.mean([x[z]['dd'] for x in gr]):.1f}" for z, (n, _, _) in enumerate(per)))
    print("\nVariants"); vb = C3.swing(W); wb = C3.weather(W, bl); V = {}
    for nm, en in ([(f"places of {int(100*w)}%", eng(w=w)) for w in (.03, .04, .05)] + [("best 2.5%", eng(buy=.975)), ("best 10%", eng(buy=.9)), ("out below 0.4", eng(sell=.4)), ("out below 0.6", eng(sell=.6)), ("15 places", eng(slots=15)), ("25 places", eng(slots=25)), ("2 buys a day", eng(per_day=2)), ("line only", eng(name="line")), ("tree only", eng(name="tree")), ("simple gap Z 60", eng(name="simple")), ("no buys in the funds' own storm", eng(regime=wb > -.59, leave=False)), ("out in the funds' own storm", eng(regime=wb > -.59)), ("all funds", eng(mask=np.ones((T, N), bool))), ("share funds only", eng(mask=g("equity")))]): st(nm, en)
    x = W.engine("both", mask=bl); x["size"] = vb; st("places sized by swing (5% x 0.4%/swing)", [x]); el0 = W.el; W.el = el0 & bl; st("ranked among bond-type funds only", eng()); W.el = el0
    nine = {(b_, s_): W.go(eng(buy=b_, sell=s_), rate=rt)[0].pct_change().fillna(0) for b_ in (.9, .95, .975) for s_ in (.4, .5, .6)}; wf = pd.Series(0., W.dates); ch = {}
    for y in range(2008, 2027):
        z = {k: B.perf((1 + v).cumprod(), "2005-01-01", f"{y-1}-12-31") for k, v in nine.items()}; b_ = max(z, key=lambda k: z[k]["g"] / max(z[k]["dd"], .01)); ch[y] = b_; wf.loc[str(y)] = nine[b_].loc[str(y)]
    print(f"{'yearly walk-forward choice of nine':46s}{B.f((1 + wf.loc['2007-12-31':]).cumprod(), E[:4])}   chosen " + " ".join(f"{y}:{v[0]}/{v[1]}" for y, v in ch.items() if y >= 2019))
    print("\nUS pot (Rebound first, the rest in ...)"); Q = {}
    for s in (1, 1.5, 2):
        a_, i_ = po[s]; Q[s] = (D4.pot(a_, i_, bl=rs), D4.pot(a_, i_, e, inv, rs)); print(f"{'Rebound x' + str(s) + ', bills':46s}{f(Q[s][0])}\n{'Rebound x' + str(s) + ', this rule, bills':46s}{f(Q[s][1])}")
    x5 = W.go(eng(w=.05), rate=rt); print(f"{'Rebound x1.5, this rule with 5% places, bills':46s}{f(D4.pot(*po[1.5], x5[0], x5[1].iloc[:, 0], rs))}"); A, a0, a1 = P["20-26"], B.perf(Q[1.5][0], *E[0][1:]), B.perf(Q[1.5][1], *E[0][1:]); lk = json.load(open(os.path.join(L.HERE, "luck114.json"))) if os.path.exists(os.path.join(L.HERE, "luck114.json")) else {"20-26": [np.nan]}
    z = [("1 growth above 0 and above bills in both periods", all(P[n]["g"] > max(0, BI[n]["g"]) for n in ("20-26", "23-26"))), ("2 worst fall at most 20% and better per fall than the S&P 500", A["dd"] <= .20 and A["g"] / A["dd"] > S["20-26"]["g"] / S["20-26"]["dd"]), ("3 trade above its peers by 0.5 points or more", ab[o].mean() >= .005), ("4 beats 90% of 400 random books", lk["20-26"][0] >= .9), ("5 0.8% costs and a day late: above 0 and above peers", B.perf(h[0], *E[0][1:])["g"] > 0 and B.perf(l[0], *E[0][1:])["g"] > 0 and h[2] > 0 and l[2] > 0), ("6 US pot at least 1.5 points more, at most 3 points deeper", a1["g"] - a0["g"] >= .015 and a1["dd"] - a0["dd"] <= .03)]
    print("\nPass lines"); [print(("PASS  " if ok else "FAIL  ") + nm) for nm, ok in z]; json.dump(dict(rule={n: [round(P[n]["g"], 4), round(P[n]["dd"], 4)] for n in P}, bills={n: round(BI[n]["g"], 4) for n in BI}, spy={n: [round(S[n]["g"], 4), round(S[n]["dd"], 4)] for n in S}, above=[round(float(ab[(d >= a) & (d <= b)].mean()), 5) for _, a, b in E], lines=lines, passed={nm: bool(ok) for nm, ok in z}, pot={str(s): [{n: [round(B.perf(x, a, b)[q_], 4) for q_ in ("g", "dd")] for n, a, b in E} for x in Q[s]] for s in Q}), open(os.path.join(L.HERE, "exam114.json"), "w"), indent=1); pickle.dump(dict(e=e, inv=inv, t=t, names=W.names, dates=W.dates, bill=rs, peer=bp), open(os.path.join(BASE, "rule_open.pkl"), "wb")); print(f"{time.time()-t0:.0f}s")
