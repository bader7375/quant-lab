"""Round 104 (PREREG.md): trend in profitable companies.
Usage: RE_WORK=<work folder> python3 r104.py design | confirm | trunc
design   the four candidates on 2013-19 (payers, handoff; the live panel cut at 2019-12-31) and their all-stocks versions on the
         2004-12 library; the pick by the plan's rule -> <work>/r104/r104_design.json
confirm  2020-26 opened once: T1-T5, every candidate, neighbour and pair by period -> <work>/r104/r104_confirm.json
trunc    T6, the truncation test -> <work>/r104/r104_trunc.json"""
import os, sys, json, pickle, time, numpy as np, pandas as pd
import r104data as D, trendsim as TS
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../r99"))
MODE = sys.argv[1] if len(sys.argv) > 1 else "none"; OUT = os.path.join(D.WORK, "r104"); os.makedirs(OUT, exist_ok=True)
T0 = time.time(); say = lambda *a: print(*a, flush=True)
DESIGN = [("2013-19", "2013-01-01", "2019-12-31"), ("2013-16", "2013-01-01", "2016-12-31"), ("2017-19", "2017-01-01", "2019-12-31")]
OLD = [("2004-12", "2004-01-01", "2012-12-31"), ("2004-08", "2004-01-01", "2008-12-31"), ("2009-12", "2009-01-01", "2012-12-31")]
CONF = [("2013-19", "2013-01-01", "2019-12-31"), ("2020-26", "2020-01-01", "2026-12-31"), ("2023-26", "2023-01-01", "2026-12-31"),
        ("2013-26", "2013-01-01", "2026-12-31"), ("2020-22", "2020-01-01", "2022-12-31")]
START = "2013-01-01"
EXITS = {"MA100": dict(exit_kind="ma", ma_key="sma100"), "MA50": dict(exit_kind="ma", ma_key="sma50"), "MA200": dict(exit_kind="ma", ma_key="sma200"),
         "ATR5": dict(exit_kind="atr", k_atr=5.0)}
CANDS = {"B120/MA100": ("B120", "MA100"), "B250/MA100": ("B250", "MA100"), "B55/ATR5": ("B55", "ATR5"), "B250/ATR5": ("B250", "ATR5")}


def entries(X):
    C = X["C"]; up = C > X["sma200"]
    return {"B55": (C >= X["hi55"]) & up, "B120": (C >= X["hi120"]) & up, "B250": (C >= X["hi250"]) & up}


def universe(B, X, kind):
    base = B.EL & (X["nb"] >= 250) & np.isfinite(X["C"])
    if kind == "all": return base
    prof = ~X["loss"]
    return base & X["paid"] & prof if kind == "paid" else base & X["steady"] & prof


def run(B, X, cand, ex, uni="paid", start=START, handoff="storm", slots=20, w=0.05, side=0.002, late=0, cash=False, pick=None):
    en, xk = CANDS[cand] if cand in CANDS else cand
    sig = entries(X)[en] & universe(B, X, uni); rk = -np.nan_to_num(X["vol"], nan=9)
    lvl = {"storm": 2, "deep": 3}.get(handoff); fx = None if lvl is None else X["wx"] >= lvl
    kw = dict(EXITS[ex if ex else xk])
    return TS.simulate(B, X, sig, rk, **kw, start=start, slots=slots, w=w, per_day=3, side=side, late=late, cash=cash,
                       force_exit=fx, regime=None if fx is None else ~fx, pick=pick)


def per(eq, inv, tr, B, P):
    cv = lambda k, v: int(v) if k == "n" else (None if v is None or not np.isfinite(v) else round(float(v), 4))
    return {p: {k: cv(k, v) for k, v in TS.row(eq, inv, tr, B, a, b).items()} for p, a, b in P}


def years(eq, a="2013", b="2026"):
    x = eq.loc[a:b].dropna(); y = x.groupby(x.index.year).last(); y0 = pd.concat([pd.Series([x.iloc[0]], index=[int(a) - 1]), y]); return (y0 / y0.shift() - 1).dropna().round(4).to_dict()


def show(nm, R, P):
    for p, _, _ in P:
        r = R[p]; f = lambda x, s: "  n/a" if x is None else s.format(x)
        say(f"  {nm:38s} {p} {f(r['g'], '{:+.1%}')} DD {f(r['dd'], '{:.1%}')} ratio {f(r['ratio'], '{:.2f}')} | {r['n']:4d} trades "
            f"win {f(r['win'], '{:.0%}')} avg {f(r['avg'], '{:+.1%}')} held {f(r['held'], '{:.0f}')} | invested {f(r['exp'], '{:.0%}')}")


def design():
    B, X = D.live(end="2019-12-31"); Bo, Xo = D.old(); res = {}
    for c in CANDS:
        eq, inv, tr = run(B, X, c, None, start=START); R = per(eq, inv, tr, B, DESIGN); show(c + " payers", R, DESIGN)
        eqo, invo, tro = run(Bo, Xo, c, None, uni="all", start="2004-01-01"); Ro = per(eqo, invo, tro, Bo, OLD); show(c + " all stocks, price only", Ro, OLD)
        ok = all(R[p]["g"] > 0 for p in ("2013-16", "2017-19")) and all(Ro[p]["g"] > 0 for p in ("2004-08", "2009-12"))
        res[c] = dict(design=R, old=Ro, persists=bool(ok)); say(f"  -> persists in every design sub-period: {ok}\n")
    ok = [c for c in CANDS if res[c]["persists"]]; pick = max(ok, key=lambda c: res[c]["design"]["2013-19"]["ratio"]) if ok else None
    say(f"PICK (highest 2013-19 ratio among those that persist): {pick}")
    json.dump(dict(pick=pick, cands=res, made=time.strftime("%Y-%m-%d %H:%M")), open(os.path.join(OUT, "r104_design.json"), "w"), indent=1)


def pair(eqS, eqT, k):
    r = eqS.pct_change().fillna(0) + k * eqT.pct_change().fillna(0); return (1 + r).cumprod()


def pf(eq, P):
    return {p: {k: round(float(v), 4) for k, v in TS.perf(eq, a, b).items()} for p, a, b in P}


def confirm():
    import r99
    pick = json.load(open(os.path.join(OUT, "r104_design.json")))["pick"]; assert pick == "B120/MA100", pick
    B, X = D.live(); S = pickle.load(open(D.SNAP, "rb")); BB = r99.saudi_book(S); assert (BB.dates == B.dates).all()
    out = dict(pick=pick, cands={}, neighbours={}, pairs={}, tests={})
    say("# every candidate (payers, handoff), idle money earning nothing")
    for c in CANDS:
        eq, inv, tr = run(B, X, c, None); R = per(eq, inv, tr, B, CONF); show(c, R, CONF); out["cands"][c] = R
        if c == pick: EQ, INV, TR = eq, inv, tr
    eqA, invA, trA = run(B, X, pick, None, uni="all"); RA = per(eqA, invA, trA, B, CONF); show(pick + " all stocks", RA, CONF); out["all_stocks"] = RA
    eqI, invI, trI = run(B, X, pick, None, cash=True); RI = per(eqI, invI, trI, B, CONF); show(pick + " with interest (information)", RI, CONF); out["with_interest"] = RI
    out["years"] = years(EQ); say("  pick, year by year:", {y: f"{v:+.1%}" for y, v in out["years"].items()})
    # swing strategies (round 99 engine = the strategy book) and the one-account pairs
    SW = {k: r99.run(BB, r99.rule_of(k), start=START)[0] for k in ("A", "bader", "swing3")}
    say("\n# one account: swing strategy + the pick")
    for k, sc in (("A", .75), ("bader", .75), ("swing3", .5)):
        a, b = pf(SW[k], CONF), pf(pair(SW[k], EQ, sc), CONF); out["pairs"][k] = dict(alone=a, pair=b, scale=sc)
        for p, _, _ in CONF[:4]:
            say(f"  {r99.BASES[k]['name']:14s} {p}: alone {a[p]['g']:+.1%} DD {a[p]['dd']:.1%} ratio {a[p]['ratio']:.2f} | + trend {sc:.0%}: {b[p]['g']:+.1%} DD {b[p]['dd']:.1%} ratio {b[p]['ratio']:.2f}")
    rT, rS = EQ.pct_change().loc["2020":], SW["A"].pct_change().loc["2020":]; out["corr_A_2020_26"] = round(float(rT.corr(rS)), 3)
    # T3 random entries
    nb = np.bincount(TR.i.values, minlength=B.T); C = X["C"]; pool = universe(B, X, "paid") & (C > X["sma100"]) & (C > X["sma200"])
    rng = np.random.default_rng(1040); g = []
    for s in range(100):
        def pk(t, c_, k, nb=nb):
            m = min(nb[t], k, len(c_)); return list(rng.choice(c_, size=m, replace=False)) if m > 0 else []
        sig = pool; rk = np.zeros(pool.shape)
        eqr, _, _ = TS.simulate(B, X, sig, rk, **EXITS["MA100"], start=START, slots=20, w=.05, per_day=3, force_exit=X["wx"] >= 2, regime=~(X["wx"] >= 2), pick=pk)
        g.append({p: TS.perf(eqr, a, b)["g"] for p, a, b in CONF[1:3]})
    beat = {p: float(np.mean([out["cands"][pick][p]["g"] > x[p] for x in g])) for p in ("2020-26", "2023-26")}
    med = {p: float(np.median([x[p] for x in g])) for p in ("2020-26", "2023-26")}
    say(f"\n# random entries (100 draws): pick beats {beat['2020-26']:.0%} on 2020-26 growth (median draw {med['2020-26']:+.1%}), {beat['2023-26']:.0%} on 2023-26 ({med['2023-26']:+.1%})")
    out["random"] = dict(beat=beat, median=med)
    # T5 stress and neighbours
    say("\n# stress and neighbours (pick alone)")
    ST = {"0.8% costs": dict(side=.004), "a day late": dict(late=1)}
    NB = {"55-session high": dict(cand=("B55", "MA100")), "250-session high": dict(cand=("B250", "MA100")), "sale below the 50-session average": dict(ex="MA50"),
          "sale below the 200-session average": dict(ex="MA200"), "15 x 6.67%": dict(slots=15, w=1 / 15), "30 x 3.33%": dict(slots=30, w=1 / 30),
          "payers two years running": dict(uni="steady"), "handoff only in deep weather": dict(handoff="deep"), "no handoff": dict(handoff=None)}
    for grp, dd_ in (("stress", ST), ("neighbours", NB)):
        for nm, kw in dd_.items():
            kw = dict(kw); c = kw.pop("cand", pick); ex = kw.pop("ex", None)
            eq, inv, tr = run(B, X, c, ex, **kw); R = per(eq, inv, tr, B, CONF); show(nm, R, CONF[1:3]); out["neighbours" if grp == "neighbours" else "cands"]["stress: " + nm if grp == "stress" else nm] = R
    P0 = out["cands"][pick]; A0 = out["pairs"]["A"]["alone"]; t = {}
    t["T1"] = bool(P0["2020-26"]["g"] > 0 and P0["2020-26"]["ratio"] >= A0["2020-26"]["ratio"] and P0["2023-26"]["g"] > 0)
    t["T2"] = bool(P0["2020-26"]["ratio"] > RA["2020-26"]["ratio"])
    t["T3"] = bool(beat["2020-26"] >= .70)
    t["T4"] = bool(all(out["pairs"][k]["pair"][p]["ratio"] > out["pairs"][k]["alone"][p]["ratio"] for k in ("A", "swing3") for p in ("2020-26", "2023-26")))
    nn = sum(out["neighbours"][n]["2020-26"]["g"] > 0 for n in NB)
    t["T5"] = bool(out["cands"]["stress: 0.8% costs"]["2020-26"]["g"] > 0 and out["cands"]["stress: a day late"]["2020-26"]["g"] > 0 and nn >= 6)
    t["T5_neighbours_positive"] = int(nn); out["tests"] = t
    say(f"\nT1 works on its own: {t['T1']} (2020-26 ratio {P0['2020-26']['ratio']:.2f} vs Strategy A {A0['2020-26']['ratio']:.2f}; 2023-26 growth {P0['2023-26']['g']:+.1%})")
    say(f"T2 profitable filter matters: {t['T2']} ({P0['2020-26']['ratio']:.2f} vs all stocks {RA['2020-26']['ratio']:.2f})")
    say(f"T3 entry matters: {t['T3']} (beats {beat['2020-26']:.0%} of random draws)")
    say(f"T4 one account better: {t['T4']}"); say(f"T5 stress: {t['T5']} ({nn} of 9 neighbours positive)")
    json.dump(out, open(os.path.join(OUT, "r104_confirm.json"), "w"), indent=1); say(f"(T6 is the truncation step) done in {time.time() - T0:.0f}s")


def trunc():
    pick = json.load(open(os.path.join(OUT, "r104_design.json")))["pick"]
    B, X = D.live(); _, _, TRf = run(B, X, pick, None); res = {}
    key = lambda r: (int(r.i), int(r.j), int(r.d1), round(float(r.entry), 6))
    for cut in ("2016-06-30", "2021-06-30", "2025-06-30"):
        Bc, Xc = D.live(end=cut); Tc = Bc.T; _, _, TRc = run(Bc, Xc, pick, None)
        done_f = {key(r) + (int(r.xo), round(float(r.exit), 6)) for r in TRf.itertuples() if r.xo is not None and np.isfinite(r.xo) and r.xo <= Tc - 1}
        done_c = {key(r) + (int(r.xo), round(float(r.exit), 6)) for r in TRc.itertuples() if r.xo is not None and np.isfinite(r.xo)}
        open_f = {key(r) for r in TRf.itertuples() if r.d1 <= Tc - 1 and (r.xo is None or not np.isfinite(r.xo) or r.xo >= Tc)}
        open_c = {key(r) for r in TRc.itertuples() if r.xo is None or not np.isfinite(r.xo)}
        ok = done_f == done_c and open_f == open_c
        res[cut] = dict(ok=bool(ok), sold=len(done_c), open=len(open_c), diff_sold=len(done_f ^ done_c), diff_open=len(open_f ^ open_c))
        say(f"  cut {cut}: {len(done_c)} sold trades, {len(open_c)} open; identical: {ok}")
    res["T6"] = all(v["ok"] for v in res.values()); say(f"T6 no look-ahead: {res['T6']}")
    json.dump(res, open(os.path.join(OUT, "r104_trunc.json"), "w"), indent=1)


if __name__ == "__main__":
    {"design": design, "confirm": confirm, "trunc": trunc}[MODE]()
