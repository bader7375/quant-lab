"""Trend in profitable companies (round 104, research/r104), for the strategy book: the tested rule replayed on the live Saudi panel
with the tested engine (research/r104/trendsim.py) and the same measures (research/r104/r104data.py).

The rule: a profitable company (a cash dividend went ex in the last 400 days, and not loss-making in its latest usable annual
accounts) closes at its highest close of the last 120 sessions while above its 200-session average -> buy at the next open, at
most 3 a day, calmest first, 20 positions of 5%. Sale at the next open after a close below the 100-session average. After a close
in storm or deep weather (market momentum -1.18 or lower) everything is sold at the next open and nothing is bought until it clears.

Signal rows for the book: every buy, and of the days a stock qualified but was not bought, the first day of each run of new
highs (no qualifying close in the 20 sessions before) - a trending stock qualifies for weeks, and listing every day would not fit.
A skipped row's result is what it would have made under the rule's own sale (from the next open)."""
import os, sys, json, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); R104 = os.path.join(HERE, "..", "research", "r104")
for _p in (HERE, R104): sys.path.insert(0, _p)
import r104data as RD, trendsim as TS, swingbook as SBk

RULE = dict(look="hi120", up="sma200", exit="sma100", slots=20, w=0.05, per_day=3, side=0.002, fresh=20)


def measures(B, P, work, until=None):
    """the round-104 measures on the live panel (B: the live Book, P: its panel with H, L, VAL), with the live dividend record."""
    al = lambda x: x.reindex(index=B.dates, columns=B.cols)
    X = RD.trend_feats(al(B.C), al(P["H"]), al(P["L"]), al(P["VAL"]))
    X["wx"] = SBk.prep(B)["wx"]
    paid, steady = RD.div_flags(B.dates, B.cols, RD.dividends(until=until or B.dates[-1], frozen=False, divdir=os.path.join(work, "edge26/data/div")))
    X.update(paid=paid, steady=steady, loss=np.zeros((B.T, B.N), bool) if B.LOSS is None else np.asarray(B.LOSS, bool))
    return X


def signals(B, X, ml=None):
    """ml: optional stock-ranker line (round 105: 0.5 = only signals the ranker puts at 50% or higher)."""
    C = X["C"]; base = B.EL & (X["nb"] >= 250) & np.isfinite(C)
    s = base & X["paid"] & ~X["loss"] & (C >= X[RULE["look"]]) & (C > X[RULE["up"]])
    return s if ml is None else s & (np.nan_to_num(B.PCT, nan=-1.0) >= ml)


def run(B, X, start="2013-01-01", cash=False, log=None, final=None, ml=None):
    sig = signals(B, X, ml); storm = X["wx"] >= 2; rk = -np.nan_to_num(X["vol"], nan=9)
    return TS.simulate(B, X, sig, rk, exit_kind="ma", ma_key=RULE["exit"], start=start, slots=RULE["slots"], w=RULE["w"], per_day=RULE["per_day"],
                       side=RULE["side"], cash=cash, force_exit=storm, regime=~storm, log=log, final=final)


def book(B, P, work, start="2013-01-01", ml=None):
    """-> eq (trades only), eq with interest, rows (the strategy book's signal rows), kind, extra (for the book at the last close)."""
    X = measures(B, P, work); log = []; fin = {}
    eq0, inv, TR = run(B, X, start, cash=False, log=log, final=fin, ml=ml); eqi, _, _ = run(B, X, start, cash=True, ml=ml)
    sig = signals(B, X, ml); storm = X["wx"] >= 2; T = B.T; Of, Cf, Cl = B.Of, B.Cf, B.Cl; ma = X[RULE["exit"]]; i0 = int(np.searchsorted(B.dates.values, np.datetime64(start)))
    held = np.zeros((T, B.N), bool)
    for r in TR.itertuples():
        xo = T if r.xo is None or not np.isfinite(r.xo) else int(r.xo); held[r.d1:xo, r.j] = True
    prev = np.zeros_like(sig)
    for k in range(1, RULE["fresh"] + 1): prev[k:] |= sig[:-k]
    code = {}
    for t, j, c in log: code[(int(t), int(j))] = c                         # the last word: a chosen buy that failed at the open
    rows = []; got = set()
    for r in TR.itertuples():                                                   # every buy
        i, j, d1 = int(r.i), int(r.j), int(r.d1); e = float(r.entry); got.add((i, j))
        if r.xo is None or not np.isfinite(r.xo): rows.append((i, j, 1, d1, e, None, float(Cf[T - 1, j]), Cf[T - 1, j] / e - 1 - .004, -1, RULE["w"])); continue
        xo = int(r.xo); why = 1 if storm[xo - 1] else 0
        rows.append((i, j, 1, d1, e, xo, float(r.exit), float(r.exit) / e - 1 - .004, why, RULE["w"]))
    for i in range(i0, T):                                                      # the skipped first days of runs of new highs
        for j in np.where(sig[i] & ~held[i])[0]:
            j = int(j)
            if (i, j) in got: continue
            act = code.get((i, j), -9)
            if prev[i, j] and not (i == T - 1 and act == 1): continue                # not the first day of a run (an order for the next open is always kept)
            act = {-1: -6}.get(act, act)                                        # day limit: here the calmer signals were taken
            if act == 1: act = -9 if i < T - 1 else 1                           # chosen at the last close: an order for the next open
            d1 = i + 1
            if d1 >= T: rows.append((i, j, act, d1, None, None, None, None, -1, RULE["w"] if act == 1 else 0.0)); continue
            e = Of[d1, j]; xo = None; why = -1
            for t in range(d1, T):
                c = Cl[t, j]
                if storm[t]: xo, why = t + 1, 1; break
                if np.isfinite(c) and np.isfinite(ma[t, j]) and c < ma[t, j]: xo, why = t + 1, 0; break
            if xo is not None and xo >= T: xo, why = None, -1
            xp = Of[xo, j] if xo is not None else Cf[T - 1, j]
            rows.append((i, j, act, d1, e, xo, xp, (xp / e - 1 - .004) if e > 0 else None, why, 0.0))
    rows.sort(key=lambda r: (r[0], r[1]))
    Z = (X["C"] / ma - 1) * 100                                                  # shown measure: % above the 100-session average
    return eq0, eqi, rows, (lambda i, j: 0), dict(final=fin, X=X, Z=Z, TR=TR)


def reproduces(B, rows, ref_file=os.path.join(R104, "r104_trades.json")):
    """the tested trades on the frozen panel (research/r104/r104_trades.json, or r105's for the ranker version, to the 2026-12-16
    close) against this replay. -> (True/False, a short note)."""
    try: ref = json.load(open(ref_file))
    except Exception as x: return None, f"no reference ({x})"
    d = B.dates; cut = pd.Timestamp(ref["asof"]); k = int(np.searchsorted(d.values, np.datetime64(cut), side="right"))
    mine = set()
    for i, j, act, d1, e, xo, xp, net, why, w in rows:
        if act != 1 or d1 >= k: continue
        sold = str(d[xo].date()) if xo is not None and xo < k else None
        mine.add((str(d[i].date()), str(B.cols[j]), str(d[d1].date()), sold))
    theirs = {(a, s, b, x if x is not None and pd.Timestamp(x) <= cut else None) for a, s, b, _, x, _ in ref["trades"]}
    diff = mine ^ theirs
    return (len(diff) == 0), (f"{len(theirs)} trades to {ref['asof']}: identical" if not diff else f"{len(diff)} of {len(theirs)} trades differ (Yahoo may have revised prices or dividends)")


def now(B, rows, extra, nmof, R):
    """the book at the last close: positions held, sales at the next open, buys at the next open."""
    T = B.T; d = B.dates; Cl, Cf = B.Cl, B.Cf; fin = extra["final"]; sells = set(fin.get("sells", [])); held, due, buys = [], [], []
    for i, j, act, d1, e, xo, xp, net, why, w in rows:
        if act != 1: continue
        sym = str(B.cols[j]); base = dict(sym=sym, name=nmof(sym)[:30], w=R(w, 4), signal=str(d[i].date()))
        if d1 >= T: buys.append(dict(base, close=R(Cl[T - 1, j], 3))); continue
        if xo is None:
            p = dict(base, bought=str(d[d1].date()), entry=R(e, 3), last=R(Cf[T - 1, j], 3), ret=R(Cf[T - 1, j] / e - 1, 4) if e else None, held=int(T - d1))
            (due if j in sells else held).append(p)
    return dict(held=held, due=due, buys=buys, invested=R(sum(p["w"] for p in held) + sum(b["w"] for b in buys), 4))
