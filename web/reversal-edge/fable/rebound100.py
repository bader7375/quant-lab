"""Rebound 100, on paper (research/r109, rule frozen on 2026-12-24; complete share list since round 111): every evening's list for the 100 most traded US shares and the paper account that follows it. Nothing here touches the live system.
  python3 rebound100.py fetch    (1) Yahoo's public lists: does a share outside us100_symbols.json now trade enough to matter? It joins from tonight on. (2) prices of the last 3.5 years for every share (Yahoo) -> <work>/us100/*.csv   (about 1 minute)
  python3 rebound100.py list     -> <work>/fable/lab_rebpaper.json: tonight's weather, the 100 shares, orders for the next New York open, the paper account since the freeze
  python3 rebound100.py show     prints the same in plain words, writes nothing
  python3 rebound100.py replay   follows the account again from the first evening with today's prices and compares it with what was said (a check, by hand)
The document carries the account: what was said on an evening stays said, and each run only adds the evenings since the last one, so a missed day heals itself.
Before 'list', put the terminal's lab/rebpaper at <work>/fable/lab_rebpaper.json. Without it the account starts again from the first evening."""
import os, sys, json, glob, time, re, urllib.request, datetime as dt, numpy as np, pandas as pd
from zoneinfo import ZoneInfo
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); RS = os.path.join(HERE, "..", "research")
for p in ("r107", "r109", "edge26"): sys.path.insert(0, os.path.join(RS, p))
import clean107 as CL, rebound109 as RB, yf
WORK = os.environ["RE_WORK"]; DIR = os.path.join(WORK, "us100"); OUT = os.path.join(WORK, "fable", "lab_rebpaper.json"); SYM = os.path.join(HERE, "us100_symbols.json"); GROW = os.path.join(WORK, "us100_more.json")
FIRST = "2026-12-23"                                                                       # the first evening of the paper account: orders for the open of 24 December 2026
SIZES = {"1": (.05, .025), "2": (.10, .05), "1.5": (.075, .0375)}
SHUT = {"2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24"}      # New York holidays
NOT = set("GOOG FOX NWS UA PBR-A BRK-A LEN-B HEI-A BF-A ASA PPLI".split())                     # second share classes, a gold fund, a double of MTCH's old history
R = lambda x, n=2: None if x is None or not np.isfinite(x) else round(float(x), n)
key = lambda n: re.sub(r"[^a-z0-9]", "", re.sub(r"\b(class [a-z]|series [a-z]|inc|corp|corporation|company|co|ltd|limited|plc|holdings?|group|the|n\.?v|s\.?a|ag|se|adr|american depositary shares?)\b", "", n.lower()))


def next_session(day):
    d = dt.date.fromisoformat(day)
    while True:
        d += dt.timedelta(1)
        if d.weekday() < 5 and d.isoformat() not in SHUT: return d.isoformat()


def stored():
    try: return json.load(open(OUT))
    except (OSError, ValueError): return {}


def symbols():
    """the frozen file plus the shares that joined later: symbol -> name."""
    more = {**{s: v[0] for s, v in stored().get("more", {}).items()}, **({s: v[0] for s, v in json.load(open(GROW)).items()} if os.path.exists(GROW) else {})}; return {**json.load(open(SYM)), **more}


def lists():
    """every US-listed share in two public Yahoo lists, with today's money: symbol -> (name, price x average volume of three months)."""
    o = {}
    for scr in ("most_actives", "most_shorted_stocks"):
        st = 0
        while True:
            u = f"https://query1.finance.yahoo.com/v1/finance/screener/predefined/saved?formatted=false&lang=en-US&region=US&scrIds={scr}&count=250&start={st}"; r = {}
            for k in range(3):
                try:
                    with urllib.request.urlopen(urllib.request.Request(u if k % 2 == 0 else u.replace("query1", "query2"), headers={"User-Agent": yf.UA}), timeout=30) as f: r = json.load(f)["finance"]["result"][0]; break
                except Exception: time.sleep(2 * (k + 1))
            q = r.get("quotes") or []; st += len(q)
            for x in q:
                if x.get("quoteType") == "EQUITY" and x.get("exchange") in ("NMS", "NYQ", "NGM", "NCM", "ASE"): o[x["symbol"]] = (x.get("longName") or x.get("shortName") or "", (x.get("regularMarketPrice") or 0) * (x.get("averageDailyVolume3Month") or 0))
            if not q or st >= (r.get("total") or 0): break
    return o


def grow(floor):
    """new shares that trade at least 'floor' dollars a day: companies only, one class each."""
    have = symbols(); L = lists(); known = {key(n) for s, n in have.items() if s in L}; new = {}
    for s, (n, m) in sorted(L.items(), key=lambda q: -q[1][1]):
        if m < floor or s in have or s in NOT or re.search(r"-(P|W|U|R|WT|WS|UN|RI)[A-Z]?$", s) or re.search(r"\bfunds?\b|\bwarrants?\b|\bpreferred\b|\bunits?\b(?!ed)|\brights?\b|\bnotes?\b|% ", n.lower()) or key(n) in known: continue
        known.add(key(n)); new[s] = n
    return new, len(L)


def day_over(ny):
    """is today's New York session finished (half an hour ago or longer)? Yahoo gives the end of today's session, so a short day counts too (13:00 on the day before Christmas); without an answer: 16:30."""
    end = ny.replace(hour=16, minute=0, second=0, microsecond=0)
    try: e = dt.datetime.fromtimestamp(yf.chart("IBM", "range=1d&interval=1d")["chart"]["result"][0]["meta"]["currentTradingPeriod"]["regular"]["end"], ny.tzinfo); end = e if e.date() == ny.date() and 12 <= e.hour < 16 else end
    except Exception: pass
    return ny >= end + dt.timedelta(minutes=30)


def fetch(threads=8):
    """-> (shares that came, shares asked for)"""
    os.makedirs(DIR, exist_ok=True); ny = dt.datetime.now(ZoneInfo("America/New_York")); today = ny.strftime("%Y-%m-%d"); unfinished = not day_over(ny); t0 = int(time.time()) - 1290 * 86400
    sh = stored().get("shares") or []; floor = (min(r[6] for r in sh) * 1e9 if sh else 8e8) / 4; new, n = grow(floor); old = json.load(open(GROW)) if os.path.exists(GROW) else {}; json.dump({**old, **{s: [v, None] for s, v in new.items()}}, open(GROW, "w"))
    print(f"Yahoo's lists: {n} US shares; " + (f"new, trading at least ${floor/1e9:.2f}bn a day: " + ", ".join(f"{s} ({v})" for s, v in new.items()) if new else "no new share trades enough to matter") if n > 2000 else f"Yahoo's lists did not come ({n} shares): the known list is used"); L = symbols()

    def one(s):
        p = os.path.join(DIR, s + ".csv"); old = open(p).read() if os.path.exists(p) else None
        try:
            if yf.daily(s, DIR, period1=t0) is None: return s, "no data"
        except Exception as e:
            if old: open(p, "w").write(old)
            return s, str(e)[:60]
        rows = open(p).read().rstrip().split("\n")
        if unfinished and rows[-1].startswith(today): open(p, "w").write("\n".join(rows[:-1]) + "\n")            # today's bar is not finished
        return s, None
    with ThreadPoolExecutor(threads) as ex: bad = [r for r in ex.map(one, L) if r[1]]
    print(f"US prices for Rebound 100: {len(L) - len(bad)} of {len(L)} shares" + (f"; not refreshed: {', '.join(a + ' (' + b + ')' for a, b in bad[:12])}{' ...' if len(bad) > 12 else ''}" if bad else "")); return len(L) - len(bad), len(L)


def raw(folder=DIR): L = symbols(); return {os.path.basename(f)[:-4]: CL.read(f) for f in sorted(glob.glob(os.path.join(folder, "*.csv"))) if os.path.basename(f)[:-4] in L}


def panel(F, until=None, extra=()):
    """F: symbol -> Yahoo file. until: nothing after this day is used. extra: held shares that have no file any more, (symbol, day, last price): they keep their last price."""
    G = {}
    for s, d in F.items():
        if s in NOT: continue
        d = d.loc[:until] if until else d
        if len(d) < 60: continue
        k, _ = CL.fix(d); G[s] = dict(o=d.open * k, c=d.close * k, raw=d.close, x=d.volume * d.close)
    ix = G["IBM"]["c"].index
    for s, day, px in extra:
        if s not in G: q = pd.Series([px], [pd.Timestamp(day)]); G[s] = dict(o=q, c=q, raw=q, x=q * 0)
    al = lambda q: pd.DataFrame({s: G[s][q] for s in sorted(G)}).reindex(ix).astype(float); C, O = al("c"), al("o"); return C, O.where((O > 0) & ((O / C - 1).abs() < .6), C), al("x"), al("raw")


def dump(d, D, nm, px): return dict(cash=d.cash, eq=d.eq, pos=[[h, nm[j], p["sh"], p["px"], D[p["day"]], p["n"], float(px[j])] for h in (0, 1) for j, p in d.pos[h].items()], buys=[[h, nm[j]] for h in (0, 1) for j in d.buys[h]], sells=[[h, nm[j]] for h in (0, 1) for j in sorted(d.sells[h])])


def load(z, st, D, O):
    """the account as it was left. A dividend since then has lowered the old prices in Yahoo's file: the number of shares grows by the same factor, so the dividend counts."""
    d = RB.Desk(size=st); at = {s: j for j, s in enumerate(O.columns)}; d.cash, d.eq = z["cash"], z["eq"]
    for h, s, sh, px, day, n, _ in z["pos"]:
        t = D.index(day); o = O.iat[t, at[s]]; f = o / px if np.isfinite(o) and .5 < o / px < 2 else 1.; d.pos[h][at[s]] = dict(sh=sh / f, px=px * f, day=t, n=n)
    for h, s in z["buys"]:
        if s in at: d.buys[h].append(at[s])
    for h, s in z["sells"]: d.sells[h].add(at[s])
    return d


def run(F, doc=None, until=None):
    """adds every evening since the document's last one. doc: the document as it was left (None or without 'state': the account starts on the first evening)."""
    doc = doc or {}; st = doc.get("state"); held = {(p[1], st["d"], p[6]) for z in st["desk"].values() for p in z["pos"]} if st else set(); C, O, X, rw = panel(F, until, held); D = [str(d.date()) for d in C.index]; Cf = C.ffill().values; Of = O.where(O > 0, C).ffill().values; have = np.isfinite(C.values); nm = list(C.columns); names = symbols(); info = lambda s: names.get(s, s); last = len(D) - 1
    if st: i0 = D.index(st["d"]); desks = {k: load(st["desk"][k], z, D, O) for k, z in SIZES.items()}; said, eq, trades = list(doc["said"]), list(doc["eq"]), list(doc["trades"])
    else: i0 = D.index(FIRST) - 1; desks = {k: RB.Desk(size=z) for k, z in SIZES.items()}; said, eq, trades = [], [], []
    if i0 >= last and st: return doc
    for t in range(i0 + 1, len(D)):
        e = RB.evening(C.iloc[:t + 1], X.iloc[:t + 1])
        for k, d in desks.items():
            if st or t > i0 + 1: d.morning(t, np.where(have[t], Of[t], Cf[t]), have[t])
            d.night(t, Cf[t], e)
        d = desks["1"]; trades += [dict(sym=nm[j], name=info(nm[j]), kind=h, bought=D[a], sold=D[b], net=R(n, 4)) for h, j, a, b, n in d.trades]; d.trades = []; said.append(dict(d=D[t], w=R(e["weather"]), buy=[[nm[j], h] for h in (0, 1) for j in d.buys[h]], sell=[nm[j] for h in (0, 1) for j in sorted(d.sells[h])])); eq.append([D[t], *(R(desks[k].eq, 5) for k in SIZES)])
    d = desks["1"]; calm = bool(e["weather"] > RB.RB.R["calm"]); el = np.flatnonzero(e["el"]); el = el[np.argsort(-e["traded"][el])]
    row = lambda j: [nm[j], info(nm[j]), R(rw.values[last, j]), R(e["up"][j], 3), R(e["z3"][j]), R(e["S"][j]), R(e["traded"][j] / 1e9)]
    pos = [dict(sym=nm[j], name=info(nm[j]), kind=h, bought=D[p["day"]], px=R(p["px"], 3), now=R(Cf[last, j] / p["px"] - 1, 4), held=last - p["day"] + 1, sell=j in d.sells[h], **({} if have[last, j] else dict(gone=1))) for h in (0, 1) for j, p in d.pos[h].items()]
    more = {**{s: v for s, v in doc.get("more", {}).items()}, **({s: [v[0], v[1] or D[-1]] for s, v in json.load(open(GROW)).items() if s not in doc.get("more", {})} if os.path.exists(GROW) else {})}; won = sum(q["net"] > 0 for q in trades)
    return dict(v=2, asof=D[-1], next=next_session(D[-1]), first=FIRST, weather=R(e["weather"]), calm=calm, line=RB.RB.R["calm"], dip=RB.RB.R["dip"], deep=RB.RB.R["deep"], lead=RB.RB.R["lead"], shares=[row(j) for j in el],
                buys=[dict(sym=nm[j], name=info(nm[j]), kind=h, close=R(rw.values[last, j]), z3=R(e["z3"][j]), S=R(e["S"][j]), up=R(e["up"][j], 3)) for h in (0, 1) for j in d.buys[h]], sells=[p for p in pos if p["sell"]], pos=pos, trades=trades, count=len(trades), won=won,
                eq=eq, said=said, changed=doc.get("changed", []), more=more, state=dict(d=D[-1], desk={k: dump(q, D, nm, Cf[last]) for k, q in desks.items()}))


def words(z):
    w = f"the US weather is {z['weather']:+.2f} ({'calm' if z['calm'] else 'not calm'}; calm is above {z['line']})"; o = [f"Rebound 100 on paper, close of {z['asof']}: {w}."]
    b = "; ".join(f"{p['sym']} ({'calm-weather dip, 5%' if p['kind'] == 0 else 'deep fall, 2.5%'})" for p in z["buys"]); s = "; ".join(f"{p['sym']} ({100 * p['now']:+.1f}%)" for p in z["sells"]); o.append(f"For the New York open of {z['next']}: buy {b or 'nothing'}; sell {s or 'nothing'}.")
    o.append(f"Holding {len(z['pos'])}. Finished trades since {z['first']}: {z['count']}" + (f", {z['won']} won" if z["count"] else "") + f". Paper account {100 * (z['eq'][-1][1] - 1):+.2f}% (1.5 times {100 * (z['eq'][-1][3] - 1):+.2f}%, twice the size {100 * (z['eq'][-1][2] - 1):+.2f}%).")
    if any(p.get("gone") for p in z["pos"]): o.append("No price tonight for: " + ", ".join(p["sym"] for p in z["pos"] if p.get("gone")) + ". Look at the news of these shares.")
    return "\n".join(o)


if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "show"
    if a == "fetch": fetch()
    elif a == "list": z = run(raw(), stored()); os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump(z, open(OUT, "w"), separators=(",", ":"), allow_nan=False); print(words(z)); print(os.path.getsize(OUT), "bytes")
    elif a == "replay":
        z, s = run(raw()), stored(); p = {q["d"]: q for q in s.get("said", [])}; bad = [q["d"] for q in z["said"] if q["d"] in p and (p[q["d"]]["buy"], p[q["d"]]["sell"]) != (q["buy"], q["sell"])]; print(f"{len(z['said'])} evenings again from the first; other orders than were said on: {', '.join(bad) or 'none'}; account {z['eq'][-1][1]:.5f}, in the document {s['eq'][-1][1]:.5f}" if s.get("eq") else words(z))
    else: print(words(run(raw(), stored())))
