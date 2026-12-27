"""The evening option prices for the better forecast of US options (document lab/usiv, round 144). NOT switched on: no scheduled task calls it; it waits for the user's yes (research/PENDING.md, item 34).
The frozen parts (how much the option prices count, their usual surcharge, the chance table) stay as research/r144/page144.py wrote them. New each day is only what the option prices of one evening charge, per share.
  1. ask DoltHub (post-no-preference/options, CC BY-SA 4.0) for the options of the page's shares that end in 5 to 75 days; the evening of day t is there from about 06:33 UTC of day t+1
  2. for each share and end date: the price that calls and puts together stand for, and the yearly swing charged at that price (Black 1976), as in research/r144/chainiv144.py
  3. the swing of one day until 5, 7, 10, 15, 21, 30 and 42 sessions ahead, as in learn144.charged
A quarter for which no surcharge was worked out keeps the last one. Quotes that do not fit the share's price are left out; then that share falls back to the formula alone.
Usage: python3 usiv.py <stored lab/usiv.json> <stored us/latest.json> <out.json> [evening, else the newest one there] [a saved day table instead of the web]"""
import sys, os, json, time, math, datetime as dt, urllib.parse, urllib.request, urllib.error, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
URL = "https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master?"; SHARES, WORKERS, FULL, NEED = 5, 6, 1000, .8      # shares in one question, questions at once, the most rows an answer holds, least part of the shares
CND = np.frompyfunc(lambda x: .5 * math.erfc(-x / math.sqrt(2)), 1, 1); N = lambda x: CND(x).astype(float); log = lambda *a: print(*a, flush=True)


def ask(sql, tries=4):
    for k in range(tries):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(URL + urllib.parse.urlencode({"q": sql}), headers={"User-Agent": "research-script/1.0"}), timeout=110))
            if d.get("query_execution_status") == "Success": return d["rows"]
            why = str(d.get("query_execution_message"))[:120]
        except urllib.error.HTTPError as e:
            why = f"HTTP {e.code}"
            if e.code in (401, 403, 404): break
        except Exception as e: why = f"{type(e).__name__}: {e}"[:120]
        time.sleep(4 * (k + 1))
    raise RuntimeError("DoltHub did not answer: " + why)


def quotes(day, syms):
    a, b = (dt.date.fromisoformat(day) + dt.timedelta(days=x) for x in (5, 75))
    def some(g):
        r = ask(f"SELECT act_symbol, expiration, strike, call_put, bid, ask FROM option_chain WHERE date='{day}' AND act_symbol IN ({','.join(repr(s) for s in g)}) AND expiration BETWEEN '{a}' AND '{b}'")
        if len(r) >= FULL and len(g) > 1: return some(g[::2]) + some(g[1::2])                 # the answer was cut off: ask for fewer shares
        return r
    with ThreadPoolExecutor(WORKERS) as ex: R = [x for y in ex.map(some, [syms[i:i + SHARES] for i in range(0, len(syms), SHARES)]) for x in y]
    q = pd.DataFrame(R, columns=["act_symbol", "expiration", "strike", "call_put", "bid", "ask"]); return pd.DataFrame(dict(sym=q.act_symbol, exp=q.expiration, k=q.strike.astype(float), put=q.call_put.str[0].eq("P"), bid=q.bid.astype(float), ask=q.ask.astype(float)))


def saved(f, syms):
    q = pd.read_csv(f, header=None, names=["date", "sym", "exp", "k", "cp", "bid", "ask", "vol", "delta"], dtype={"date": str, "sym": str, "exp": str, "cp": str}, na_values=[""], keep_default_na=False); q = q[q.sym.isin(syms)]; return pd.DataFrame(dict(sym=q.sym, exp=q.exp, k=q.k, put=q.cp.str[0].eq("P"), bid=q.bid, ask=q.ask))


def swing(m, F, K, t, df, put):
    """yearly swing of a price, by halving; nan when the price cannot come from any swing"""
    c = m / df + np.where(put, F - K, 0.); low = np.maximum(F - K, 0.); a, b = np.full(len(m), .02), np.full(len(m), 6.); s, lk = math.sqrt(t), np.log(F / K)
    for _ in range(36): v = (a + b) / 2; d = lk / (v * s) + v * s / 2; up = F * N(d) - K * N(d - v * s) < c; a, b = np.where(up, v, a), np.where(up, b, v)
    return np.where((c > low + 1e-6) & (c < F), (a + b) / 2, np.nan)


def pairs(q, day, rate):
    """share -> [days, price that calls and puts stand for, strike used, gap, the end date's rows], for each end date"""
    q = q[(q.bid > 0) & (q.ask >= q.bid)]; m = (q.bid + q.ask) / 2; q = q.assign(m=m, w=q.ask - q.bid)[(q.ask - q.bid) <= .5 * m]; q["days"] = (pd.to_datetime(q.exp) - pd.Timestamp(day)).dt.days; q = q[(q.days >= 5) & (q.days <= 75)]; O = {}
    for (s, d), g in q.groupby(["sym", "days"]):
        j = g[~g.put].merge(g[g.put], on="k", suffixes=("c", "p"))
        if not len(j): continue
        r = j.loc[(j.mc - j.mp).abs().idxmin()]; df = math.exp(-rate * d / 365); O.setdefault(s, []).append((int(d), r.k + (r.mc - r.mp) / df, r.k, (r.wc + r.wp) / (r.mc + r.mp), g, df))
    return O


def one(L, S, wide, times):
    """-> (ln of the swing of one day until each time, gap in %) of one share, or None"""
    T, V, G = [], [], []
    for d, F, K, gap, g, df in L:
        if not (F > 0 and abs(math.log(K / F)) < .12 and S and abs(math.log(F / S)) < wide): continue
        o = g[g.put == (g.k < F)].sort_values("k"); v = swing(o.m.values, F, o.k.values, d / 365, df, o.put.values); x = np.log(o.k.values / F); ok = np.isfinite(v) & (np.abs(x) < 2); x, v = x[ok], v[ok]; j = int(np.searchsorted(x, 0.))
        if j == 0 or j == len(x): continue
        w = -x[j - 1] / (x[j] - x[j - 1]) if x[j] > x[j - 1] else 0.; a = v[j - 1] * (1 - w) + v[j] * w
        if .05 <= a <= 5: T.append(d); V.append(a * a * d / 365); G.append(gap)
    if not T: return None
    out = []
    for h in times:
        H = round(h * 7 / 5); lo = [i for i, d in enumerate(T) if d <= H]; hi = [i for i, d in enumerate(T) if d >= H]
        if lo and hi: a, b = lo[-1], hi[0]; tv = V[a] if T[a] == T[b] else V[a] + (V[b] - V[a]) * (H - T[a]) / (T[b] - T[a])
        else: a = lo[-1] if lo else hi[0]; tv = V[a] * H / T[a]
        out.append(.5 * math.log(max(tv, 1e-9) / H * 365 / 252))
    return out, 100 * G[min(range(len(T)), key=lambda i: abs(T[i] - 30))]


def make(old, scan, out, day=None, table=None, rate=None):
    t0 = time.time(); P = json.load(open(old)); P = P.get("data", P); U = json.load(open(scan)); U = U.get("data", U); dolt = {r["sym"]: r["sym"].replace("-", ".") for r in U["scan"]}
    day = day or str(ask("SELECT MAX(date) AS d FROM option_chain")[0]["d"])[:10]
    while dt.date.fromisoformat(day).weekday() > 4: day = str(dt.date.fromisoformat(day) - dt.timedelta(days=1))
    later = np.busday_count(day, U["asof"])
    if later < 0 and not table: day = U["asof"]; later = 0                                      # a stamp after the last close of the page is a holiday or not yet of use
    if day <= P["asof"] and not table: log("nothing new: the page has the option prices of", P["asof"]); return None
    if rate is None:
        try: r = json.load(urllib.request.urlopen(urllib.request.Request("https://query1.finance.yahoo.com/v8/finance/chart/%5EIRX?range=10d&interval=1d", headers={"User-Agent": "Mozilla/5.0"}), timeout=30))["chart"]["result"][0]; rate = [c for c in r["indicators"]["quote"][0]["close"] if c][-1] / 100
        except Exception: rate = .035
    asked = list(dolt.values()); q = saved(table, asked) if table else quotes(day, asked); L = pairs(q, day, max(rate, 0)); close = {dolt[r["sym"]]: r["c"] / (1 + (r.get("chg") or 0)) if later > 0 else r["c"] for r in U["scan"] if r.get("c")}
    off = [abs(math.log(min(v, key=lambda x: abs(x[0] - 30))[1] / close[s])) for s, v in L.items() if close.get(s)]; wide = .08 if off and float(np.median(off)) <= .0065 else .18; sh = {}      # quotes taken during the day lie between two closes
    for s, d in dolt.items():
        r = one(L.get(d, []), close.get(d), wide, P["times"])
        if r: g = (P["sh"].get(s) or {}).get("g"); sh[s] = dict(o=[int(round(1000 * x)) for x in r[0]], g=round(r[1] if g is None else g + (r[1] - g) / 20, 1))
    if len(sh) < NEED * len(P["sh"]): raise RuntimeError(f"option prices for only {len(sh)} of the usual {len(P['sh'])} shares on {day}: nothing written")
    k = f"{day[:4]}Q{(int(day[5:7]) + 2) // 3}"; lev = dict(P["level"]); y, z = int(k[:4]), int(k[5]); nxt = f"{y + z // 4}Q{z % 4 + 1}"
    for x in (k, nxt):
        if x not in lev: lev[x] = lev[max(lev)]
    json.dump(dict(P, asof=day, level=lev, sh=sh), open(out, "w"), separators=(",", ":"), allow_nan=False); log(f"option prices of {day}: {len(q)} rows, {len(sh)} of {len(dolt)} shares, prices from {'the evening' if wide < .1 else 'the day itself'}, {os.path.getsize(out)} bytes, {time.time()-t0:.0f} s"); return sh


if __name__ == "__main__": make(*sys.argv[1:4], *(sys.argv[4:6]))
