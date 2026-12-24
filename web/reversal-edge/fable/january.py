"""The January rebound (research/r123; rule frozen on 2026-12-25; all six lines of its exam held): once a year, for five weeks, 40 American income funds (closed-end funds of bonds, city bonds and preferred shares)
that cost less than at the last New Year and stand furthest below their own usual gap between price and worth. Beside it the two-order version: PCEF and XMPT, funds that hold such funds, half each.
Built and tested, NOT started: the paper book waits for the user's yes (START). No scheduled task runs this file.
  python3 january.py fetch     prices and evening worths (discount.py's series, about 1 minute) and the two funds
  python3 january.py list      -> <work>/fable/lab_january.json: the window, the 40 funds, the paper book once it is started, and the proof (january_proof.json)
  python3 january.py show      prints the same in plain words, writes nothing
The evening of the signal is the fifth-last New York session of the year: buy at the next open, sell at the first open of February. The worths of that evening often come only the next morning; until then the list
stands on the evening before (tested: the same result). Once the paper book has started its funds are never chosen again, and what it said on a day is never rewritten."""
import os, sys, json, time, datetime as dt, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import discount as Q
sys.path.insert(0, os.path.join(Q.RS, "r123")); import turn123 as T
L = Q.L; OUT = os.path.join(Q.WORK, "fable", "lab_january.json"); PROOF = os.path.join(HERE, "january_proof.json"); START = None                    # the year whose window is followed on paper: set on the day the user says yes (2026)
N, SIDE, TWO = 40, .002, {"PCEF": "Invesco CEF Income Composite ETF", "XMPT": "VanEck CEF Municipal Income ETF"}; SHUT = Q.SHUT | {"2028-01-17"}; KNOWN = 2027      # the last year whose window this calendar covers
R = Q.R


def session(d): return d.weekday() < 5 and d.isoformat() not in SHUT
def window(year):
    """the evening of the signal, the buying day, the selling day"""
    if year > KNOWN: raise SystemExit(f"the New York holidays after January {KNOWN + 1} are not in the calendar yet")
    d, k = dt.date(year, 12, 31), 0
    while True:
        k += session(d)
        if k == 5: break
        d -= dt.timedelta(1)
    b = dt.date(year + 1, 2, 1)
    while not session(b): b += dt.timedelta(1)
    return dict(year=year, signal=str(d), buy=Q.next_session(str(d)), sell=str(b))
def current(today): y = int(today[:4]); w = window(y - 1) if today[5:7] < "03" else None; return w if w and today <= w["sell"] else window(y)


def fetch():
    got = Q.fetch(); f = os.path.join(Q.DIR, "r114", "fof"); os.makedirs(f, exist_ok=True); t0 = int(time.time() - Q.YEARS * 365.25 * 86400)
    for s in TWO:
        try: ok = Q.yf.daily(s, f, period1=t0) is not None
        except Exception: ok = False
        print(s, "came" if ok else "did not come: the older file stays")
    return got


def series(D):
    """the two funds in the calendar of the 40: adjusted closes and opens, last raw close"""
    o = {}
    for s in TWO:
        p = os.path.join(L.BASE, "r114", "fof", s + ".csv")
        if os.path.exists(p): d = L.raw(p).reindex(D.d); k = d.adjclose / d.close; o[s] = dict(A=d.adjclose.ffill().values, O=(d.open.where(d.open > 0, d.close) * k).bfill(limit=5).ffill().values, P=d.close)
    return o


def choose(D, w):
    """the 40 funds as the evening of the signal knows them, or the last evening before it whose worths are in"""
    sig = int(D.d.searchsorted(pd.Timestamp(w["signal"]))); t = min(Q.tonight(D.Z), sig); p0 = int(np.flatnonzero(D.d < pd.Timestamp(f"{w['year']}-01-01"))[-1]); allf, pick = T.choose(D, t, p0, N); return t, p0, allf, pick


def paper(D, w, doc, F2, spy):
    """[day, the 40 funds, the two funds, S&P 500], each 1 = the start, after costs; new days are added, old ones stay."""
    old = doc.get("paper") if doc.get("paper") and doc["paper"]["year"] == w["year"] else dict(year=w["year"], funds=[D.names[j] for j in choose(D, w)[3]], eq=[], done=False); a = int(D.d.searchsorted(pd.Timestamp(w["buy"]))); b = int(D.d.searchsorted(pd.Timestamp(w["sell"]))); at = {s: j for j, s in enumerate(D.names)}
    if a >= len(D.d) or old["done"]: return old
    p = [at[s] for s in old["funds"] if s in at]; seen = old["eq"][-1][0] if old["eq"] else ""; miss = [s for s in old["funds"] if s not in at]
    def val(O, A, u): return float(O[b] / O[a] * (1 - SIDE) / (1 + SIDE)) if u == b else float(A[u] / O[a] / (1 + SIDE))
    raw = lambda u: [np.mean([val(D.O[:, j], D.A[:, j], u) for j in p]), np.mean([val(F2[s]["O"], F2[s]["A"], u) for s in F2]) if len(F2) == len(TWO) else np.nan, spy[u] / spy[a - 1]]
    eq = list(old["eq"]); last = np.array([np.nan if x is None else x for x in eq[-1][1:]]) if eq else None; k0 = int(D.d.searchsorted(pd.Timestamp(seen))) if eq else None; base = np.array(raw(k0)) if eq else None
    for u in range(a, min(b, len(D.d) - 1) + 1):
        d = str(D.d[u].date())
        if d <= seen: continue
        x = np.array(raw(u)); x = last * x / base if eq and base is not None else x; eq.append([d] + [R(z, 6) for z in x])          # a later repair of an old price changes the coming days, never the ones that were said
        if base is None: last, base = np.array([np.nan if z is None else z for z in eq[-1][1:]]), np.array(raw(u))
    now = min(b, len(D.d) - 1); rows = [[s, R(val(D.O[:, at[s]], D.A[:, at[s]], now) - 1, 4)] for s in old["funds"] if s in at]; return dict(old, eq=eq, rows=rows, missing=miss, done=bool(eq and eq[-1][0] >= w["sell"]))


def build(doc=None, today=None):
    doc = doc or {}; today = today or dt.datetime.now(Q.ZoneInfo("America/New_York")).strftime("%Y-%m-%d"); D = T.Data(); w = current(today); NM = Q.funds(); t, p0, allf, pick = choose(D, w); G = D.Z["G"].ffill(limit=5); usual = G.rolling(250, min_periods=200).mean().iloc[t].values; F2 = series(D); e = len(D.d) - 1
    if doc.get("paper") and doc["paper"]["year"] == w["year"]: at = {s: j for j, s in enumerate(D.names)}; pick = [at[s] for s in doc["paper"]["funds"] if s in at]
    row = lambda j: [D.names[j], NM.get(D.names[j], [D.names[j]])[0], L.GROUP.get(D.names[j])[0], R(D.P[e, j]), R(D.Z["N"].iat[t, j]), R(D.G[t, j], 4), R(usual[j], 4), R(D.z[t, j]), R(D.P[t, j] / D.P[p0, j] - 1, 4)]
    z = dict(v=1, asof=str(D.d[t].date()), priced=str(D.d[e].date()), win=w, final=bool(str(D.d[t].date()) == w["signal"]), started=START is not None, now=dict(funds=len(allf), fell=R(np.mean(D.P[t, allf] < D.P[p0, allf]), 3), gap=R(np.nanmean(D.G[t, allf]), 4), usual=R(np.nanmean(usual[allf]), 4), z=R(np.nanmean(D.z[t, allf])), pgap=R(np.nanmean(D.G[t, pick]), 4)),
             picks=[row(j) for j in pick], two=[[s, TWO[s], R(F2[s]["P"].ffill().iloc[-1])] for s in F2], paper=paper(D, w, doc, F2, D.Z["spy"].ffill().values) if START == w["year"] else doc.get("paper")); return dict(json.load(open(PROOF)), **z)          # between two windows the finished book stays


def words(z):
    w = z["win"]; n = z["now"]; o = [f"The January rebound, window {w['buy']} to {w['sell']} (signal: close of {w['signal']}). Worths of {z['asof']}{'' if z['final'] else ', the evening of the signal is not in yet'}: {n['funds']} income funds, {100*n['fell']:.0f}% cost less than at New Year, average gap {100*n['gap']:+.1f}% (usually {100*n['usual']:+.1f}%, z {n['z']:+.2f}).", f"{len(z['picks'])} funds, gap {100*n['pgap']:+.1f}% on average: " + " ".join(p[0] for p in z["picks"])]
    p = z["paper"]; o.append("Not started." if not p else "On paper: " + (f"{p['eq'][-1][0]}: the {len(p['funds'])} funds {100*(p['eq'][-1][1]-1):+.2f}%, S&P 500 {100*(p['eq'][-1][3]-1):+.2f}%" if p["eq"] else "waiting for the first open") + (", finished" if p["done"] else "")); return "\n".join(o)


if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "show"; Q.here()
    if a == "fetch": fetch()
    else:
        try: old = json.load(open(OUT))
        except (OSError, ValueError): old = {}
        z = build(old)
        if a == "list": os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump(z, open(OUT, "w"), separators=(",", ":"), allow_nan=False); print(os.path.getsize(OUT), "bytes")
        print(words(z))
