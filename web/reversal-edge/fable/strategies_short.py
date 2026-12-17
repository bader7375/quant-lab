"""The Saudi short book (rounds 100-101; the user, 2026-12-16: "Let make (Saudi/swing/short) beside saudi and Us
classifications"). The short reversal rules tested so far, each with its signals since 2013 (and 2004-12 from the Tadawul
library), bought or skipped, what each did under the rule's own sale, the account it makes and its book at the last close.
Research and paper only: no short rule has passed yet; the live list is the record of what is traded.

Usage: RE_WORK=<work folder> python3 strategies_short.py   (after strategies.py, which clears the strat_ files first)
  -> <work>/fable/strat_short_index.json, strat_short_<key>.json (2013 on) and strat_short_<key>_old.json (2004-12)
Rows: the strategy book's FIELDS. Per signal day the rule's first 6 candidates in its own order are listed (the ones it buys and
the next ones), so the book stays small; "z" is the rule's own measure (the day's change, or the stretch Z)."""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "research", "tadawul"))
import saudi, swingbook as SBk
from engine import Book
from bookparts import R, pack, stats, curve, years
T0 = time.time(); WORK = saudi.work_dir(); RES = os.path.join(HERE, "..", "research")
FIELDS = ["date", "sym", "z", "weather", "kind", "action", "bought", "entry", "sold", "exit", "result", "held", "why", "size", "vrank"]
ACTIONS = {1: "bought", 0: "no free slot", -1: "day limit: the rule's first picks were taken", -2: "already held", -4: "not enough room left", -9: "not bought"}
EXITS = {0: "back to normal", 1: "time limit", -1: "still open"}
WEATHER = ["calm", "clouds", "storm", "deep"]; SHOW = 6
PER = {"2004-12": ("2004-01-01", "2012-12-31"), "2013-19": ("2013-01-01", "2019-12-31"), "2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31"),
       "2013-26": ("2013-01-01", "2026-12-31")}
WATCH, WKEY = "2026-12-18", "watch, from 17 Dec 26"          # the watch period: buys from the session after the 2026-12-17 close


def watch_stats(B, rows, eq):
    """the watch period so far: counts and results, growth not turned into a yearly rate (too few days)."""
    d = B.dates; a = np.datetime64(WATCH)
    sig = [r for r in rows if r[3] < B.T and d[r[3]].to_datetime64() >= a] + [r for r in rows if r[3] >= B.T and d[r[0]].to_datetime64() >= np.datetime64("2026-12-17")]
    bt = [r for r in sig if r[2] == 1]; done = [r[7] for r in bt if r[5] is not None and r[7] is not None]
    o = dict(signals=len(sig), trades=len(bt), signals_py=None, py=None, win=R(np.mean([x > 0 for x in done]), 3) if done else None, avg=R(np.mean(done), 4) if done else None,
             worst=R(min(done), 4) if done else None, held=None, closed=len(done))
    x = eq.loc[WATCH:]
    if len(x) >= 2:
        base = eq.loc[:WATCH].iloc[-2] if len(eq.loc[:WATCH]) >= 2 else x.iloc[0]; y = pd.concat([pd.Series([base]), x.reset_index(drop=True)])
        o.update(g=R(float(y.iloc[-1] / y.iloc[0] - 1), 4), dd=R(float(-(y / y.cummax() - 1).min()), 4), ratio=None)
    return o
S_ = [dict(key="calm", name="Calm-day shock bounce", status="research: failed (round 100)", since="2026-12-16", kind="calm", m=.015, k=3, hold=1, slots=3, w=.075,
           zname="Day's change %", exit1="after 1 session",
           text="When the whole market falls 1.5% or more in a day while the weather is calm or clouds (market momentum above -1.18), buy at "
                "the next open the 3 liquid stocks that fell the most that day, 7.5% each. Sell them at the following open.",
           note="Round 100: strong from 2004 to 2017 and in 2020-22, then lost money in 2023-26 (-0.4% a year). Failed. Research only: watch it."),
      dict(key="relief", name="Relief day", status="research: failed (round 101)", since="2026-12-16", kind="relief", x=.015, look=5, depth=.30, k=3, hold=5, slots=9, w=.05,
           zname="Stretch Z", exit1="after 5 sessions",
           text="On the market's first strong up day after a storm (the market up 1.5% or more, a storm close within the last 5 sessions, "
                "the market less than 30% below its 1-year high), buy at the next open the 3 most stretched liquid stocks, 5% each, at "
                "most 9 positions. Sell 5 sessions later.",
           note="Round 101: worked every year from 2014 to 2022, then lost money in 2023-26 (-0.2% a year). Failed. Research only: watch it."),
      dict(key="relief10", name="Relief day, 10 sessions", status="watch only, from 17 Dec 2026", since="2026-12-17", kind="relief", x=.015, look=5, depth=.30, k=3, hold=10, slots=18, w=.05,
           zname="Stretch Z", exit1="after 10 sessions",
           text="The relief day (the market up 1.5% or more, a storm close within the last 5 sessions, the market less than 30% below its 1-year "
                "high): buy at the next open the 3 most stretched liquid stocks, 5% each, at most 18 positions (up to 90% of the account). Sell 10 "
                "sessions later.",
           note="Picked after seeing 2020-26 (a neighbour in round 101), so its record before 17 Dec 2026 is not evidence: only the watch period counts. "
                "Reviewed at 30 closed watch trades or on 2027-12-31 (round 102): it needs growth above 0 at 0.8% costs, to beat 80% of random picks, and a "
                "fall no bigger than Swing 3 a day's."),
      dict(key="relief10s", name="Relief day, 10 sessions, shallow market", status="watch only, from 17 Dec 2026", since="2026-12-17", kind="relief", x=.015, look=5, depth=.25, k=3, hold=10, slots=18, w=.025,
           zname="Stretch Z", exit1="after 10 sessions",
           text="The 10-session relief day taken only while the market is less than 25% below its 1-year high: the 3 most stretched liquid stocks "
                "at 2.5% each, at most 18 positions (up to 45% of the account). Sell 10 sessions later.",
           note="Round 103: chosen on 2004-19 only (growth per fall 1.76 and 1.19 times the 10-session rule's there). Watched from 17 Dec 2026, "
                "with the same review.")]


def turn_index(C, VAL, elig):
    """the equal-weight market of liquid stocks (the Market returned rule's index); thin holiday sessions left out."""
    C = C.where(C > 0); r = np.log(C).diff().clip(-.25, .25); el = elig & (VAL.rolling(60, min_periods=20).median() >= 3e6) & C.notna()
    rr = r.where(el); n = el.sum(1).replace(0, np.nan); thin = n < 0.6 * n.rolling(60, min_periods=10).median().shift(1)
    return np.exp(rr.mean(1).fillna(0).cumsum()).where(~thin)


def extras(B, C, VAL, elig):
    Cp = B.C.where(B.C > 0); idx = turn_index(C.reindex(index=B.dates, columns=B.cols), VAL.reindex(index=B.dates, columns=B.cols), elig.reindex(index=B.dates, columns=B.cols))
    return dict(r1=(Cp / Cp.shift(1) - 1).values, idx=idx.reindex(B.dates).values)


def kwargs(B, X, s):
    """rounds 100 and 101's rules as engine switches (research/r100/r100.py short_kwargs, research/r101/r101.py relief_kwargs)."""
    mr = np.nan_to_num(np.expm1(B.mret.values), nan=0.); MS = np.asarray(B.MS, float); wplan = {wx: (0.0, None, int(s["hold"]), 1.0) for wx in (0, 1, 2, 3)}
    if s["kind"] == "calm":
        day = (mr <= -s["m"]) & np.isfinite(MS) & (MS > -1.18); r1 = X["r1"]
        return dict(cross=day[:, None] & (np.nan_to_num(r1, nan=9.) < 0) & B.EL, wplan=wplan, slots=s["slots"], per_day=s["k"], base=s["w"], rank=-np.nan_to_num(r1, nan=9e9))
    storm = np.isfinite(MS) & (MS <= -1.18); rec = pd.Series(storm.astype(float)).rolling(s["look"], min_periods=1).max().values > 0; day = (mr >= s["x"]) & rec
    idx = pd.Series(X["idx"]).ffill(); fall = (idx / idx.rolling(250, min_periods=120).max() - 1).values; day &= np.nan_to_num(fall, nan=0.) > -s["depth"]
    return dict(cross=day[:, None] & B.EL, wplan=wplan, slots=s["slots"], per_day=s["k"], base=s["w"], rank=-np.nan_to_num(B.ZC.values, nan=9e9))


def run_rule(B, X, s, start):
    kw = kwargs(B, X, s); eq, TR, OR = SBk.simulate(B, start=start, cash=False, want_orders=True, **kw)
    eqi, _, _ = SBk.simulate(B, start=start, cash=True, want_orders=True, **kw)
    cand, rk = kw["cross"], kw["rank"]; Of, T = B.Of, B.T; i0 = max(1, int(np.searchsorted(B.dates.values, np.datetime64(start)))); hold = int(s["hold"])
    pos = [(int(r.i), int(r.j), int(r.d1), int(r.ex), float(r.w), float(r.ret), int(r.why)) for r in TR.itertuples()] + [(h["i"], h["j"], h["d1"], 10 ** 9, h["w"], np.nan, -1) for h in OR["held"]]
    bought = {(p[0], p[1]): p for p in pos}; order_buys = {int(b["j"]): float(b["w"]) for b in OR["buys"]}; held_by_j = {}; byday = {}
    for p in pos: held_by_j.setdefault(p[1], []).append((p[2], p[3])); byday[p[0]] = byday.get(p[0], 0) + 1
    starts = np.array(sorted(p[2] for p in pos)); ends = np.array(sorted(p[3] for p in pos)); rows = []
    for i in np.where(cand.any(1))[0]:
        if i < i0: continue
        c = np.where(cand[i])[0]; c = c[np.argsort(-rk[i, c], kind="stable")]; show = list(c[:SHOW]) + [j for j in c[SHOW:] if (int(i), int(j)) in bought or (i == T - 1 and int(j) in order_buys)]
        for j in show:
            i, j = int(i), int(j); d1 = i + 1; p = bought.get((i, j))
            if p is None and i == T - 1 and j in order_buys: rows.append((i, j, 1, d1, None, None, None, None, -1, order_buys[j])); continue
            if p is not None:
                e = Of[p[2], j]; xo = p[3] if p[3] < T else None; xp = Of[xo, j] if xo is not None else B.Cf[T - 1, j]
                rows.append((i, j, 1, p[2], e, xo, xp, (xp / e - 1 - .004) if e > 0 else None, p[6] if xo is not None else -1, p[4])); continue
            if any(a <= i < b for a, b in held_by_j.get(j, [])): act = -2
            elif byday.get(i, 0) + (len(order_buys) if i == T - 1 else 0) >= s["k"]: act = -1
            else: act = 0 if int((starts <= i).sum() - (ends <= i + 1).sum()) + byday.get(i, 0) >= s["slots"] else -4
            if d1 >= T: rows.append((i, j, act, d1, None, None, None, None, -1, 0.0)); continue
            e = Of[d1, j]; xo = d1 + hold; xo = xo if xo < T else None; xp = Of[xo, j] if xo is not None else B.Cf[T - 1, j]
            rows.append((i, j, act, d1, e, xo, xp, (xp / e - 1 - .004) if e > 0 else None, 1 if xo is not None else -1, 0.0))
    Z = 100 * X["r1"] if s["kind"] == "calm" else B.ZC.values               # the calm rule shows the day's change in percent
    return eq, eqi, rows, (lambda i, j: 0), Z, TR, OR


def now_of(B, rows, OR, nm):
    T = B.T; d = B.dates; sells = {int(j) for j, _ in OR["sells"]}; held, due, buys = [], [], []
    for i, j, act, d1, e, xo, xp, net, why, w in rows:
        if act != 1: continue
        sym = str(B.cols[j]); base = dict(sym=sym, name=nm(sym)[:30], w=R(w, 4), signal=str(d[i].date()))
        if d1 >= T: buys.append(dict(base, close=R(B.Cl[T - 1, j], 3))); continue
        if xo is None:
            p = dict(base, bought=str(d[d1].date()), entry=R(e, 3), last=R(B.Cf[T - 1, j], 3), ret=R(B.Cf[T - 1, j] / e - 1, 4) if e else None, held=int(T - d1)); (due if j in sells else held).append(p)
    return dict(held=held, due=due, buys=buys, invested=R(sum(p["w"] for p in held) + sum(b["w"] for b in buys), 4))


def main():
    BY, PB = saudi.load(); P = PB.P; XY = extras(BY, P["C"], P["VAL"], P["elig"]); last = BY.dates[-1]; od = os.path.join(WORK, "fable")
    import library as LB
    PL = LB.panel(start="2001-01-01", end="2012-12-31"); BL = Book(C=PL["C"], O=PL["O"], elig=PL["elig"], week="W-THU"); XL = extras(BL, PL["C"], PL["VAL"], PL["elig"])
    NM = {}
    try:
        for c, m in json.load(open(os.path.join(WORK, "tadawul/meta.json"))).items(): NM[c] = m.get("full") or m.get("name") or c
    except Exception: pass
    nmof = lambda s: NM.get(str(s).split("~")[0], str(s))
    chk = {"calm": json.load(open(os.path.join(RES, "r100", "r100_design.json")))["requirements"], "relief": json.load(open(os.path.join(RES, "r101", "r101_design.json")))["requirements"]}
    d102 = json.load(open(os.path.join(RES, "r102", "r102_design.json")))["W1"]; d103 = json.load(open(os.path.join(RES, "r103", "r103_design.json")))["W2"]
    chk["relief10"] = {e: dict(c4=d102[e]["perf"]) for e in ("2013-19", "2004-12")}
    s103 = json.load(open(os.path.join(RES, "r103", "r103_design.json")))["sizes"][str(d103["w"])]["R"]; chk["relief10s"] = {e: dict(c4=s103[e]["perf"]) for e in ("2013-19", "2004-12")}
    index, repro = [], []
    for s in S_:
        eq, eqi, rows, kind, Z, TR, OR = run_rule(BY, XY, s, "2013-01-01"); st = stats(BY, rows, eq, eqi, {k: v for k, v in PER.items() if k != "2004-12"})
        eL, _, rowsL, kindL, ZL, _, _ = run_rule(BL, XL, s, "2004-01-01"); st.update(stats(BL, rowsL, eL, None, {"2004-12": PER["2004-12"]}))
        for e, (era_e, era_rows) in (("2013-19", (eq, None)), ("2004-12", (eL, None))):         # the design years must match the round that tested it
            if s["key"] not in chk: continue
            ref = chk[s["key"]][e]["c4"]; x = era_e.loc[PER[e][0]:PER[e][1]]; yrs = (x.index[-1] - x.index[0]).days / 365.25; g = (x.iloc[-1] / x.iloc[0]) ** (1 / yrs) - 1; dd = float(-(x / x.cummax() - 1).min())
            if abs(g - ref["g"]) > 1e-4 or abs(dd - ref["dd"]) > 1e-4: repro.append(f"{s['name']} {e}: {100 * g:+.2f}% / {100 * dd:.2f}% now, {100 * ref['g']:+.2f}% / {100 * ref['dd']:.2f}% when tested")
        st[WKEY] = watch_stats(BY, rows, eq); nw = now_of(BY, rows, OR, nmof)
        doc = dict(key=s["key"], asof=str(last.date()), fields=FIELDS, sig=pack(BY, rows, kind, Z), now=nw)
        old = dict(key=s["key"], asof=str(last.date()), fields=FIELDS, sig=pack(BL, rowsL, kindL, ZL))
        ent = dict(key=s["key"], name=s["name"], status=s["status"], since=s["since"], text=s["text"], note=s["note"], fam="short", gated=False, zname=s["zname"], exit1=s["exit1"],
                   periods=st, pick={}, years=years(BY, rows, eq, "2013-01-01"), curve=curve(eq, "2013-01-01"), now=dict(held=len(nw["held"]), due=len(nw["due"]), buys=len(nw["buys"]), invested=nw["invested"]),
                   rfrom=2013, old=True, ofrom=2004)
        json.dump(doc, open(os.path.join(od, f"strat_short_{s['key']}.json"), "w"), separators=(",", ":"), allow_nan=False)
        json.dump(old, open(os.path.join(od, f"strat_short_{s['key']}_old.json"), "w"), separators=(",", ":"), allow_nan=False); index.append(ent)
        print(f"{s['name']:24s} signals shown since 2013 {len(rows):5d} | 2013-26 {100 * (st['2013-26'].get('g') or 0):+.1f}% / {100 * (st['2013-26'].get('dd') or 0):.1f}% | now {ent['now']}", flush=True)
    syms = set()
    for s in S_:
        for f in (f"strat_short_{s['key']}.json", f"strat_short_{s['key']}_old.json"): syms |= {str(v).split("~")[0] for v in json.load(open(os.path.join(od, f)))["sig"][1::len(FIELDS)]}
    IDX = dict(v=1, market="short", asof=str(last.date()), made=pd.Timestamp.now(tz="Asia/Riyadh").strftime("%Y-%m-%d %H:%M") + " Riyadh", fields=FIELDS,
               actions={str(k): v for k, v in ACTIONS.items()}, names={s_: nmof(s_)[:26] for s_ in sorted(syms)}, exits={str(k): v for k, v in EXITS.items()}, weather=WEATHER,
               periods=[WKEY, "2020-26", "2023-26", "2013-19", "2004-12", "2013-26"], plist=["2004-12", "2013-19", "2020-26", "2023-26", "2013-26", WKEY], pickp=[], start="2013", refkey="relief10", refalt="relief10s",
               repro=repro, strategies=index,
               note="Short reversal trades held days, not weeks, price only (no ML rank or market model), idle money earning nothing. The first two rules "
                    "failed their tests (they made money until 2022 and lost in 2023-26); the two relief-day rules held 10 sessions are watch-only, judged on the "
                    "watch period from 17 Dec 2026 (growth so far, not a yearly rate). Nothing is traded. 2004-12 is the Tadawul library.")
    json.dump(IDX, open(os.path.join(od, "strat_short_index.json"), "w"), separators=(",", ":"), allow_nan=False)
    sz = {f: os.path.getsize(os.path.join(od, f)) for f in os.listdir(od) if f.startswith("strat_short_")}
    print(f"Saudi short book: {len(index)} rules, close {last.date()} | reproduces rounds 100-103: {'yes' if not repro else 'NO: ' + '; '.join(repro)} | largest file {max(sz.values()) // 1000} KB | {time.time() - T0:.0f}s")


if __name__ == "__main__":
    main()
