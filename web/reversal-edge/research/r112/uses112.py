"""Round 112, section 7: the weight as an order or a gate inside the rules that exist. Each row is compared with today's rule in the same engine.
python3 uses112.py design saudi | us      2004-12 and 2013-19 only. (exam: R112_OPEN=1 python3 uses112.py exam saudi | us, once, after the freeze)"""
import os, sys, json, importlib, numpy as np, pandas as pd
os.environ.setdefault("R107_OPEN", "1"); os.environ.setdefault("R108_OPEN", "1"); os.environ.setdefault("R109_OPEN", "1")
import lib112 as L
MODE, WHO = (sys.argv + ["design", "saudi"])[1:3] if len(sys.argv) > 2 else ("design", "saudi"); assert MODE == "design" or L.OPEN, "the exam needs R112_OPEN=1"
H1, H2 = ("04-12", "2004-01-01", "2012-12-31"), ("13-19", "2013-01-01", "2019-12-31"); E1, E2 = ("20-26", "2020-01-01", "2026-12-31"), ("23-26", "2023-01-01", "2026-12-31")
J = json.load(open(os.path.join(L.HERE, "design112.json"))); OUT = os.path.join(L.HERE, f"uses112_{MODE}_{WHO}.json")


def weight_table(mk, dates, cols):
    """the stock's weight (0 to 1) on another table's days and columns; unknown stays unknown."""
    import design112 as D; B = L.load(mk); return pd.DataFrame(np.where(B["el"], D.height(B, J["build"], J["weights"], J["storm"]), np.nan), B["dates"], B["cols"]).reindex(index=dates, columns=cols).values


def perf(eq, a, b):
    import sim106 as S; p = S.perf(eq, a, b); return dict(g=100 * float(p["g"]), dd=100 * float(p["dd"]), ratio=float(p["ratio"]))


def line(nm, eq, tr, dates, per):
    o = {}; d = dates[tr.d1.values]; s = f"  {nm:46s}"
    for n, a, b in per:
        p = perf(eq, a, b); m = (d >= pd.Timestamp(a)) & (d <= pd.Timestamp(b)); y = (min(pd.Timestamp(b), dates[-1]) - pd.Timestamp(a)).days / 365.25; x = tr.net[m]; o[n] = dict(p, per_year=float(m.sum() / y), won=float((x > 0).mean()) if m.any() else np.nan, mean=100 * float(x.mean()) if m.any() else np.nan)
        s += f" | {n} {p['g']:+5.1f}% / {p['dd']:4.1f}% ({p['ratio']:4.2f}) {o[n]['per_year']:4.0f}/y {100*o[n]['won']:3.0f}% {o[n]['mean']:+5.2f}%"
    print(s, flush=True); return o


def better(new, old, per): return all(new[n]["g"] >= old[n]["g"] - .1 and new[n]["dd"] <= old[n]["dd"] + .1 and new[n]["ratio"] > old[n]["ratio"] for n, *_ in per)


def saudi_worlds():
    """2004-12 the library book, 2013 on the live book: (book, weight table, trend measures, start, end, loss table)."""
    sys.path.insert(0, os.path.join(L.HERE, "../r106")); R6 = importlib.import_module("r106"); D4 = R6 and importlib.import_module("r104data"); import pickle
    if MODE == "design":
        B = R6.library_book(end="2013-04-30"); PN = pickle.load(open(f"{L.WORK}/r106/panel.pkl", "rb")); al = lambda k: PN[k].reindex(index=B.dates, columns=B.cols); X = D4.trend_feats(al("C"), al("H"), al("L"), al("VAL")); X.update(D4.market(B, al("C"), al("VAL"), al("elig").fillna(False).astype(bool))); X.update(paid=None, loss=np.zeros((B.T, B.N), bool)); yield "04-12", B, weight_table("sa_old", B.dates, B.cols), X, "2004-01-01", "2012-12-31", None
    B, X = R6.live_book(end=L.END); yield "13-19", B, weight_table("sa", B.dates, B.cols), X, "2013-01-01", L.END, X["loss"]


def saudi(side=.002, late=0, only=None):
    import leaders as LD; TS = importlib.import_module("trendsim"); R = {}
    for tag, B, W, X, a, b, loss in saudi_worlds():
        gated = B.PCT is not None and tag == "13-19"; A = LD.strategy_a(B, gated=gated); w = np.nan_to_num(W, nan=-1.); go = lambda e: LD.run(B, [e], start=a, end=b, side=side, late=late)
        for nm, e in {"A today: most volatile first": A, "U1 A: heaviest first": dict(A, rank=w), "U2 A: nothing from the lightest third": dict(A, cand=A["cand"] & (w > 1 / 3)), "Leaders today: by the stock model": LD.engine(B), "U3 Leaders: by weight": LD.engine(B, score=W)}.items():
            q = go(e); R.setdefault(nm, []).append((tag, q[0], q[2], B.dates))
        C = X["C"]; el = B.EL & (X["nb"] >= 250) & np.isfinite(C); el = el & X["paid"] & ~X["loss"] if X["paid"] is not None else el; sig = (C >= X["hi120"]) & (C > X["sma200"]) & el; fx = X["wx"] >= 2
        for nm, rk in (("Trend today: calmest first", -np.nan_to_num(X["vol"], nan=9)), ("U4 Trend: heaviest first", w)):
            eq, inv, tr = TS.simulate(B, X, sig, rk, exit_kind="ma", ma_key="sma100", start=a, end=b, slots=20, w=.05, per_day=3, side=side, late=late, force_exit=fx, regime=~fx); R.setdefault(nm, []).append((tag, eq, tr, B.dates))
    return R


def us(side=.002, late=0):
    import world111 as W1, lab108 as L8, risk109; W, _ = W1.long("all"); n = [s[3:] for s in W.names]; w = np.nan_to_num(weight_table("us", W.dates, n), nan=-1.); R = {}
    for nm, r in (("Rebound 100 today", None), ("U5 Rebound 100: heaviest first", w)):
        e = L8.book(W, W1.pearl(len(W.dates)), slots=8)
        if r is not None: e = [dict(g, rank=r) for g in e]
        q = W.go(e, side=side, late=late, start="2004-01-01", end=L.END); R[nm] = [("all", q[0], q[2], W.dates)]
    return R


PAIRS = [("A today: most volatile first", "U1 A: heaviest first"), ("A today: most volatile first", "U2 A: nothing from the lightest third"), ("Leaders today: by the stock model", "U3 Leaders: by weight"), ("Trend today: calmest first", "U4 Trend: heaviest first"), ("Rebound 100 today", "U5 Rebound 100: heaviest first")]


def table(R, per, save=None):
    O = {}
    for nm, parts in R.items():
        O[nm] = {}
        for tag, eq, tr, d in parts:
            p = [q for q in per if tag == "all" or q[0] == tag or (tag == "13-19" and q[0] != "04-12")]; O[nm].update(line(nm, eq, tr, d, p))
    for o, n in PAIRS:
        if o in O: v = better(O[n], O[o], per); print(f"  -> {n}: {'better in every part' if v else 'NOT better in every part'}"); O[n]["passes"] = bool(v)
    if save: json.dump(O, open(save, "w"), indent=1)
    return O


if __name__ == "__main__":
    run = dict(saudi=saudi, us=us)[WHO]; print("growth a year / worst fall (ratio), buys a year, won, mean trade; after 0.4% costs, idle money earning nothing")
    if MODE == "design": table(run(), [H1, H2], OUT); sys.exit()
    PER = [("13-19", "2013-01-01", "2019-12-31"), E1, E2]; R = run(); O = dict(plain=table(R, PER))
    if WHO == "saudi":                                          # information: the same rules under stress, and a choice between old and new made anew every January
        for nm, kw in (("0.8% costs", dict(side=.004)), ("a day late", dict(late=1))): print(nm); O[nm] = table(run(**kw), PER)
        for o, n in PAIRS[:4]:
            a, b = (R[k][0][1].loc["2013":].dropna() for k in (o, n)); q = {k: x.pct_change().fillna(0) for k, x in ((o, a), (n, b))}; parts = []; picks = {}
            for y in range(2016, 2027):
                r = {k: perf((1 + v.loc[:f"{y-1}"]).cumprod(), "2013-01-01", f"{y-1}-12-31")["ratio"] for k, v in q.items()}; k = max((o, n), key=lambda z: r[z]); picks[y] = "new" if k == n else "old"; parts.append(q[k].loc[str(y)])
            e = (1 + pd.concat(parts)).cumprod(); print(f"  a new choice every January, {n[:2]}: " + "; ".join(f"{z} {perf(e, x, y)['g']:+.1f}% / {perf(e, x, y)['dd']:.1f}%" for z, x, y in (E1, E2)) + "  chosen: " + " ".join(f"{y}:{v}" for y, v in picks.items())); O["walk " + n[:2]] = dict(picks=picks, **{z: perf(e, x, y) for z, x, y in (E1, E2)})
    json.dump(O, open(OUT, "w"), indent=1, default=float)
