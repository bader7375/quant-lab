"""The US strategy book (round 98; the user, 2026-12-15: "Create strategy for us market"). The four US rules round 98 tested, each
with every buy signal it gave since 2001 (bought or skipped, and why), what each signal did under the rule's own sale, the account it
makes and its book at the last close. Paper and research only: nothing US is traded.

Usage: RE_WORK=<work folder> python3 strategies_us.py   (after export_us.py, which it reads for the close and the next session)
  -> <work>/fable/us/us_s_index.json, us_s_<key>.json (recent signals) and us_s_<key>_old.json (older signals)
The rules are round 98's, replayed on the same panel (the US 200 with 3+ years of prices, idle money earning nothing). Signal rows:
the Saudi book's FIELDS; "z" is the rule's own measure (stretch Z, Band Z or the 2-session RSI). A document holds at most LIMIT
bytes, so busy rules keep their older signals in fewer years (the index says which years each document holds)."""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "research", "r72"))
import wpanel, swingbook as SBk, swingrule as SR
from engine import Book
from bookparts import R, pack, pick_evidence, stats, curve, years
T0 = time.time(); WORK = os.environ["RE_WORK"]; UD = os.path.join(WORK, "fable", "us"); RES = os.path.join(HERE, "..", "research")
LST = json.load(open(os.path.join(WORK, "edge26", "data", "us200_list.json"))); LAT = json.load(open(os.path.join(UD, "us_latest.json")))
FIELDS = ["date", "sym", "z", "weather", "kind", "action", "bought", "entry", "sold", "exit", "result", "held", "why", "size", "vrank"]
ACTIONS = {1: "bought", 0: "no free slot", -1: "day limit: more volatile signals were taken", -2: "already held", -4: "not enough room left", -9: "not bought"}
EXITS = {0: "back to normal", 1: "time limit", -1: "still open"}
WEATHER = ["calm", "clouds", "storm", "deep"]; ALLW = (0, 1, 2, 3); LIMIT = 230_000
PER = {"2001-09": ("2001-01-01", "2009-12-31"), "2010-19": ("2010-01-01", "2019-12-31"), "2001-19": ("2001-01-01", "2019-12-31"),
       "2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31"), "2001-26": ("2001-01-01", "2026-12-31")}
R98 = {"swing": "U1 the swing (as in the US view)", "bb": "U2 Bollinger reversion in an uptrend", "rsi": "U3 2-day RSI dip in an uptrend", "calm": "U4 the swing plus calm dips in an uptrend"}

S_ = [dict(key="swing", name="US swing", status="paper (US view)", since="2026-11-24", kind="swing", zname="Stretch Z", exit0="the stretch was gone",
           text="First close with stretch Z at -2.5 or lower in storm or deep weather (US market momentum -1.18 or lower). One new buy a day, most "
                "volatile first, up to 12 positions of 2.1% (4.2% in deep weather). Sell at the open after the first close with stretch Z at 0 or "
                "higher, or after 40 sessions.",
           note="The US view's paper strategy (round 84). Round 98 looked for something better and found nothing: it stays."),
      dict(key="bb", name="Bollinger reversion", status="research: failed", since="2026-12-15", kind="bb", zname="Band Z", exit0="back to the middle band",
           line=-2.0, target=0.0, cap=10, slots=10, per_day=2, size=.10,
           text="First close below the lower Bollinger band (20 sessions, 2 standard deviations: Band Z -2 or lower) while the stock closes above "
                "its 200-session average. Up to 10 positions of 10%, at most 2 new buys a day, most volatile first. Sell at the open after the first "
                "close at or above the middle band (the 20-session average), or after 10 sessions.",
           note="Round 98's choice from 2001-19 (+5.2% a year). In 2020-26 it lost money (-1.7% a year, worst fall 50%) and did no better than "
                "random picks: it failed. Research only."),
      dict(key="rsi", name="2-day RSI dip", status="research: not chosen", since="2026-12-15", kind="rsi", zname="2-day RSI", exit0="RSI back to 70",
           line=5.0, target=70.0, cap=10, slots=10, per_day=2, size=.10,
           text="First close with the 2-session RSI at 5 or lower (two sharp down days) while the stock closes above its 200-session average. Up to "
                "10 positions of 10%, at most 2 new buys a day, most volatile first. Sell at the open after the first close with the 2-session RSI "
                "at 70 or higher, or after 10 sessions.",
           note="Round 98: not chosen from 2001-19. In 2020-26 it made +11.1% a year, with a 38% fall; at 0.8% costs it lost money in 2001-19. "
                "Watch it here on paper; it has not passed a test."),
      dict(key="calm", name="US swing + calm dips", status="research: not eligible", since="2026-12-15", kind="calm", zname="Stretch Z", exit0="back to its sale level",
           text="The US swing plus a calm-weather layer: in calm or clouds weather, a first close at stretch Z -2.5 or lower in a stock up over the "
                "past year while the market is above its 200-session average; half size, sold at stretch Z -1.0 or after 20 sessions.",
           note="Round 98: it lost money in 2001-09, like the swing; in 2020-26 it was within about 1 point a year of the swing. Research only.")]


def book():
    P = wpanel.panel(os.path.join(WORK, "edge26", "data", "us200"), jump=np.inf); return Book(C=P["C"], O=P["O"], elig=P["elig"], week="W-FRI")


def tables(B):
    """round 98's measures, each from closes up to that close: Band Z (Bollinger 20, 2), the 2-session RSI, the 200-session uptrend."""
    C = B.C; ma20 = C.rolling(20, min_periods=20).mean(); sd20 = C.rolling(20, min_periods=20).std(ddof=0); ZB = ((C - ma20) / sd20.where(sd20 > 0)).values
    d = C.diff(); up = d.clip(lower=0); dn = -d.clip(upper=0); au = up.ewm(alpha=.5, adjust=False).mean(); ad = dn.ewm(alpha=.5, adjust=False).mean()
    RSI2 = (100 - 100 / (1 + au / ad.where(ad > 0))).where(ad > 0, 100.0).where(C.notna()).values
    up200 = (C > C.rolling(200, min_periods=150).mean()).values
    Cf = C.ffill(); up_s = (Cf.shift(20) / Cf.shift(270) - 1 > 0).values; idx = np.exp(B.mret.fillna(0).cumsum()); up_m = (idx > idx.rolling(200, min_periods=150).mean()).values
    return dict(ZB=ZB, RSI2=RSI2, up200=up200, up_s=up_s, up_m=up_m)


def parts(B, X, s):
    if s["kind"] == "swing": return dict(wplan=SR.WPLAN, slots=12, per_day=1, base=1 / 48)
    if s["kind"] == "calm":
        wx = SBk.prep(B)["wx"]; sto = np.isin(wx, (2, 3))[:, None]; gate = sto | (X["up_s"] & X["up_m"][:, None])
        return dict(wplan={0: (-2.5, -1.0, 20, .5), 1: (-2.5, -1.0, 20, .5), 2: (-2.5, 0.0, 40, 1.0), 3: (-2.5, 0.0, 40, 2.0)}, gate=gate, slots=12, per_day=1, base=1 / 48)
    return dict(wplan={w: (s["line"], s["target"], s["cap"], 1.0) for w in ALLW}, Zx=X["ZB" if s["kind"] == "bb" else "RSI2"], gate=X["up200"],
                slots=s["slots"], per_day=s["per_day"], base=s["size"], maxexp=1.0)


def run_rule(B, X, s, start="2001-01-01"):
    """the strategy book's rows for one rule (as strategies.run_swing): every candidate, bought or why not, and its result under the rule's own sale."""
    kw = parts(B, X, s); eq0, TR, OR = SBk.simulate(B, start=start, cash=False, want_orders=True, **kw)
    wplan = kw["wplan"]; cand = SBk.candidates(B, wplan, gate=kw.get("gate"), Zx=kw.get("Zx")); Z = kw["Zx"] if kw.get("Zx") is not None else SBk.prep(B)["Z"]
    wx = SBk.prep(B)["wx"]; Of, T = B.Of, B.T; i0 = max(1, int(np.searchsorted(B.dates.values, np.datetime64(start))))
    pos = [(int(r.i), int(r.j), int(r.d1), int(r.ex), float(r.w), float(r.ret), int(r.why)) for r in TR.itertuples()] + [(h["i"], h["j"], h["d1"], 10 ** 9, h["w"], np.nan, -1) for h in OR["held"]]
    bought = {(p[0], p[1]): p for p in pos}; byday = {}
    for p in pos: byday[p[0]] = byday.get(p[0], 0) + 1
    order_buys = {int(b["j"]) for b in OR["buys"]}; last_i = T - 1; held_by_j = {}
    for p in pos: held_by_j.setdefault(p[1], []).append((p[2], p[3]))
    starts = np.array(sorted(p[2] for p in pos)); ends = np.array(sorted(p[3] for p in pos)); wp = lambda t: wplan.get(int(wx[t]), wplan[max(wplan)]); rows = []
    for i, j in zip(*np.where(cand)):
        if i < i0: continue
        i, j = int(i), int(j); d1 = i + 1; p = bought.get((i, j))
        if p is None and i == last_i and j in order_buys:
            rows.append((i, j, 1, d1, None, None, None, None, -1, float(next(b["w"] for b in OR["buys"] if int(b["j"]) == j)))); continue
        if p is not None:
            e = Of[p[2], j]; xo = p[3] if p[3] < T else None; xp = Of[xo, j] if xo is not None else B.Cf[T - 1, j]
            rows.append((i, j, 1, p[2], e, xo, xp, (xp / e - 1 - .004) if e > 0 else None, p[6] if xo is not None else -1, p[4])); continue
        if any(a <= i < b for a, b in held_by_j.get(j, [])): act = -2
        elif byday.get(i, 0) + (len(order_buys) if i == last_i else 0) >= kw["per_day"]: act = -1
        else:
            used = int((starts <= i).sum() - (ends <= i + 1).sum()) + byday.get(i, 0); act = 0 if used >= kw["slots"] else -4
        if d1 >= T: rows.append((i, j, act, d1, None, None, None, None, -1, 0.0)); continue
        _, tg, cp, _ = wp(i); e = Of[d1, j]; xo = None; why = -1
        for t in range(d1, T):
            if np.isfinite(Z[t, j]) and Z[t, j] >= tg: xo, why = t + 1, 0; break
            if t - d1 + 1 >= cp: xo, why = t + 1, 1; break
        if xo is not None and xo >= T: xo, why = None, -1
        xp = Of[xo, j] if xo is not None else B.Cf[T - 1, j]; rows.append((i, j, act, d1, e, xo, xp, (xp / e - 1 - .004) if e > 0 else None, why, 0.0))
    kind = (lambda i, j: 2 if wx[i] in (0, 1) else 0) if s["kind"] == "calm" else (lambda i, j: 0)
    return eq0, rows, kind, Z, TR, OR


NM = LST.get("names") or {}
nmof = lambda s: NM.get(s) or s


def now_of(B, rows, OR):
    """the rule's book at the last close: positions held, sales due at the next open, buys for the next open."""
    T = B.T; d = B.dates; sells = {int(j) for j, _ in OR["sells"]}; held, due, buys = [], [], []
    for i, j, act, d1, e, xo, xp, net, why, w in rows:
        if act != 1: continue
        sym = str(B.cols[j]); base = dict(sym=sym, name=nmof(sym)[:30], w=R(w, 4), signal=str(d[i].date()))
        if d1 >= T: buys.append(dict(base, close=R(B.Cl[T - 1, j], 3))); continue
        if xo is None:
            p = dict(base, bought=str(d[d1].date()), entry=R(e, 3), last=R(B.Cf[T - 1, j], 3), ret=R(B.Cf[T - 1, j] / e - 1, 4) if e else None, held=int(T - d1))
            (due if j in sells else held).append(p)
    return dict(held=held, due=due, buys=buys, invested=R(sum(p["w"] for p in held) + sum(b["w"] for b in buys), 4))      # after the next open (a sale due frees its slot), as the Saudi book


def split(B, rows, kind, Z):
    """the recent document (signals from the latest start year that fits) and the older one (the earliest start year that fits)."""
    yr = np.array([B.dates[r[0]].year for r in rows]); size = lambda sig: len(json.dumps(dict(sig=sig), separators=(",", ":")))
    sub = lambda a, b: [r for r, y in zip(rows, yr) if a <= y <= b]
    for rf in (2020, 2021, 2022, 2023, 2024, 2025, 2026):
        sig = pack(B, sub(rf, 9999), kind, Z)
        if size(sig) <= LIMIT: break
    old, of = None, None
    for y0 in range(2001, rf):
        o = pack(B, sub(y0, rf - 1), kind, Z)
        if size(o) <= LIMIT: old, of = o, y0; break
    return sig, rf, old, of


def main():
    B = book(); X = tables(B); last = B.dates[-1]; asof = str(last.date())
    if asof != LAT["asof"]: raise SystemExit(f"FAILED: the US prices end {asof} but the US export is for {LAT['asof']}: run export_us.py first")
    for f in os.listdir(UD):
        if f.startswith("us_s_"): os.remove(os.path.join(UD, f))
    chk = json.load(open(os.path.join(RES, "r98", "r98_confirm.json")))["rules"]; repro = []; index = []
    for s in S_:
        t1 = time.time(); eq0, rows, kind, Z, TR, OR = run_rule(B, X, s); st = stats(B, rows, eq0, None, PER)
        for e in ("2001-09", "2010-19"):                                       # closed periods must match round 98; a later Yahoo revision is reported, not hidden
            a, b = chk[R98[s["key"]]]["perf"][e], st[e]
            if abs(a["g"] - b["g"]) > 1e-4 or abs(a["dd"] - b["dd"]) > 1e-4: repro.append(f"{s['name']} {e}: {100 * b['g']:+.2f}% / {100 * b['dd']:.2f}% now, {100 * a['g']:+.2f}% / {100 * a['dd']:.2f}% when tested")
        if s["key"] == "swing":                                                # the same trades as the US view's book (export_us.py)
            for e, v in LAT["swing"]["record"]["eras"].items():
                if e not in PER: continue
                a_, b_ = PER[e]; y = B.dates[TR.d1.values]; n_ = int(((y >= a_) & (y <= b_)).sum())
                if n_ != v["n"]: repro.append(f"US swing {e}: {n_} closed trades here, {v['n']} in the US view")
        sig, rf, old, of = split(B, rows, kind, Z); nw = now_of(B, rows, OR)
        doc = dict(key=s["key"], asof=asof, day=LAT["day"], fields=FIELDS, sig=sig, now=nw)
        ent = dict(key=s["key"], name=s["name"], status=s["status"], since=s["since"], text=s["text"], note=s["note"], fam="swing", gated=False, zname=s["zname"], exit0=s["exit0"],
                   periods=st, pick=pick_evidence(B, rows, {"2001-19": PER["2001-19"], "2020-26": PER["2020-26"]}), years=years(B, rows, eq0, "2001-01-01"),
                   curve=curve(eq0, "2001-01-01", week="W-FRI"), now=dict(held=len(nw["held"]), due=len(nw["due"]), buys=len(nw["buys"]), invested=nw["invested"]),
                   rfrom=rf, old=old is not None, ofrom=of)
        json.dump(doc, open(os.path.join(UD, f"us_s_{s['key']}.json"), "w"), separators=(",", ":"), allow_nan=False)
        if old is not None: json.dump(dict(key=s["key"], asof=asof, fields=FIELDS, sig=old, years=[of, rf - 1]), open(os.path.join(UD, f"us_s_{s['key']}_old.json"), "w"), separators=(",", ":"), allow_nan=False)
        index.append(ent); n_sig = len(rows)
        print(f"{s['name']:24s} signals since 2001 {n_sig:6d} | recent from {rf}, older from {of} | 2001-26 {100 * (st['2001-26'].get('g') or 0):+.1f}% / {100 * (st['2001-26'].get('dd') or 0):.1f}% | "
              f"now {ent['now']} | {time.time() - t1:.0f}s", flush=True)
    syms = set()
    for s in S_:
        for f in (f"us_s_{s['key']}.json", f"us_s_{s['key']}_old.json"):
            p = os.path.join(UD, f)
            if os.path.exists(p): syms |= {str(v) for v in json.load(open(p))["sig"][1::len(FIELDS)]}
    IDX = dict(v=1, market="us", asof=asof, day=LAT["day"], made=pd.Timestamp.now(tz="Asia/Riyadh").strftime("%Y-%m-%d %H:%M") + " Riyadh", fields=FIELDS,
               actions={str(k): v for k, v in ACTIONS.items()}, names={s_: nmof(s_)[:26] for s_ in sorted(syms)}, exits={str(k): v for k, v in EXITS.items()}, weather=WEATHER,
               periods=["2020-26", "2023-26", "2010-19", "2001-09", "2001-26"], plist=["2001-09", "2010-19", "2001-19", "2020-26", "2023-26", "2001-26"], pickp=["2001-19", "2020-26"],
               start="2001", refkey="swing", refalt="rsi", repro=repro, strategies=index,
               note="Every US rule is replayed from 2001 on the US 200 (the stocks with 3+ years of prices), price only, idle money earning nothing. The list "
                    "was picked in 2026 from stocks that went up a lot, so every number here is flattered. A skipped signal's result is what it would have "
                    "made under the rule's own sale. Nothing US is traded.")
    json.dump(IDX, open(os.path.join(UD, "us_s_index.json"), "w"), separators=(",", ":"), allow_nan=False)
    sizes = {f: os.path.getsize(os.path.join(UD, f)) for f in os.listdir(UD) if f.startswith("us_s_")}
    print(f"US strategy book: {len(index)} rules, close {asof} | reproduces round 98 and the US view: {'yes' if not repro else 'NO: ' + '; '.join(repro)} | "
          f"largest file {max(sizes.values()) // 1000} KB ({max(sizes, key=sizes.get)}) | {time.time() - T0:.0f}s")


if __name__ == "__main__":
    main()
