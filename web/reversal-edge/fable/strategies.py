"""The strategy book (the user, 2026-12-14: "put all signals buy in the book so I can study the strategy and every strategy put it in
the book and i choose which one"). For every strategy: every buy signal it gave, bought or skipped (and why), what that signal did
afterwards under the strategy's own sale rule, the account it makes, and its book at the last close. Paper and research only: the
live list is the record of what is traded, and nothing here changes a signal, a size or the live system.

Usage: RE_WORK=<work folder> python3 strategies.py   -> <work>/fable/strat_index.json, strat_<key>.json (and strat_<key>_old.json)

Each strategy is replayed from 2013 on the live Saudi panel (the same arrays as the live list) and, when it needs no gate that starts
in 2013, also on 2004-2012 from the Tadawul library. Growth per calendar year; "trades only" = idle money earning nothing.
Signal rows (14 values each, flat, because the database takes no list inside a list): see FIELDS."""
import os, sys, json, glob, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "research", "tadawul"))
import saudi, swingbook as SBk, swingrule as SR
from engine import Book, first_touch
T0 = time.time(); WORK = saudi.work_dir(); BY, PB = saudi.load()
R = lambda x, n=4: None if x is None or not np.isfinite(x) else round(float(x), n)
BD = pd.offsets.CustomBusinessDay(weekmask="Sun Mon Tue Wed Thu"); last = BY.dates[-1]
now = pd.Timestamp.now(tz="Asia/Riyadh").tz_localize(None); today = now.normalize(); day = BD.rollforward(today) if today > last else last + BD
WK_OK = bool(day.to_period("W-THU") != last.to_period("W-THU"))              # the last close ends its week (the same test as export.py)
FIELDS = ["date", "sym", "z", "weather", "kind", "action", "bought", "entry", "sold", "exit", "result", "held", "why", "size", "vrank"]   # vrank: place in the day's volatility order (1 = most volatile)
ACTIONS = {1: "bought", 0: "no free slot", -1: "day limit: more volatile signals were taken", -2: "already held", -3: "its 40-session paper trade was still open",
           -4: "not enough room left", -5: "waiting for the market to turn", -9: "not bought"}
EXITS = {0: "the stretch was gone", 1: "time limit", -1: "still open"}
WEATHER = ["calm", "clouds", "storm", "deep"]

S_ = [dict(key="A", name="Strategy A", status="live", since="2026-12-03", fam="plan", gated=True, zl=-2.22, wl=-1.87, slots=10, size=.025, per_day=2,
           text="First close with stretch Z at -2.22 or lower, or a first weekly close at -1.87 or lower, while market momentum is -1.18 or lower, "
                "with the live gates (ML rank 50%+, market model positive, profitable company). Up to 10 positions of 2.5%, at most 2 new buys a day, "
                "most volatile first. Sell at the open 40 sessions after the buy. No stop.", note="Your live plan since 3 Dec. The live list is the record of what you traded."),
      dict(key="bader", name="Bader strategy", status="was live", since="2026-11-10", fam="plan", gated=True, zl=-2.62, wl=-2.08, slots=5, size=.05, per_day=None,
           text="First close with stretch Z at -2.62 or lower, or a first weekly close at -2.08 or lower, while market momentum is -1.18 or lower, with the live "
                "gates. Up to 5 positions of 5%, most volatile first. Sell at the open 40 sessions after the buy. No stop.", note="Your live plan from 10 Nov to 2 Dec."),
      dict(key="MR", name="Market returned", status="live list section", since="2026-11-08", fam="plan", gated=True, zl=-2.62, wl=-2.08, slots=5, size=.10, per_day=None, turn=True,
           text="The Bader strategy's signals, bought only while the market-turn window is open (the equal-weight market closed 4% above its 20-session low "
                "after a 10% fall, within the last 20 sessions). A stock whose 40-session paper trade began before the turn stays blocked. Up to 5 positions of "
                "10%, most volatile first. Sell after 40 sessions.", note="Its own section in your live list (settings: market returned on, 10% each)."),
      dict(key="ladder", name="Fable ladder", status="paper", since="2026-11-11", fam="plan", gated=True, zl=-2.62, wl=-2.08, slots=12, size="ladder", per_day=None, pace=1,
           text="The Bader strategy's signals, at most one new buy a day (the most volatile), up to 12 positions of 2.1% (4.2% when market momentum is -2.53 "
                "or lower). Sell after 40 sessions.", note="Paper (round 73)."),
      dict(key="swing", name="Fable swing", status="paper", since="2026-11-12", fam="swing", gated=True, line=-2.5, target=0.0, cap=40, slots=12, per_day=1, base=1 / 48, deep=2.0,
           text="First close with stretch Z at -2.5 or lower in storm or deep weather (market momentum -1.18 or lower), with the live gates. One new buy a day, "
                "most volatile first, up to 12 positions of 2.1% (4.2% in deep weather). Sell at the open after the first close with stretch Z at 0 or higher "
                "(the stretch is gone), or after 40 sessions.", note="Paper (round 78). You chose to keep it on paper (2026-12-14)."),
      dict(key="swing3", name="Swing 3 a day", status="research", since="2026-12-14", fam="swing", gated=True, line=-2.5, target=0.0, cap=40, slots=36, per_day=3, base=1 / 72, deep=1.0,
           text="The Fable swing with up to 3 new buys a day and 36 positions of 1.4% in every weather (no double size in deep weather).",
           note="Round 94: twice the signals of the same quality and a smaller drawdown than the Fable swing, but 0.1-0.2 points a year less growth in "
                "2020-26 and 2023-26: it failed the strict test. Research only."),
      dict(key="swingP", name="Swing, price only", status="research", since="2026-12-13", fam="swing", gated=False, line=-2.5, target=0.0, cap=40, slots=12, per_day=1, base=1 / 48, deep=2.0,
           text="The Fable swing without the live gates (price data only), so it can be tested back to 2004.",
           note="Rounds 92-93: twice the signals of the Fable swing, weaker trades, deeper falls (21% in 2008). Research only."),
      dict(key="swingPh", name="Swing, price only, half size", status="research", since="2026-12-14", fam="swing", gated=False, line=-2.5, target=0.0, cap=40, slots=12, per_day=1, base=1 / 96, deep=2.0,
           text="The price-only swing at half the size (12 positions of 1.05%, 2.1% in deep weather).",
           note="Round 93's choice: more signals and a smaller drawdown than the Fable swing, about half its growth. Failed the strict test. Research only."),
      dict(key="swingPc", name="Swing, price only + calm dips", status="research", since="2026-12-14", fam="swing", gated=False, line=-2.5, target=0.0, cap=40, slots=12, per_day=1, base=1 / 48, deep=2.0, calm=True,
           text="The price-only swing plus a calm-weather layer: in calm or clouds weather, a first close at -2.5 or lower in a stock up over the past year "
                "while the market is above its 200-session average; half size, sold at stretch Z -1.0 or after 20 sessions.",
           note="Round 93: the one change that held in both 2004-12 and 2013-19 (a quarter more signals, about the same efficiency). Research only."),
      dict(key="baderP", name="Bader strategy, price only", status="research", since="2026-12-13", fam="plan", gated=False, zl=-2.62, wl=-2.08, slots=5, size=.05, per_day=None,
           text="The Bader strategy without its gates (price data only).", note="Round 92: made money in 2004-12 but its picks barely beat random picks. Research only."),
      dict(key="AP", name="Strategy A, price only", status="research", since="2026-12-13", fam="plan", gated=False, zl=-2.22, wl=-1.87, slots=10, size=.025, per_day=2,
           text="Strategy A without its gates (price data only).", note="Round 92: made money in 2004-12, but its picks did no better than random picks. Research only.")]
PER = {"2004-12": ("2004-01-01", "2012-12-31"), "2013-19": ("2013-01-01", "2019-12-31"), "2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31"), "2013-26": ("2013-01-01", "2026-12-31")}


def names():
    nm = {}
    try:
        meta = json.load(open(os.path.join(WORK, "tadawul/meta.json")))
        for s, m in meta.items(): nm[s] = m.get("full") or m.get("name") or s
    except Exception: pass
    try:
        for s, n in json.load(open(os.path.join(WORK, "edge26/extra_names.json"))).items(): nm.setdefault(s, n.title())
    except Exception: pass
    for f in sorted(glob.glob(os.path.join(WORK, "edge26/data/fetch_*.json")))[-1:]:
        for s, v in json.load(open(f)).items():
            if isinstance(v, dict) and v.get("name"): nm[s] = v["name"]
    try:
        import library as LB
        for s, n in zip(LB.stocks().symbol, LB.stocks().name): nm.setdefault(s, n)
    except Exception: pass
    return nm


NM = names()
nmof = lambda s: NM.get(s.split("~")[0], s)


def perf(eq, a, b):
    x = eq.loc[a:b].dropna()
    if len(x) < 20: return None
    yrs = (x.index[-1] - x.index[0]).days / 365.25; g = (x.iloc[-1] / x.iloc[0]) ** (1 / yrs) - 1; dd = float(-(x / x.cummax() - 1).min())
    return dict(g=R(g, 4), dd=R(dd, 4), ratio=R(g / dd, 2) if dd > 0 else None)


def plan_signals(B, s, wk_ok=True):
    ZF = first_touch(B.ZC, s["zl"]).values; wf = first_touch(B.ZW, s["wl"]); ix = np.searchsorted(B.dates.values, wf.index.values)
    W = np.zeros((B.T, B.N), bool); W[ix] = wf.reindex(columns=B.cols).fillna(False).values
    if not wk_ok: W[-1] = False
    S = (ZF | W) & (np.nan_to_num(B.MS, nan=9.) <= -1.18)[:, None] & B.EL
    if s["gated"]: S = S & (B.PM > 0)[:, None] & (np.nan_to_num(B.PCT, nan=-1) >= .5) & ~B.LOSS
    return S, W & ~ZF


def plan_reasons(B, SH, s, gate=None):
    """engine.Book.plan with the reason each paper trade was not bought (checked against it below)."""
    rk = np.nan_to_num(B.VOL, nan=-9e9); T = SH.copy(); T["rk"] = rk[T.i.values, T.j.values]; T["out"] = False
    if gate is not None: T["out"] = ~gate[T.i.values]
    T = T.sort_values(["d1", "rk"], ascending=[True, False]); held = []; take = set(); why = {}; last_ = None; nday = {}; pace = s.get("pace"); pdy = s.get("per_day")
    for idx, d1, ex, out in zip(T.index, T.d1.values, T.ex.values, T.out.values):
        if out: why[idx] = -5; continue
        held = [f for f in held if f > d1]
        if len(held) >= s["slots"]: why[idx] = 0; continue
        if pace is not None and last_ is not None and d1 - last_ < pace: why[idx] = -1; continue
        if pdy is not None and nday.get(d1, 0) >= pdy: why[idx] = -1; continue
        held.append(ex); take.add(idx); last_ = d1; nday[d1] = nday.get(d1, 0) + 1
    T["act"] = [1 if k in take else why.get(k, -9) for k in T.index]; T["xo"] = T.ex; return T


def size_of(B, s, i):
    if s["size"] == "ladder": return 1 / 24 if np.isfinite(B.MS[i]) and B.MS[i] <= -2.53 else 1 / 48
    return float(s["size"])


def run_plan(B, s, start, wk_ok=True, gate=None):
    i0 = int(np.searchsorted(B.dates.values, np.datetime64(start))); S, Wonly = plan_signals(B, s, wk_ok); SH = B.shadow(S); SH = SH[SH.i >= i0].reset_index(drop=True)
    PL = plan_reasons(B, SH, s, gate=gate); PL["taken"] = PL.act == 1; PL["w"] = [size_of(B, s, i) for i in PL.i]
    if gate is None:                                                           # check: the reasons replay picks exactly the engine's trades
        ref = B.plan(SH, slots=s["slots"], per_day=s.get("per_day"), pace=s.get("pace")); assert set(ref.index[ref.taken]) == set(PL.index[PL.taken]), s["key"]
    tk = PL[PL.taken]; eq0 = B.account(tk, cash=False); eqi = B.account(tk, cash=True)
    Of, T = B.Of, B.T; rows = []; inSH = {(int(a), int(b)): k for k, (a, b) in enumerate(zip(PL.i, PL.j))}
    for i, j in zip(*np.where(S)):
        if i < i0: continue
        k = inSH.get((int(i), int(j))); d1 = i + 1; act = int(PL.act.iloc[k]) if k is not None else -3; w = float(PL.w.iloc[k]) if (k is not None and act == 1) else 0.0
        ex = d1 + 40
        if d1 >= T: rows.append((i, j, act, d1, None, None, None, None, -1, w)); continue
        e = Of[d1, j]; xo = ex if ex < T else None; xp = Of[ex, j] if xo is not None else B.Cf[T - 1, j]
        rows.append((i, j, act, d1, e, xo, xp, (xp / e - 1 - .004) if e > 0 else None, 1 if xo is not None else -1, w))
    kind = lambda i, j: 1 if Wonly[i, j] else 0
    return eq0, eqi, rows, kind, PL


def swing_parts(B, s):
    S = SBk.prep(B); wx = S["wx"]; sto = np.isin(wx, (2, 3))[:, None]
    wplan = {2: (s["line"], s["target"], s["cap"], 1.0), 3: (s["line"], s["target"], s["cap"], s["deep"])}; gate = np.ones((B.T, B.N), bool)
    if s.get("calm"):
        wplan.update({0: (s["line"], -1.0, 20, .5), 1: (s["line"], -1.0, 20, .5)}); Cf = B.C.ffill(); up_s = (Cf.shift(20) / Cf.shift(270) - 1 > 0).values
        idx = np.exp(B.mret.fillna(0).cumsum()); up_m = (idx > idx.rolling(200, min_periods=150).mean()).values; gate &= sto | (up_s & up_m[:, None])
    if s["gated"]:
        G = SR.gate(B); gate = gate & ((G | ~sto) if s.get("calm") else G)
    return wplan, gate


def run_swing(B, s, start):
    wplan, gate = swing_parts(B, s); kw = dict(wplan=wplan, slots=s["slots"], per_day=s["per_day"], base=s["base"], gate=gate)
    eq0, TR, OR = SBk.simulate(B, start=start, cash=False, want_orders=True, **kw); eqi, _, _ = SBk.simulate(B, start=start, cash=True, want_orders=True, **kw)
    cand = SBk.candidates(B, wplan, gate=gate); Z = SBk.prep(B)["Z"]; wx = SBk.prep(B)["wx"]; Of, T = B.Of, B.T
    i0 = max(1, int(np.searchsorted(B.dates.values, np.datetime64(start))))
    pos = [(int(r.i), int(r.j), int(r.d1), int(r.ex), float(r.w), float(r.ret), int(r.why)) for r in TR.itertuples()] + [(h["i"], h["j"], h["d1"], 10 ** 9, h["w"], np.nan, -1) for h in OR["held"]]
    bought = {(p[0], p[1]): p for p in pos}; byday = {}
    for p in pos: byday[p[0]] = byday.get(p[0], 0) + 1
    order_buys = {int(b["j"]) for b in OR["buys"]}; last_i = T - 1
    held_by_j = {}
    for p in pos: held_by_j.setdefault(p[1], []).append((p[2], p[3]))
    starts = np.array(sorted(p[2] for p in pos)); ends = np.array(sorted(p[3] for p in pos))
    wp = lambda t: wplan.get(int(wx[t]), wplan[max(wplan)])
    rows = []
    for i, j in zip(*np.where(cand)):
        if i < i0: continue
        i, j = int(i), int(j); d1 = i + 1
        p = bought.get((i, j))
        if p is None and i == last_i and j in order_buys:                      # an order for the next open
            rows.append((i, j, 1, d1, None, None, None, None, -1, float(next(b["w"] for b in OR["buys"] if int(b["j"]) == j)))); continue
        if p is not None:
            e = Of[p[2], j]; xo = p[3] if p[3] < T else None; xp = Of[xo, j] if xo is not None else B.Cf[T - 1, j]
            rows.append((i, j, 1, p[2], e, xo, xp, (xp / e - 1 - .004) if e > 0 else None, p[6] if xo is not None else -1, p[4])); continue
        if any(a <= i < b for a, b in held_by_j.get(j, [])): act = -2
        elif byday.get(i, 0) + (len(order_buys) if i == last_i else 0) >= s["per_day"]: act = -1
        else:
            used = int((starts <= i).sum() - (ends <= i + 1).sum()) + byday.get(i, 0); act = 0 if used >= s["slots"] else -4
        if d1 >= T: rows.append((i, j, act, d1, None, None, None, None, -1, 0.0)); continue
        _, tg, cp, _ = wp(i); e = Of[d1, j]; xo = None; why = -1
        for t in range(d1, T):
            if np.isfinite(Z[t, j]) and Z[t, j] >= tg: xo, why = t + 1, 0; break
            if t - d1 + 1 >= cp: xo, why = t + 1, 1; break
        if xo is not None and xo >= T: xo, why = None, -1
        xp = Of[xo, j] if xo is not None else B.Cf[T - 1, j]; rows.append((i, j, act, d1, e, xo, xp, (xp / e - 1 - .004) if e > 0 else None, why, 0.0))
    kind = lambda i, j: 2 if wx[i] in (0, 1) else 0
    return eq0, eqi, rows, kind, (TR, OR)


def pack(B, rows, kind):
    """rows -> the flat signal list (FIELDS), oldest first."""
    d = B.dates; wx = SBk.prep(B)["wx"]; Z = SBk.prep(B)["Z"]; T = B.T; out = []; ymd = lambda k: int(d[k].strftime("%Y%m%d")) if k is not None and k < T else 0
    prev_i, k = None, 0
    for i, j, act, d1, e, xo, xp, net, why, w in sorted(rows, key=lambda r: (r[0], -np.nan_to_num(B.VOL[r[0], r[1]], nan=-9))):
        k = k + 1 if i == prev_i else 1; prev_i = i
        out += [ymd(i), str(B.cols[j]), R(Z[i, j], 2), int(wx[i]), int(kind(i, j)), int(act), ymd(d1), R(e, 3), ymd(xo), R(xp, 3), R(net, 4),
                int(min(xo if xo is not None else T, T) - d1) if d1 < T else 0, int(why), R(w, 4), int(k)]
    return out


def pick_evidence(B, rows, pers):
    """on days with two or more signals: what the most volatile signal and the second did under the strategy's own sale (bought or
    not), against a random signal of the same day (the day's average) - the evidence behind "most volatile first"."""
    d = B.dates; by = {}
    for r in rows: by.setdefault(r[0], []).append(r)
    out = {}
    for p, (a, b) in pers.items():
        ia, ib = np.datetime64(a), np.datetime64(b); g1, g2, av, aw = [], [], [], []
        for i, rs in by.items():
            if len(rs) < 2 or not (ia <= d[i].to_datetime64() <= ib) or any(r[5] is None or r[7] is None for r in rs): continue
            rs = sorted(rs, key=lambda r: -np.nan_to_num(B.VOL[r[0], r[1]], nan=-9)); g1.append(rs[0][7]); g2.append(rs[1][7])
            av.append(float(np.mean([r[7] for r in rs]))); aw.append(float(np.mean([r[7] > 0 for r in rs])))
        f = lambda v: dict(avg=R(np.mean(v), 4), win=R(np.mean([x > 0 for x in v]), 3)) if v else None
        out[p] = dict(days=len(g1), first=f(g1), second=f(g2), random=dict(avg=R(np.mean(av), 4), win=R(np.mean(aw), 3)) if av else None,
                      gain=R(np.mean(g1) - np.mean(av), 4) if av else None, better=R(np.mean([x > y for x, y in zip(g1, av)]), 3) if av else None)
    return out


def stats(B, rows, eq0, eqi, pers):
    d = B.dates; out = {}
    for p, (a, b) in pers.items():
        ia, ib = np.datetime64(a), np.datetime64(b); bt = [r for r in rows if r[2] == 1 and r[3] < B.T and ia <= d[r[3]].to_datetime64() <= ib]
        done = [r[7] for r in bt if r[5] is not None and r[7] is not None]; yrs = (min(pd.Timestamp(b), d[-1]) - pd.Timestamp(a)).days / 365.25
        sig = [r for r in rows if ia <= d[r[0]].to_datetime64() <= ib]
        o = dict(signals=len(sig), signals_py=R(len(sig) / yrs, 1), trades=len(bt), py=R(len(bt) / yrs, 1), win=R(np.mean([x > 0 for x in done]), 3) if done else None,
                 avg=R(np.mean(done), 4) if done else None, worst=R(min(done), 4) if done else None, held=R(np.mean([r[5] - r[3] for r in bt if r[5] is not None]), 0) if done else None)
        skipped = [r[7] for r in sig if r[2] != 1 and r[7] is not None and r[5] is not None]
        o.update(skip_avg=R(np.mean(skipped), 4) if skipped else None, skip_win=R(np.mean([x > 0 for x in skipped]), 3) if skipped else None)
        pf = perf(eq0, a, b); pi = perf(eqi, a, b) if eqi is not None else None
        if pf: o.update(g=pf["g"], dd=pf["dd"], ratio=pf["ratio"])
        if pi: o.update(gi=pi["g"], ddi=pi["dd"])
        out[p] = o
    return out


def curve(eq, start):
    x = eq.loc[start:]; w = x.groupby(x.index.to_period("W-THU")).last(); w = w / x.iloc[0]
    return dict(d=[int(p.end_time.strftime("%Y%m%d")) for p in w.index], v=[R(v, 4) for v in w.values])


def years(B, rows, eq0, start):
    x = eq0.loc[start:]; y = x.groupby(x.index.year).last(); prev = pd.concat([pd.Series([x.iloc[0]], index=[y.index[0] - 1]), y]).shift(1).dropna()
    ch = (y / prev.reindex(y.index) - 1); d = B.dates
    n = pd.Series([d[r[3]].year for r in rows if r[2] == 1 and r[3] < B.T]).value_counts() if any(r[2] == 1 and r[3] < B.T for r in rows) else pd.Series(dtype=int)
    return {int(k): [int(n.get(k, 0)), R(v, 4)] for k, v in ch.items()}


def now_of(B, s, rows, extra):
    """the book at the last close: positions held, sales due at the next open, buys for the next open."""
    T = B.T; d = B.dates; Cl = B.Cl; held, due, buys = [], [], []
    for i, j, act, d1, e, xo, xp, net, why, w in rows:
        if act != 1: continue
        sym = str(B.cols[j]); base = dict(sym=sym, name=nmof(sym)[:30], w=R(w, 4), signal=str(d[i].date()))
        if d1 >= T: buys.append(dict(base, close=R(Cl[T - 1, j], 3))); continue
        if xo is None:
            p = dict(base, bought=str(d[d1].date()), entry=R(e, 3), last=R(B.Cf[T - 1, j], 3), ret=R(B.Cf[T - 1, j] / e - 1, 4) if e else None, held=int(T - d1))
            if s["fam"] == "plan":
                p["sell"] = str((d[d1 + 40] if d1 + 40 < T else (day + (d1 + 40 - T) * BD)).date()); (due if d1 + 40 == T else held).append(p)
            else: held.append(p)
    if s["fam"] == "swing":
        TR, OR = extra; sells = {int(j) for j, _ in OR["sells"]}; keep = []
        for p in held:
            j = list(B.cols).index(p["sym"]); (due if j in sells else keep).append(p)
        held = keep
    return dict(held=held, due=due, buys=buys, invested=R(sum(p["w"] for p in held) + sum(b["w"] for b in buys), 4))


def main():
    out_dir = os.path.join(WORK, "fable"); os.makedirs(out_dir, exist_ok=True)
    for f in glob.glob(os.path.join(out_dir, "strat_*.json")): os.remove(f)
    BL = None
    if any(not s["gated"] for s in S_):
        import library as LB
        P = LB.panel(start="2001-01-01", end="2012-12-31"); BL = Book(C=P["C"], O=P["O"], elig=P["elig"], week="W-THU")
    gate_mr = np.asarray(PB.GATE, bool)
    index = []
    for s in S_:
        t1 = time.time()
        if s["fam"] == "plan": eq0, eqi, rows, kind, extra = run_plan(BY, s, "2013-01-01", wk_ok=WK_OK, gate=gate_mr if s.get("turn") else None)
        else: eq0, eqi, rows, kind, extra = run_swing(BY, s, "2013-01-01")
        if s["key"] == "swing": assert float((SBk.simulate(BY, gate=SR.gate(BY), wplan=SR.WPLAN, slots=SR.SLOTS, per_day=SR.PER_DAY, base=SR.BASE, start="2013-01-01")[0] - eqi).abs().max()) < 1e-12
        pers = {k: v for k, v in PER.items() if k != "2004-12"}; st = stats(BY, rows, eq0, eqi, pers)
        doc = dict(key=s["key"], asof=str(last.date()), day=str(day.date()), fields=FIELDS, sig=pack(BY, rows, kind), now=now_of(BY, s, rows, extra))
        ent = dict(key=s["key"], name=s["name"], status=s["status"], since=s["since"], text=s["text"], note=s["note"], fam=s["fam"], gated=s["gated"], periods=st,
                   pick=pick_evidence(BY, rows, {"2013-26": PER["2013-26"], "2020-26": PER["2020-26"]}),
                   years=years(BY, rows, eq0, "2013-01-01"), curve=curve(eq0, "2013-01-01"), now=dict(held=len(doc["now"]["held"]), due=len(doc["now"]["due"]), buys=len(doc["now"]["buys"]), invested=doc["now"]["invested"]))
        if not s["gated"] and BL is not None:
            if s["fam"] == "plan": e0, _, rows2, kind2, _ = run_plan(BL, s, "2004-01-01")
            else: e0, _, rows2, kind2, _ = run_swing(BL, s, "2004-01-01")
            old = dict(key=s["key"], asof=str(last.date()), fields=FIELDS, sig=pack(BL, rows2, kind2)); ent["periods"]["2004-12"] = stats(BL, rows2, e0, None, {"2004-12": PER["2004-12"]})["2004-12"]
            for p in ("2004-06", "2007-09", "2010-12"):
                a, b = {"2004-06": ("2004-01-01", "2006-12-31"), "2007-09": ("2007-01-01", "2009-12-31"), "2010-12": ("2010-01-01", "2012-12-31")}[p]; ent["periods"][p] = stats(BL, rows2, e0, None, {p: (a, b)})[p]
            ent["years_old"] = years(BL, rows2, e0, "2004-01-01"); ent["curve_old"] = curve(e0, "2004-01-01"); ent["old"] = True
            ent["pick"]["2004-12"] = pick_evidence(BL, rows2, {"2004-12": PER["2004-12"]})["2004-12"]
            json.dump(old, open(os.path.join(out_dir, f"strat_{s['key']}_old.json"), "w"), separators=(",", ":"), allow_nan=False)
        json.dump(doc, open(os.path.join(out_dir, f"strat_{s['key']}.json"), "w"), separators=(",", ":"), allow_nan=False); index.append(ent)
        n_sig = len(doc["sig"]) // len(FIELDS); print(f"{s['name']:32s} signals since 2013 {n_sig:5d} | bought {st['2013-26']['trades']:4d} | 2013-26 {100 * (st['2013-26'].get('g') or 0):+.1f}% / "
                                                   f"{100 * (st['2013-26'].get('dd') or 0):.1f}% | now {ent['now']} | {time.time() - t1:.0f}s", flush=True)
    syms = set()
    for f in glob.glob(os.path.join(out_dir, "strat_*.json")):
        x = json.load(open(f)); n = len(x.get("fields") or FIELDS); syms |= {str(v).split("~")[0] for v in x.get("sig", [])[1::n]}
    IDX = dict(v=1, asof=str(last.date()), day=str(day.date()), made=now.strftime("%Y-%m-%d %H:%M") + " Riyadh", fields=FIELDS, actions={str(k): v for k, v in ACTIONS.items()},
               names={s_: nmof(s_)[:26] for s_ in sorted(syms)},
               exits={str(k): v for k, v in EXITS.items()}, weather=WEATHER, periods=list(PER), strategies=index,
               note="Every strategy is replayed from 2013 on the same prices as your live list; price-only strategies also from 2004 (the Tadawul library). "
                    "Growth per calendar year; 'trades only' = idle money earning nothing; 'with interest' = idle money at the T-bill rate. A skipped signal's "
                    "result is what it would have made under the strategy's own sale rule. The live list is the record of what you traded.")
    json.dump(IDX, open(os.path.join(out_dir, "strat_index.json"), "w"), separators=(",", ":"), allow_nan=False)
    sizes = {os.path.basename(f): os.path.getsize(f) for f in glob.glob(os.path.join(out_dir, "strat_*.json"))}
    print(f"strategy book: {len(index)} strategies, close {IDX['asof']}, week complete {WK_OK} | largest file {max(sizes.values()) // 1000} KB ({max(sizes, key=sizes.get)}) | {time.time() - T0:.0f}s")


if __name__ == "__main__":
    main()
