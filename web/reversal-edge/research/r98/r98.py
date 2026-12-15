"""Round 98 (PREREG.md): a strategy for the US market. Four price-only rules on the US 200, the account engine of the Fable swing
(fable/swingbook.py). Usage: RE_WORK=<work folder> python3 r98.py design | confirm
design   every rule on 2001-09, 2010-19 and 2001-19 only, and the choice -> r98_design.json (r98_design.out)
confirm  the chosen rule once on 2020-26 and 2023-26, against the swing, random picks and the US 100; stress; neighbours ->
         r98_confirm.json (r98_confirm.out)"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("../../fable", "../r72"): sys.path.insert(0, os.path.join(HERE, _p))
import wpanel, swingbook as SBk, swingrule as SR
from engine import Book
MODE = sys.argv[1] if len(sys.argv) > 1 else "design"; T0 = time.time(); say = lambda *a: print(*a, flush=True); WORK = os.environ["RE_WORK"]
DESIGN = {"2001-09": ("2001-01-01", "2009-12-31"), "2010-19": ("2010-01-01", "2019-12-31"), "2001-19": ("2001-01-01", "2019-12-31")}
CONFIRM = {"2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31")}
ALLW = (0, 1, 2, 3)


def book(folder):
    P = wpanel.panel(os.path.join(WORK, "edge26/data", folder), jump=np.inf); B = Book(C=P["C"], O=P["O"], elig=P["elig"], week="W-FRI"); return B, P


def tables(B):
    if getattr(B, "_r98", None) is not None: return B._r98
    C = B.C; ma20 = C.rolling(20, min_periods=20).mean(); sd20 = C.rolling(20, min_periods=20).std(ddof=0); ZB = ((C - ma20) / sd20.where(sd20 > 0)).values
    d = C.diff(); up = d.clip(lower=0); dn = -d.clip(upper=0); au = up.ewm(alpha=.5, adjust=False).mean(); ad = dn.ewm(alpha=.5, adjust=False).mean()
    RSI2 = (100 - 100 / (1 + au / ad.where(ad > 0))).where(ad > 0, 100.0).where(C.notna()).values
    up200 = (C > C.rolling(200, min_periods=150).mean()).values
    Cf = C.ffill(); up_s = (Cf.shift(20) / Cf.shift(270) - 1 > 0).values; idx = np.exp(B.mret.fillna(0).cumsum()); up_m = (idx > idx.rolling(200, min_periods=150).mean()).values
    B._r98 = dict(ZB=ZB, RSI2=RSI2, up200=up200, up_s=up_s, up_m=up_m); return B._r98


def rule(name, **ch):
    base = {"U1 the swing (as in the US view)": dict(kind="swing"),
            "U2 Bollinger reversion in an uptrend": dict(kind="bb", line=-2.0, target=0.0, cap=10, slots=10, per_day=2, size=.10),
            "U3 2-day RSI dip in an uptrend": dict(kind="rsi", line=5.0, target=70.0, cap=10, slots=10, per_day=2, size=.10),
            "U4 the swing plus calm dips in an uptrend": dict(kind="calm")}[name]
    return {**base, **ch}


def run(B, r, start="2001-01-01", side=.002, late=0, rank="vol", end=None):
    X = tables(B); kw = dict(start=start, end=end, side=side, late=late, cash=False, want_orders=True, rank=rank)
    if r["kind"] == "swing": return SBk.simulate(B, wplan=SR.WPLAN, slots=12, per_day=1, base=1 / 48, **kw)
    if r["kind"] == "calm":
        wx = SBk.prep(B)["wx"]; sto = np.isin(wx, (2, 3))[:, None]; gate = sto | (X["up_s"] & X["up_m"][:, None])
        wp = {0: (-2.5, -1.0, 20, .5), 1: (-2.5, -1.0, 20, .5), 2: (-2.5, 0.0, 40, 1.0), 3: (-2.5, 0.0, 40, 2.0)}; return SBk.simulate(B, wplan=wp, gate=gate, slots=12, per_day=1, base=1 / 48, **kw)
    Zx = X["ZB"] if r["kind"] == "bb" else X["RSI2"]; wp = {w: (r["line"], r["target"], r["cap"], 1.0) for w in ALLW}
    return SBk.simulate(B, wplan=wp, Zx=Zx, gate=X["up200"], slots=r["slots"], per_day=r["per_day"], base=r["size"], maxexp=1.0, **kw)


def perf(eq, a, b):
    x = eq.loc[a:b].dropna()
    if len(x) < 20: return None
    yrs = (x.index[-1] - x.index[0]).days / 365.25; g = (x.iloc[-1] / x.iloc[0]) ** (1 / yrs) - 1; dd = float(-(x / x.cummax() - 1).min())
    return dict(g=float(g), dd=dd, ratio=float(g / dd) if dd > 0 else None)


def tstats(B, TR, a, b):
    d = B.dates; y = d[TR.d1.values] if len(TR) else pd.DatetimeIndex([]); m = (y >= pd.Timestamp(a)) & (y <= pd.Timestamp(b)) if len(TR) else np.zeros(0, bool)
    x = TR[m] if len(TR) else TR; net = x.ret.values - .004 if len(x) else np.array([]); yrs = (min(pd.Timestamp(b), d[-1]) - pd.Timestamp(a)).days / 365.25
    return dict(n=int(len(x)), py=float(len(x) / yrs), win=float((net > 0).mean()) if len(x) else None, avg=float(net.mean()) if len(x) else None,
                worst=float(net.min()) if len(x) else None, held=float((x.ex - x.d1).mean()) if len(x) else None)


def basket(B):
    el = pd.DataFrame(B.EL, index=B.dates, columns=B.cols).shift(1, fill_value=False); return (1 + np.expm1(B.r).where(el).mean(1).fillna(0)).cumprod()


fmt = lambda o: f"{100 * o['g']:+5.1f}% / {100 * o['dd']:4.1f}% ({o['ratio']:5.2f})" if o and o.get("ratio") is not None else ("n/a" if not o else f"{100 * o['g']:+5.1f}% / {100 * o['dd']:4.1f}%")
NAMES = ["U1 the swing (as in the US view)", "U2 Bollinger reversion in an uptrend", "U3 2-day RSI dip in an uptrend", "U4 the swing plus calm dips in an uptrend"]

if MODE == "design":
    B, P = book("us200"); say(f"US 200: {P['n']} stocks, {B.dates[0].date()} to {B.dates[-1].date()} (design reads to 2019-12-31 only)"); R = dict(rules={})
    bk = basket(B); R["basket"] = {e: perf(bk, a, b) for e, (a, b) in DESIGN.items()}; say(f"{'equal-weight basket of the 200 (owning them)':46s} " + " | ".join(f"{e} {fmt(v)}" for e, v in R["basket"].items()))
    for nm in NAMES:
        eq, TR, _ = run(B, rule(nm), end="2019-12-31")
        o = {e: perf(eq, a, b) for e, (a, b) in DESIGN.items()}; st = {e: tstats(B, TR, a, b) for e, (a, b) in DESIGN.items()}
        ok = bool(o["2001-09"] and o["2010-19"] and o["2001-09"]["g"] > 0 and o["2010-19"]["g"] > 0 and st["2001-19"]["py"] >= 10)
        R["rules"][nm] = dict(perf=o, trades=st, eligible=ok)
        say(f"{nm:46s} " + " | ".join(f"{e} {fmt(v)}" for e, v in o.items()) + f" | {st['2001-19']['py']:.1f} trades a year, {100 * (st['2001-19']['win'] or 0):.0f}% won, "
            f"{100 * (st['2001-19']['avg'] or 0):+.1f}% a trade, worst {100 * (st['2001-19']['worst'] or 0):+.1f}%, held {st['2001-19']['held'] or 0:.0f} -> {'eligible' if ok else 'not eligible'}")
    el = [nm for nm in NAMES if R["rules"][nm]["eligible"]]; R["chosen"] = max(el, key=lambda nm: R["rules"][nm]["perf"]["2001-19"]["ratio"] or -9) if el else None
    say(f"\nchosen: {R['chosen']}" if R["chosen"] else "\nno rule eligible: no new US strategy; the swing stays")
    json.dump(R, open(os.path.join(HERE, "r98_design.json"), "w"), indent=1, default=float); say(f"saved r98_design.json [{time.time() - T0:.0f}s]")


def random_curves(B, TR, OR, n=200, seed=98, side=.002):
    tk = TR.rename(columns={"ex": "xo"})[["i", "j", "d1", "xo", "w"]]
    tk = pd.concat([tk, pd.DataFrame([(h["i"], h["j"], h["d1"], B.T + 10 ** 6, h["w"]) for h in OR["held"]], columns=["i", "j", "d1", "xo", "w"])], ignore_index=True)
    tk = tk.astype({"i": "int64", "j": "int64", "d1": "int64", "xo": "int64"}).sort_values(["d1", "i"]).reset_index(drop=True); rng = np.random.default_rng(seed); out = []
    for _ in range(n):
        held = []; rows = []
        for i, d1, xo, w in zip(tk.i.values, tk.d1.values, tk.xo.values, tk.w.values):
            held = [(j, x) for j, x in held if x > d1]; hj = {j for j, _ in held}; c = [j for j in np.where(B.EL[i])[0] if j not in hj]
            if not c: continue
            j = int(c[rng.integers(len(c))]); held.append((j, xo)); rows.append((i, j, d1, xo, w))
        PL = pd.DataFrame(rows, columns=["i", "j", "d1", "xo", "w"]); PL["taken"] = True; out.append(B.account(PL, side=side, cash=False))
    return out


if MODE == "confirm":
    D = json.load(open(os.path.join(HERE, "r98_design.json"))); assert D.get("chosen"), "the design step chose no rule"; nm = D["chosen"]; r = rule(nm); R = dict(chosen=nm)
    B, P = book("us200"); PER = {**DESIGN, **CONFIRM}; say(f"confirm years, once: {nm}")
    for nm2 in NAMES:
        eq, TR, OR = run(B, rule(nm2)); R.setdefault("rules", {})[nm2] = dict(perf={e: perf(eq, a, b) for e, (a, b) in PER.items()}, trades={e: tstats(B, TR, a, b) for e, (a, b) in CONFIRM.items()})
        say(f"{nm2:46s} " + " | ".join(f"{e} {fmt(v)}" for e, v in R["rules"][nm2]["perf"].items() if e in CONFIRM) + " | " + " | ".join(f"{e}: {v['py']:.1f}/yr, {100 * (v['win'] or 0):.0f}% won, {100 * (v['avg'] or 0):+.1f}%" for e, v in R["rules"][nm2]["trades"].items()))
        if nm2 == nm: eqC, TRC, ORC = eq, TR, OR
    bk = basket(B); R["basket"] = {e: perf(bk, a, b) for e, (a, b) in CONFIRM.items()}; say(f"{'equal-weight basket of the 200':46s} " + " | ".join(f"{e} {fmt(v)}" for e, v in R["basket"].items()))
    rc = random_curves(B, TRC, ORC); R["random"] = {}
    for e, (a, b) in CONFIRM.items():
        g = np.array([perf(x, a, b)["g"] for x in rc]); me = perf(eqC, a, b)["g"]; R["random"][e] = dict(median=float(np.median(g)), beaten=float(np.mean(g < me)))
        say(f"random picks {e}: rule {100 * me:+.1f}% | random median {100 * R['random'][e]['median']:+.1f}% | rule beats {100 * R['random'][e]['beaten']:.0f}% of 200 draws")
    B2, P2 = book("us100"); eq2, TR2, _ = run(B2, r); R["us100"] = {e: perf(eq2, a, b) for e, (a, b) in PER.items()}; say(f"US 100 check ({P2['n']} stocks): " + " | ".join(f"{e} {fmt(v)}" for e, v in R["us100"].items()))
    R["stress"] = {}
    for lab, kw in (("0.8% round trip", dict(side=.004)), ("one session late", dict(late=1))):
        eq, _, _ = run(B, r, **kw); R["stress"][lab] = {e: perf(eq, a, b) for e, (a, b) in PER.items()}; say(f"{lab:24s} " + " | ".join(f"{e} {fmt(v)}" for e, v in R["stress"][lab].items()))
    NB = {"bb": [("band at 1.5", dict(line=-1.5)), ("band at 2.5", dict(line=-2.5)), ("exit after 5", dict(cap=5)), ("exit after 15", dict(cap=15)), ("8 positions", dict(slots=8, size=.125)), ("12 positions", dict(slots=12, size=1 / 12))],
          "rsi": [("RSI line 3", dict(line=3.0)), ("RSI line 10", dict(line=10.0)), ("exit after 5", dict(cap=5)), ("exit after 15", dict(cap=15)), ("8 positions", dict(slots=8, size=.125)), ("12 positions", dict(slots=12, size=1 / 12))]}.get(r["kind"], [])
    R["neighbours"] = {}
    for lab, ch in NB:
        eq, _, _ = run(B, {**r, **ch}); R["neighbours"][lab] = {e: perf(eq, a, b) for e, (a, b) in PER.items()}; say(f"{lab:24s} " + " | ".join(f"{e} {fmt(v)}" for e, v in R["neighbours"][lab].items()))
    c = R["rules"][nm]["perf"]; u1 = R["rules"]["U1 the swing (as in the US view)"]["perf"]
    ok1 = bool(c["2020-26"]["g"] > 0 and c["2023-26"]["g"] > 0); ok2 = bool((c["2020-26"]["ratio"] or -9) >= (u1["2020-26"]["ratio"] or -9)); ok3 = bool(R["random"]["2020-26"]["beaten"] >= .8); ok4 = bool(R["us100"]["2020-26"]["g"] > 0)
    R["pass"] = dict(growth=ok1, vs_swing=ok2, beats_random=ok3, us100=ok4); R["verdict"] = "PASS" if all((ok1, ok2, ok3, ok4)) else "FAIL"
    say(f"\nPASS checks: growth {ok1} | return per drawdown vs the swing {ok2} | beats random picks {ok3} | US 100 {ok4} -> {R['verdict']}")
    json.dump(R, open(os.path.join(HERE, "r98_confirm.json"), "w"), indent=1, default=float); say(f"saved r98_confirm.json [{time.time() - T0:.0f}s]")


if MODE == "after":
    # After the verdict, for information only (it cannot change the verdict): growth by calendar year, the other rules under the same
    # stress and random-pick tests, and the truncation test (cut the prices at a date: every signal, trade and next-morning order before
    # the cut must be the same as with the full history).
    B, P = book("us200"); R = dict(years={}, others={}, trunc=[]); d = B.dates
    def yearly(eq, y0=2020):
        y = eq.groupby(eq.index.year).last(); return {int(k): float(y[k] / y[k - 1] - 1) for k in y.index if k >= y0 and k - 1 in y.index}
    runs = {nm: run(B, rule(nm)) for nm in NAMES}; bk = basket(B)
    for nm in NAMES: R["years"][nm] = yearly(runs[nm][0])
    R["years"]["basket"] = yearly(bk)
    say("growth by calendar year (2026 to the last close):"); say(f"{'':46s} " + " ".join(f"{y:>7d}" for y in range(2020, 2027)))
    for k, v in R["years"].items(): say(f"{k:46s} " + " ".join(f"{100 * v.get(y, np.nan):+6.1f}%" for y in range(2020, 2027)))
    for nm in NAMES[2:]:
        eq, TR, OR = runs[nm]; rc = random_curves(B, TR, OR); o = dict(random={}, stress={})
        for e, (a, b) in CONFIRM.items():
            g = np.array([perf(x, a, b)["g"] for x in rc]); me = perf(eq, a, b)["g"]; o["random"][e] = dict(median=float(np.median(g)), beaten=float(np.mean(g < me)))
        for lab, kw in (("0.8% round trip", dict(side=.004)), ("one session late", dict(late=1))):
            e2, _, _ = run(B, rule(nm), **kw); o["stress"][lab] = {e: perf(e2, a, b) for e, (a, b) in {**DESIGN, **CONFIRM}.items()}
        R["others"][nm] = o
        say(f"\n{nm} (not chosen; information only)")
        say("  random picks: " + " | ".join(f"{e}: rule beats {100 * v['beaten']:.0f}% of 200 draws (median draw {100 * v['median']:+.1f}%)" for e, v in o["random"].items()))
        for lab, v in o["stress"].items(): say(f"  {lab:20s} " + " | ".join(f"{e} {fmt(x)}" for e, x in v.items()))
    # truncation test
    C, O, E = P["C"], P["O"], P["elig"]; fri = pd.Series(d, index=d).groupby(d.to_period("W-FRI")).transform("max").values == d.values; allok = True
    full = {nm: (runs[nm], SBk.candidates(B, *(lambda r: ({w: (r["line"], r["target"], r["cap"], 1.0) for w in ALLW},) if r["kind"] in ("bb", "rsi") else (SR.WPLAN,))(rule(nm)),
                                           **({"gate": tables(B)["up200"], "Zx": tables(B)["ZB" if rule(nm)["kind"] == "bb" else "RSI2"]} if rule(nm)["kind"] in ("bb", "rsi") else {}))) for nm in NAMES}
    for c in ["2008-06-27", "2015-06-26", "2020-03-27", "2026-06-26"]:
        k = int(np.where(fri & (d <= pd.Timestamp(c)))[0][-1]); n = k + 1
        BT = Book(C=C.iloc[:n], O=O.iloc[:n], elig=E.iloc[:n], week="W-FRI"); assert (BT.dates == d[:n]).all()
        for nm in NAMES:
            (eqf, TRf, ORf), cf = full[nm]; eqt, TRt, ORt = run(BT, rule(nm))
            held_f = [(h["i"], h["j"], h["d1"]) for h in ORf["held"]]
            a_b = sorted({(int(r.i), int(r.j), int(r.d1)) for r in TRf.itertuples() if r.d1 <= k} | {x for x in held_f if x[2] <= k})
            b_b = sorted({(int(r.i), int(r.j), int(r.d1)) for r in TRt.itertuples()} | {(h["i"], h["j"], h["d1"]) for h in ORt["held"]})
            a_s = sorted((int(r.j), int(r.d1), int(r.ex)) for r in TRf.itertuples() if r.ex <= k); b_s = sorted((int(r.j), int(r.d1), int(r.ex)) for r in TRt.itertuples())
            a_nb = sorted(int(r.j) for r in TRf.itertuples() if r.d1 == k + 1) + sorted(x[1] for x in held_f if x[2] == k + 1); b_nb = sorted(int(b_["j"]) for b_ in ORt["buys"])
            a_ns = sorted(int(r.j) for r in TRf.itertuples() if r.ex == k + 1); b_ns = sorted(int(j) for j, _ in ORt["sells"])
            if ORt["i"] != k: b_nb, b_ns = [], []                                  # no order was decided at the cut's close
            gap = float(np.abs(eqt.values - eqf.values[:n]).max())
            ok = a_b == b_b and a_s == b_s and sorted(a_nb) == sorted(b_nb) and a_ns == b_ns and gap < 1e-9; allok &= ok
            R["trunc"].append(dict(cut=str(d[k].date()), rule=nm, buys=len(a_b), sales=len(a_s), next_buys=len(b_nb), next_sales=len(b_ns), gap=gap, ok=bool(ok)))
            say(f"cut {d[k].date()} {nm[:3]}: buys so far {len(a_b)} / {len(b_b)}, sales {len(a_s)} / {len(b_s)}, next-morning orders {len(b_nb)} buys {len(b_ns)} sales, curve gap {gap:.1e} -> {'PASS' if ok else 'FAIL'}")
    R["trunc_pass"] = bool(allok); say("truncation test:", "PASS at every cut, every rule" if allok else "FAIL (see above)")
    json.dump(R, open(os.path.join(HERE, "r98_after.json"), "w"), indent=1, default=float); say(f"saved r98_after.json [{time.time() - T0:.0f}s]")
