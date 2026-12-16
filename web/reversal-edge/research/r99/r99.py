"""Round 99 (PREREG.md): patient capital for the three Saudi strategies (Strategy A, the Bader strategy, Swing 3 a day).
Usage: RE_WORK=<work folder> python3 r99.py snap | repro | design | confirm | trunc
snap     freeze the Saudi panel and its gate readings (market model, ML rank, loss check) into r99_snapshot.pkl in the work folder:
         every later step reads that copy, so the live pipeline's daily refits cannot move the past under the test
repro    code check (nothing judged): the engine below reproduces the strategy book's three strategies exactly
design   step 1 single changes, step 2 combinations, step 3 size, on 2013-19 (live gates) and 2004-12 (price only) -> r99_design.json
confirm  the chosen variants once on 2020-26 and 2023-26; stress, neighbours, random picks -> r99_confirm.json
trunc    truncation test of the chosen variants -> r99_trunc.json"""
import os, sys, json, time, pickle, itertools, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("../../fable", "../tadawul"): sys.path.insert(0, os.path.join(HERE, _p))
import swingbook as SBk, swingrule as SR
from engine import Book, first_touch
MODE = sys.argv[1] if len(sys.argv) > 1 else "none"; T0 = time.time(); say = lambda *a: print(*a, flush=True)
WORK = os.environ.get("RE_WORK", ""); SNAP = os.path.join(WORK, "r99_snapshot.pkl")
D1, D2 = ("2004-01-01", "2012-12-31"), ("2013-01-01", "2019-12-31")
CONF = {"2013-19": ("2013-01-01", "2019-12-31"), "2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31"), "2013-26": ("2013-01-01", "2026-12-31")}
ALLW = (0, 1, 2, 3)

# ---------------------------------------------------------------- the three strategies as the strategy book runs them (fable/strategies.py)
BASES = {"A": dict(name="Strategy A", fam="plan", zl=-2.22, wl=-1.87, slots=10, per_day=2, size=.025),
         "bader": dict(name="Bader strategy", fam="plan", zl=-2.62, wl=-2.08, slots=5, per_day=None, size=.05),
         "swing3": dict(name="Swing 3 a day", fam="swing", zl=-2.5, wl=None, slots=36, per_day=3, size=1 / 72)}
# ---------------------------------------------------------------- the changes (PREREG.md); group: at most one change of a group in a combination
CHANGES = {"D15 wait until the market is 15% down": dict(group="patience", depth=.15),
           "D20 wait until the market is 20% down": dict(group="patience", depth=.20),
           "G budget grows with the market's fall": dict(group="patience", grow=True),
           "R second chance (a repeat signal can be bought)": dict(group="chance", chance=True, only="plan"),
           "X sell when the stretch is gone": dict(group="exit", exit_z=0.0, only="plan"),
           "M more, smaller positions (36 of 1%, 3 a day)": dict(group="spread", slots=36, per_day=3, size=.01, only="plan")}
GROW = ((-.25, 1.0), (-.20, .75), (-.15, .5))           # the share of the full budget allowed once the market's fall reaches each level; 0.25 before
KS = [.5, .75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0]


def rule_of(key, names=(), k=1.0, **over):
    r = dict(BASES[key], key=key, depth=None, grow=False, chance=False, exit_z=None, k=k, gated=True)
    for n in names:
        c = CHANGES[n]
        if c.get("only") and c["only"] != r["fam"]: raise ValueError(f"{n} does not apply to {r['name']}")
        r.update({a: b for a, b in c.items() if a not in ("group", "only")})
    r.update(over); return r


def applies(key, name):
    o = CHANGES[name].get("only"); return o is None or o == BASES[key]["fam"]


# ---------------------------------------------------------------- data
def snap():
    import saudi
    BY, PB = saudi.load(); P = PB.P
    keep = dict(C=PB.C, dates=PB.dates, cols=list(PB.cols), EL=np.asarray(PB.EL), O=P["O"], cash=P["cash"], elig=P["elig"], VAL=P["VAL"], PC=P["C"],
                pm=PB.pm, PCT=PB.PCT, LOSS=np.asarray(PB.LOSS, bool), GATE=np.asarray(PB.GATE, bool))
    pickle.dump(keep, open(SNAP, "wb"), protocol=4); return keep


def turn_index(C, VAL, elig):
    """the equal-weight market of liquid stocks (the index of the Market returned rule, research/daily/opt7) and its fall from the
    highest close of the past 250 sessions; thin holiday sessions are left out. Everything from data up to each close."""
    C = C.where(C > 0); r = np.log(C).diff().clip(-.25, .25); el = elig & (VAL.rolling(60, min_periods=20).median() >= 3e6) & C.notna()
    rr = r.where(el); n = el.sum(1).replace(0, np.nan); thin = n < 0.6 * n.rolling(60, min_periods=10).median().shift(1)
    idx = np.exp(rr.mean(1).fillna(0).cumsum()); fall = idx / idx.rolling(250, min_periods=120).max() - 1
    return idx.where(~thin), fall.where(~thin)


def saudi_book(S, n=None):
    """the live panel with its gates from the snapshot (n: keep only the first n sessions, for the truncation test)."""
    cut = (lambda x: x.iloc[:n]) if n else (lambda x: x)
    el = pd.DataFrame(S["EL"][:n] if n else S["EL"], index=S["dates"][:n] if n else S["dates"], columns=S["cols"])
    B = Book(C=cut(S["C"]), O=cut(S["O"]), elig=el, week="W-THU", pm=S["pm"], pct=S["PCT"], loss=S["LOSS"][:n] if n else S["LOSS"],
             cash=S["cash"], ms_elig=cut(S["elig"]))                            # pm, pct, cash are reindexed to the panel's dates by Book
    _, fall = turn_index(cut(S["PC"]).reindex(index=B.dates, columns=B.cols), cut(S["VAL"]).reindex(index=B.dates, columns=B.cols), cut(S["elig"]).reindex(index=B.dates, columns=B.cols))
    B._fall = fall.reindex(B.dates).values; return B


def library_book():
    import library as LB
    P = LB.panel(start="2001-01-01", end="2012-12-31"); B = Book(C=P["C"], O=P["O"], elig=P["elig"], week="W-THU")
    _, fall = turn_index(P["C"], P["VAL"], P["elig"]); B._fall = fall.reindex(B.dates).values; return B


# ---------------------------------------------------------------- one engine for both families (fable/swingbook.simulate)
def plan_signals(B, r, wk_ok=False):
    """strategies.plan_signals: a first close at the daily line or a first weekly close at the weekly line, in storm weather, liquid, gated."""
    ZF = first_touch(B.ZC, r["zl"]).values; wf = first_touch(B.ZW, r["wl"]); ix = np.searchsorted(B.dates.values, wf.index.values)
    W = np.zeros((B.T, B.N), bool); W[ix] = wf.reindex(columns=B.cols).fillna(False).values
    if not wk_ok: W[-1] = False
    S = (ZF | W) & (np.nan_to_num(B.MS, nan=9.) <= -1.18)[:, None] & B.EL
    if r["gated"]: S = S & (B.PM > 0)[:, None] & (np.nan_to_num(B.PCT, nan=-1) >= .5) & ~B.LOSS
    return S


def shadow_table(B, S):
    """the signals the live plan keeps: none while the stock's own 40-session paper trade from an earlier signal is open (engine.shadow)."""
    SH = B.shadow(S); X = np.zeros((B.T, B.N), bool)
    if len(SH): X[SH.i.values, SH.j.values] = True
    return X


def kwargs(B, r, start):
    k = r["k"]; size = r["size"] * k; fall = B._fall; T, N = B.T, B.N
    gate = np.ones((T, N), bool)
    if r["depth"] is not None: gate &= (np.nan_to_num(fall, nan=0.) <= -r["depth"])[:, None]
    maxexp = 1.0
    if r["grow"]:
        f = np.full(T, .25); fv = np.nan_to_num(fall, nan=0.)
        for lvl, share in GROW[::-1]: f[fv <= lvl] = share
        maxexp = np.minimum(1.0, f * r["slots"] * size)
    if r["fam"] == "plan":
        S = plan_signals(B, r); cross = S if r["chance"] else shadow_table(B, S)
        wplan = {w: (r["zl"], r["exit_z"], 40, 1.0) for w in ALLW}
        return dict(cross=cross, wplan=wplan, gate=gate, slots=int(r["slots"]), per_day=int(r["per_day"] or 99), base=size, maxexp=maxexp)
    if r["gated"]: gate &= SR.gate(B)
    wplan = {2: (r["zl"], 0.0, 40, 1.0), 3: (r["zl"], 0.0, 40, 1.0)}
    return dict(wplan=wplan, gate=gate, slots=int(r["slots"]), per_day=int(r["per_day"]), base=size, maxexp=maxexp)


def run(B, r, start, end=None, side=.002, late=0, cash=False):
    eq, TR, OR = SBk.simulate(B, start=start, end=end, side=side, cash=cash, late=late, want_orders=True, **kwargs(B, r, start))
    return eq, book_of(B, TR, OR), OR


def book_of(B, TR, OR):
    tk = TR.rename(columns={"ex": "xo"})[["i", "j", "d1", "xo", "w", "ret"]]
    op = pd.DataFrame([(h["i"], h["j"], h["d1"], B.T + 10 ** 6, h["w"], np.nan) for h in OR["held"]], columns=["i", "j", "d1", "xo", "w", "ret"])
    return pd.concat([tk, op], ignore_index=True).astype({"i": "int64", "j": "int64", "d1": "int64", "xo": "int64", "w": float, "ret": float}).sort_values(["d1", "i"]).reset_index(drop=True)


def perf(eq, a, b):
    x = eq.loc[a:b].dropna()
    if len(x) < 20: return dict(cagr=np.nan, dd=np.nan, ratio=np.nan)
    yrs = (x.index[-1] - x.index[0]).days / 365.25; cagr = (x.iloc[-1] / x.iloc[0]) ** (1 / yrs) - 1; dd = float(-(x / x.cummax() - 1).min())
    return dict(cagr=float(cagr), dd=dd, ratio=float(cagr / dd) if dd > 0 else np.nan)


def stats(B, tk, a, b):
    d = B.dates; y = d[np.minimum(tk.d1.values, B.T - 1)]; m = (y >= pd.Timestamp(a)) & (y <= pd.Timestamp(b)) & (tk.d1.values < B.T); x = tk[m]
    yrs = (min(pd.Timestamp(b), d[-1]) - pd.Timestamp(a)).days / 365.25; done = x[x.xo < B.T]; net = done.ret.values - .004
    ex = np.zeros(B.T)
    for d1, xo, w in zip(tk.d1.values, tk.xo.values, tk.w.values):
        if d1 < B.T: ex[d1:min(xo, B.T)] += w
    ia, ib = np.searchsorted(d.values, np.datetime64(a)), np.searchsorted(d.values, np.datetime64(b), side="right")
    return dict(n=int(len(x)), per_year=float(len(x) / yrs), win=float((net > 0).mean()) if len(done) else None, avg=float(net.mean()) if len(done) else None,
                worst=float(net.min()) if len(done) else None, held=float((done.xo - done.d1).mean()) if len(done) else None,
                most=float(ex[ia:ib].max()) if ib > ia else 0.0, avg_in=float(ex[ia:ib].mean()) if ib > ia else 0.0)


fmt = lambda o: f"{100 * o['cagr']:+5.1f}% / {100 * o['dd']:4.1f}% ({o['ratio']:5.2f})" if o and np.isfinite(o["cagr"]) else "n/a"
fs = lambda s: f"{s['per_year']:5.1f}/yr, {100 * (s['win'] or 0):3.0f}% won, {100 * (s['avg'] or 0):+5.1f}%, worst {100 * (s['worst'] or 0):+4.0f}%, most in {100 * s['most']:3.0f}%"


def load_snapshot():
    if not os.path.exists(SNAP): raise SystemExit(f"no snapshot at {SNAP}: run `r99.py snap` first")
    return pickle.load(open(SNAP, "rb"))


if MODE == "snap":
    S = snap(); say(f"snapshot: {len(S['dates'])} sessions x {len(S['cols'])} stocks, {S['dates'][0].date()} to {S['dates'][-1].date()} -> {SNAP} [{time.time() - T0:.0f}s]")

if MODE == "repro":
    # code check, nothing judged: the engine above against the strategy book's own runs (fable/strategies.py), on the snapshot
    S = load_snapshot(); BY = saudi_book(S); say(f"Saudi panel from the snapshot: {BY.N} stocks to {BY.dates[-1].date()}")
    sys.argv = ["strategies.py"]; import importlib.util
    spec = importlib.util.spec_from_file_location("strategies_mod", os.path.join(HERE, "../../fable/strategies.py")); STR = importlib.util.module_from_spec(spec)
    import saudi
    _orig = saudi.load; saudi.load = lambda work=None: (BY, None)                   # the book's functions, fed the snapshot panel
    try: spec.loader.exec_module(STR)
    finally: saudi.load = _orig
    allok = True
    for key in ("A", "bader", "swing3"):
        s = [x for x in STR.S_ if x["key"] == key][0]; r = rule_of(key)
        if s["fam"] == "plan":
            eq0, _, rows, _, PL = STR.run_plan(BY, s, "2013-01-01", wk_ok=False)
            ref = {(int(a), int(b), int(c)) for a, b, c in zip(PL.i[PL.taken], PL.j[PL.taken], PL.d1[PL.taken])}
        else:
            eq0, _, rows, _, (TR, OR) = STR.run_swing(BY, s, "2013-01-01")
            ref = {(int(a), int(b), int(c)) for a, b, c in zip(TR.i, TR.j, TR.d1)} | {(h["i"], h["j"], h["d1"]) for h in OR["held"]}
        eq, tk, _ = run(BY, r, "2013-01-01"); mine = {(int(a), int(b), int(c)) for a, b, c in zip(tk.i, tk.j, tk.d1)}
        gap = float((eq.loc["2013":] - eq0.loc["2013":]).abs().max()); ok = (mine == ref) and gap < 1e-9; allok &= ok
        say(f"{r['name']:16s} trades: book {len(ref)}, this engine {len(mine)}, same {mine == ref} | curve gap {gap:.1e} -> {'REPRODUCED' if ok else 'DIFFERENT'}")
        if mine != ref: say("   only in the book:", sorted(ref - mine)[:5], "| only here:", sorted(mine - ref)[:5])
    say("repro:", "PASS" if allok else "FAIL")
    BL = library_book(); say(f"library panel: {BL.N} stocks to {BL.dates[-1].date()}")
    for key, sk in (("A", "AP"), ("bader", "baderP")):
        s = [x for x in STR.S_ if x["key"] == sk][0]; r = rule_of(key, gated=False)
        e0, _, rows, _, PL = STR.run_plan(BL, s, "2004-01-01"); ref = {(int(a), int(b), int(c)) for a, b, c in zip(PL.i[PL.taken], PL.j[PL.taken], PL.d1[PL.taken])}
        eq, tk, _ = run(BL, r, "2004-01-01"); mine = {(int(a), int(b), int(c)) for a, b, c in zip(tk.i, tk.j, tk.d1)}
        gap = float((eq.loc["2004":] - e0.loc["2004":]).abs().max()); ok = (mine == ref) and gap < 1e-9; allok &= ok
        say(f"{s['name']:28s} 2004-12 trades: book {len(ref)}, this engine {len(mine)}, same {mine == ref} | curve gap {gap:.1e} -> {'REPRODUCED' if ok else 'DIFFERENT'}")
    say("repro with the old years:", "PASS" if allok else "FAIL")

if MODE == "design":
    S = load_snapshot(); BY = saudi_book(S); BL = library_book()
    say(f"Saudi panel (frozen {S['dates'][-1].date()}): {BY.N} stocks, read to 2019-12-31 here | library {BL.N} stocks, 2004-12 | [{time.time() - T0:.0f}s]")
    def both(r):
        e1, t1, _ = run(BL, dict(r, gated=False), D1[0]); e2, t2, _ = run(BY, r, D2[0], end=D2[1])
        return dict(D1=dict(perf=perf(e1, *D1), trades=stats(BL, t1, *D1)), D2=dict(perf=perf(e2, *D2), trades=stats(BY, t2, *D2)))
    OUT = {}
    for key in BASES:
        base = both(rule_of(key)); O = OUT[key] = dict(base=base, singles={}, combos={}, sizes={}, chosen=None, k=None)
        rel = lambda R, e: R[e]["perf"]["ratio"] / base[e]["perf"]["ratio"]; more = lambda R, e: R[e]["trades"]["per_year"] / base[e]["trades"]["per_year"]
        say(f"\n######## {BASES[key]['name']} | base: 2004-12 (price only) {fmt(base['D1']['perf'])} {base['D1']['trades']['per_year']:.1f}/yr | "
            f"2013-19 {fmt(base['D2']['perf'])} {fs(base['D2']['trades'])}")
        say("== step 1: single changes (rel = growth per fall against the base; trades against the base; 2004-12 | 2013-19)"); keep = []
        for nm in [n for n in CHANGES if applies(key, n)]:
            R = both(rule_of(key, [nm])); r1, r2, m1, m2 = rel(R, "D1"), rel(R, "D2"), more(R, "D1"), more(R, "D2")
            risk_k = bool(r1 >= 1 and r2 >= 1 and R["D1"]["perf"]["dd"] <= base["D1"]["perf"]["dd"] + 1e-12 and R["D2"]["perf"]["dd"] <= base["D2"]["perf"]["dd"] + 1e-12)
            sig_k = bool(m1 >= 1.2 and m2 >= 1.2 and r1 >= .9 and r2 >= .9); kept = risk_k or sig_k
            if kept: keep.append(nm)
            O["singles"][nm] = dict(R=R, rel=[r1, r2], more=[m1, m2], kept=kept, why=" + ".join(w for w, f in (("risk", risk_k), ("signals", sig_k)) if f))
            say(f"{nm:48s} 2004-12 {fmt(R['D1']['perf'])} {R['D1']['trades']['per_year']:5.1f}/yr | 2013-19 {fmt(R['D2']['perf'])} {R['D2']['trades']['per_year']:5.1f}/yr | "
                f"rel {r1:4.2f} {r2:4.2f} | trades x{m1:4.2f} x{m2:4.2f} | {'KEPT (' + O['singles'][nm]['why'] + ')' if kept else 'dropped'}")
        say(f"kept: {keep if keep else 'none'}")
        groups = lambda c: [CHANGES[x]["group"] for x in c]
        combos = [c for n in (1, 2, 3, 4) for c in itertools.combinations(keep, n) if len(set(groups(c))) == len(c)]
        say(f"== step 2: {len(combos)} combinations (eligible: trades x 1.2+ in 2013-19 and 1.0+ in 2004-12, rel 1+ in both)"); best = None
        for c in combos:
            R = O["singles"][c[0]]["R"] if len(c) == 1 else both(rule_of(key, c)); r1, r2, m1, m2 = rel(R, "D1"), rel(R, "D2"), more(R, "D1"), more(R, "D2")
            ok = bool(m2 >= 1.2 and m1 >= 1.0 and r1 >= 1 and r2 >= 1); score = min(r1, r2); nm = " + ".join(x.split(" ")[0] for x in c)
            O["combos"][nm] = dict(changes=list(c), R=R, rel=[r1, r2], more=[m1, m2], eligible=ok, score=score)
            if ok and (best is None or score > best[1] + 1e-12): best = (c, score)
            say(f"{nm:14s} 2004-12 {fmt(R['D1']['perf'])} {R['D1']['trades']['per_year']:5.1f}/yr | 2013-19 {fmt(R['D2']['perf'])} {R['D2']['trades']['per_year']:5.1f}/yr | "
                f"rel {r1:4.2f} {r2:4.2f} | trades x{m1:4.2f} x{m2:4.2f} | {'eligible' if ok else '-'}")
        if best is None: say(f"no eligible combination: no variant for {BASES[key]['name']}"); continue
        O["chosen"] = list(best[0]); say(f"chosen: {' + '.join(best[0])} (smaller rel {best[1]:.2f})")
        say("== step 3: size (largest k with the worst fall no bigger than the base's in both eras, at most 100% invested, positions of 1%+)"); kbest = None
        r0 = rule_of(key, best[0])
        for k in KS:
            if r0["size"] * k < .01 - 1e-12: say(f"k {k:4.2f}: positions under 1% of the account: not allowed"); continue
            R = both(rule_of(key, best[0], k))
            ok = bool(R["D1"]["perf"]["dd"] <= base["D1"]["perf"]["dd"] + 1e-12 and R["D2"]["perf"]["dd"] <= base["D2"]["perf"]["dd"] + 1e-12
                      and max(R["D1"]["trades"]["most"], R["D2"]["trades"]["most"]) <= 1.0 + 1e-9)
            O["sizes"][str(k)] = dict(R=R, ok=ok)
            if ok: kbest = k
            say(f"k {k:4.2f} (positions {100 * r0['size'] * k:.2f}%): 2004-12 {fmt(R['D1']['perf'])} most in {100 * R['D1']['trades']['most']:3.0f}% | "
                f"2013-19 {fmt(R['D2']['perf'])} {R['D2']['trades']['per_year']:5.1f}/yr, most in {100 * R['D2']['trades']['most']:3.0f}% | {'meets the risk bar' if ok else 'does not'}")
        O["k"] = kbest; say(f"size: k = {kbest}" if kbest else f"no size meets the risk bar: no variant for {BASES[key]['name']}")
        if not kbest: O["chosen"] = None
    json.dump(OUT, open(os.path.join(HERE, "r99_design.json"), "w"), indent=1, default=float); say(f"\nsaved r99_design.json [{time.time() - T0:.0f}s]")
