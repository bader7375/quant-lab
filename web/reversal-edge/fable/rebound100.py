"""Rebound 100, on paper (research/r109, rule frozen on 2026-12-24): every evening's list for the 100 most traded US shares and the paper account that follows it. Nothing here touches the live system.
  python3 rebound100.py fetch    prices of the last 3.5 years for the symbols in us100_symbols.json (Yahoo) -> <work>/us100/*.csv     (about 1 to 2 minutes)
  python3 rebound100.py list     -> <work>/fable/lab_rebpaper.json: tonight's weather, the 100 shares, orders for the next New York open, the paper account since the freeze
  python3 rebound100.py show     prints the same in plain words
The account is not stored: it is followed again from the first evening every time, one evening at a time (rebound109.py, which reproduces the tested trades), so a missed day heals itself.
What was said on an evening is kept in 'said' as it was first written, and a later difference (Yahoo corrected a price) is shown, not hidden."""
import os, sys, json, glob, time, datetime as dt, numpy as np, pandas as pd
from zoneinfo import ZoneInfo
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); RS = os.path.join(HERE, "..", "research")
for p in ("r107", "r109", "edge26"): sys.path.insert(0, os.path.join(RS, p))
import clean107 as CL, rebound109 as RB, yf
WORK = os.environ["RE_WORK"]; DIR = os.path.join(WORK, "us100"); OUT = os.path.join(WORK, "fable", "lab_rebpaper.json"); SYM = os.path.join(HERE, "us100_symbols.json")
FIRST = "2026-12-23"                                                                       # the first evening of the paper account: orders for the open of 24 December 2026
SIZES = {"1": (.05, .025), "2": (.10, .05), "1.5": (.075, .0375)}
SHUT = {"2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24"}      # New York holidays
R = lambda x, n=2: None if x is None or not np.isfinite(x) else round(float(x), n)


def next_session(day):
    d = dt.date.fromisoformat(day)
    while True:
        d += dt.timedelta(1)
        if d.weekday() < 5 and d.isoformat() not in SHUT: return d.isoformat()


def fetch(threads=8):
    os.makedirs(DIR, exist_ok=True); L = json.load(open(SYM)); ny = dt.datetime.now(ZoneInfo("America/New_York")); today = ny.strftime("%Y-%m-%d"); unfinished = (ny.hour, ny.minute) < (16, 30); t0 = int(time.time()) - 1290 * 86400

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
    print(f"US prices for Rebound 100: {len(L) - len(bad)} of {len(L)} shares" + (f"; not refreshed: {', '.join(a + ' (' + b + ')' for a, b in bad[:12])}{' ...' if len(bad) > 12 else ''}" if bad else ""))


def panel(folder=DIR):
    F = {}
    for f in sorted(glob.glob(os.path.join(folder, "*.csv"))):
        s = os.path.basename(f)[:-4]; d = CL.read(f)
        if len(d) < 60: continue
        k, _ = CL.fix(d); F[s] = pd.DataFrame(dict(o=d.open * k, c=d.close * k, raw=d.close, x=d.volume * d.close))
    ix = F["IBM"].index; al = lambda q: pd.DataFrame({s: F[s][q] for s in F}).reindex(ix).astype(float); C, O = al("c"), al("o"); return C, O.where((O > 0) & ((O / C - 1).abs() < .6), C), al("x"), al("raw")


def run(folder=DIR, keep_trades=60):
    C, O, X, raw = panel(folder); D = [str(d.date()) for d in C.index]; i0 = D.index(FIRST); Cf = C.ffill().values; Of = O.where(O > 0, C).ffill().values; Cl = C.values; have = np.isfinite(Cl); nm = list(C.columns); names = json.load(open(SYM)); desks = {k: RB.Desk(size=z) for k, z in SIZES.items()}; days = []
    for t in range(i0, len(D)):
        e = RB.evening(C.iloc[:t + 1], X.iloc[:t + 1])
        for d in desks.values():
            if t > i0: d.morning(t, np.where(have[t], Of[t], Cf[t]), have[t])
            d.night(t, Cf[t], e)
        d = desks["1"]; days.append(dict(d=D[t], w=R(e["weather"]), buy=[[nm[j], h] for h in (0, 1) for j in d.buys[h]], sell=[nm[j] for h in (0, 1) for j in sorted(d.sells[h])], eq={k: R(q.eq, 5) for k, q in desks.items()}))
    d = desks["1"]; calm = bool(e["weather"] > RB.RB.R["calm"]); el = np.flatnonzero(e["el"]); el = el[np.argsort(-e["traded"][el])]; info = lambda j: names.get(nm[j], nm[j]); last = len(D) - 1
    row = lambda j: [nm[j], info(j), R(raw.values[last, j]), R(e["up"][j], 3), R(e["z3"][j]), R(e["S"][j]), R(e["traded"][j] / 1e9)]
    pos = [dict(sym=nm[j], name=info(j), kind=h, bought=D[p["day"]], px=R(p["px"], 3), now=R(Cf[last, j] / p["px"] - 1, 4), held=last - p["day"] + 1, sell=j in d.sells[h]) for h in (0, 1) for j, p in d.pos[h].items()]
    trades = [dict(sym=nm[j], name=info(j), kind=h, bought=D[a], sold=D[b], net=R(n, 4)) for h, j, a, b, n in d.trades]
    said = {}
    if os.path.exists(OUT): said = {q["d"]: q for q in json.load(open(OUT)).get("said", [])}
    seed = os.path.join(HERE, "..", "research", "r109", "paper.json")
    if os.path.exists(seed): said = {**{q["d"]: q for q in json.load(open(seed))}, **said}
    changed = [q["d"] for q in days if q["d"] in said and (said[q["d"]]["buy"], said[q["d"]]["sell"]) != (q["buy"], q["sell"])]
    keep = [said.get(q["d"], {k: q[k] for k in ("d", "w", "buy", "sell")}) for q in days]
    return dict(v=1, asof=D[-1], next=next_session(D[-1]), first=FIRST, weather=R(e["weather"]), calm=calm, line=RB.RB.R["calm"], dip=RB.RB.R["dip"], deep=RB.RB.R["deep"], lead=RB.RB.R["lead"], shares=[row(j) for j in el],
                buys=[dict(sym=nm[j], name=info(j), kind=h, close=R(raw.values[last, j]), z3=R(e["z3"][j]), S=R(e["S"][j]), up=R(e["up"][j], 3)) for h in (0, 1) for j in d.buys[h]], sells=[p for p in pos if p["sell"]], pos=pos, trades=trades[-keep_trades:], count=len(trades),
                eq=[[q["d"], q["eq"]["1"], q["eq"]["2"], q["eq"]["1.5"]] for q in days], said=keep, changed=changed)


def words(z):
    w = f"the US weather is {z['weather']:+.2f} ({'calm' if z['calm'] else 'not calm'}; calm is above {z['line']})"; o = [f"Rebound 100 on paper, close of {z['asof']}: {w}."]
    b = "; ".join(f"{p['sym']} ({'calm-weather dip, 5%' if p['kind'] == 0 else 'deep fall, 2.5%'})" for p in z["buys"]); s = "; ".join(f"{p['sym']} ({100 * p['now']:+.1f}%)" for p in z["sells"]); o.append(f"For the New York open of {z['next']}: buy {b or 'nothing'}; sell {s or 'nothing'}.")
    o.append(f"Holding {len(z['pos'])}. Finished trades since {z['first']}: {z['count']}. Paper account {100 * (z['eq'][-1][1] - 1):+.2f}% (1.5 times {100 * (z['eq'][-1][3] - 1):+.2f}%, twice the size {100 * (z['eq'][-1][2] - 1):+.2f}%).")
    if z["changed"]: o.append("Yahoo changed prices afterwards; these evenings would read differently today: " + ", ".join(z["changed"]) + ".")
    return "\n".join(o)


if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "show"
    if a == "fetch": fetch()
    elif a == "list": z = run(); os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump(z, open(OUT, "w"), separators=(",", ":"), allow_nan=False); print(words(z)); print(os.path.getsize(OUT), "bytes")
    else: print(words(run()))
