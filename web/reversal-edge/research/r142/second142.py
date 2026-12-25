"""Round 142 checked a second time with separate, plain code straight from the raw quote files: the three arms, 30 days, wings at 1.5 swings. Only the forecast swing (checked in round 137) and the closes are taken over.
R142_OPEN=1 python3 second142.py"""
import gzip, json, math, os, pickle, statistics as st, datetime as dt, pandas as pd
from concurrent.futures import ProcessPoolExecutor
TOP = os.path.dirname(os.environ["RE_WORK"].rstrip("/")); D8 = dt.date.fromisoformat; F = .0065


def chain(stamp, want):
    """{symbol: {end: {strike: [call bid, call ask, put bid, put ask]}}}"""
    o = {}
    with gzip.open(f"{TOP}/r137/dolt/{stamp}.csv.gz", "rt") as f:
        for l in f:
            r = l.split(",")
            if r[1] not in want or not r[5] or not r[6]: continue
            b, a = float(r[5]), float(r[6])
            if a <= 0 or a < b: continue
            x = o.setdefault(r[1], {}).setdefault(r[2], {}).setdefault(float(r[3]), [None] * 4); i = 0 if r[4][0] == "C" else 2
            if x[i] is None: x[i], x[i + 1] = b, a
    return o


def spot(ch, day):
    """the price that calls and puts point to: end date nearest 30 days, strike where both cost nearly the same."""
    best = None
    for e, ks in ch.items():
        n = (D8(e) - D8(day)).days
        if not 7 <= n <= 75: continue
        for k, (cb, ca, pb, pa) in ks.items():
            if None in (cb, ca, pb, pa) or cb <= 0 or pb <= 0: continue
            c, p = (cb + ca) / 2, (pb + pa) / 2; z = (abs(n - 30), abs(c - p) / k)
            if best is None or z < best[0]: best = (z, k + c - p)
    return best and best[1]


def near(ks, S):
    c = []
    for k, (cb, ca, pb, pa) in ks.items():
        if None in (cb, ca, pb, pa) or cb < .1 or pb < .1 or (ca - cb) / ((ca + cb) / 2) > .3 or (pa - pb) / ((pa + pb) / 2) > .3 or abs(k / S - 1) > .025 + 1e-9: continue
        c.append((round(abs(k / S - 1), 6), k, cb, ca, pb, pa))
    return min(c)[1:] if c else None


def far(ks, S, sw, put):
    c = []
    for k, q in ks.items():
        z = math.log(k / S) / sw * (-1 if put else 1); a = q[3] if put else q[1]
        if a and 1 - 1e-9 <= z <= 2 + 1e-9: c.append((round(abs(z - 1.5), 6), k, a))
    return min(c, key=lambda x: (x[0], x[1]))[1:] if c else None


def rnd(a):
    day, s0, d1, s1, noon0, noon1, rows, raw0, raw1, last = a; want = {r[1] for r in rows} | {"SPY"}; A, B = chain(s0, want), chain(s1, want); L = []
    for name, sym, exp, sw, days, busy in rows:
        S = spot(A.get(sym, {}), day) if noon0 else raw0.get(sym)
        if not S or exp not in A.get(sym, {}): continue
        m = near(A[sym][exp], S)
        if m: L.append([(m[1] + m[2] + m[3] + m[4]) / 2 / S / sw, name, sym, exp, sw, days, busy])
    L.sort(); n = len(L); low, high, big = [], [], []; clow, cbig = [], []
    for i, (R, name, sym, exp, sw, days, busy) in enumerate(L):
        p = (i + .5) / n
        if not (p < .2 or p > .8 or busy <= 30): continue
        S = spot(B.get(sym, {}), d1) if noon1 else raw1.get(sym); E = [e for e in B.get(sym, {}) if abs((D8(e) - D8(exp)).days) <= 7 and (D8(e) - D8(d1)).days >= 5]
        if not S or sym not in raw1 or not E: continue
        e = exp if exp in E else min(E, key=lambda y: (abs((D8(y) - D8(exp)).days), y)); m = near(B[sym][e], S)
        if m is None or (name, e) not in last: continue
        k, cb, ca, pb, pa = m; end = raw1[sym] * last[name, e]; T = (D8(e) - D8(d1)).days; s = sw * math.sqrt(T / days); U = S * s / 100; pay = abs(end - k); buy = (pay - ca - pa - F * (3 if pay > 0 else 2)) / U
        if p < .2: low.append(buy); clow.append((ca + pa) / U)
        if busy <= 30: big.append(buy); cbig.append((ca + pa) / U)
        if p > .8:
            wp, wc = far(B[sym][e], S, s, True), far(B[sym][e], S, s, False)
            if wp and wc: back = max(wp[0] - end, 0) + max(end - wc[0], 0); high.append((cb + pb - pay - F * (3 if pay > 0 else 2) - wp[1] - wc[1] - F * (3 if back > 0 else 2) + back) / U)
    spy = None; S0, S1 = (spot(A.get("SPY", {}), day) if noon0 else raw0.get("SPY")), (spot(B.get("SPY", {}), d1) if noon1 else raw1.get("SPY")); E = [e for e in A.get("SPY", {}) if 20 <= (D8(e) - D8(day)).days <= 45]
    if S0 and S1 and E:
        x = min(E, key=lambda y: (abs((D8(y) - D8(day)).days - 30), y)); E1 = [y for y in B.get("SPY", {}) if abs((D8(y) - D8(x)).days) <= 7]
        if near(A["SPY"][x], S0) and E1:
            e = min(E1, key=lambda y: (abs((D8(y) - D8(x)).days), y)); m = near(B["SPY"][e], S1)
            if m and ("SPY", e) in last:
                k, cb, ca, pb, pa = m; end = raw1["SPY"] * last["SPY", e]; s = (cb + ca + pb + pa) / 2 / S1 / .8; wp, wc = far(B["SPY"][e], S1, s, True), far(B["SPY"][e], S1, s, False); pay = abs(end - k)
                if wp and wc: back = max(wp[0] - end, 0) + max(end - wc[0], 0); spy = (cb + pb - pay - F * (3 if pay > 0 else 2) - wp[1] - wc[1] - F * (3 if back > 0 else 2) + back) / (cb + pb)
    m = lambda x: st.mean(x) if x else None; return day, m(low), m(high), m(big), m(clow), m(cbig), spy


if __name__ == "__main__":
    import sys; HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", "../r136", "../r137")]
    c = pickle.load(open(f"{TOP}/r137/cases.pkl", "rb")); d = c["d"]; d = d[d.day >= "2020"]; info = json.load(open(f"{TOP}/r137/days.json")); raw = pickle.load(open(f"{TOP}/r137/raw.pkl", "rb"))["close"]; px = pickle.load(open(f"{TOP}/r137/px.pkl", "rb"))["px"]; z = pickle.load(open(f"{TOP}/r137/facts.pkl", "rb")); D = {str(x)[:10]: i for i, x in enumerate(z["dates"])}; rank = {(int(t), z["names"][j]): int(b) for t, j, b in zip(z["ti"], z["si"], z["busy"]) if b <= 200}; J = []
    noon = lambda s: info[s]["err"] > .0065 and min(x[1] for x in info[s]["others"]) < 2 * info[s]["err"]; dead = {"+SIVB", "+SBNY", "+FRC"}
    for r in c["rounds"]:
        if r[1] < "2020" or not r[2] or (D8(r[2][0][1]) - D8(r[1])).days > 8: continue
        g = d[(d.day == r[1]) & d.set.isin(["main", "7%", "15%"])]; seen = {}
        for w in ("main", "7%", "15%"):
            for p in (True, False):
                for a in g[(g.set == w) & (g.put == p)][["name", "sym", "exp", "sw", "days"]].itertuples(index=False): seen.setdefault(a[0], (a[0], a[1], a[2], a[3], a[4], rank.get((D[r[1]], a[0]), 999)))
        rows = list(seen.values()); d1 = r[2][0][1]; get = lambda day: {s: float(v) for s, v in raw.loc[day].items() if v == v} if day in raw.index else {}; r0, r1 = get(r[1]), get(d1); last = {}; t1 = D[d1]
        days_ = pd.date_range(d1, periods=61); stop = px.index[-1]
        for name in {x[0] for x in rows} | {"SPY"}:                            # the close of the last session up to each calendar day, for each 1 of the close of d1
            P = (raw["SPY"] if name == "SPY" else px[name])[days_[0]:days_[-1]]
            if not len(P) or P.iloc[0] != P.iloc[0]: continue
            v = P.ffill().reindex(days_, method="ffill").values / P.iloc[0]; w = P.isna().reindex(days_, method="ffill").values
            for q, e in enumerate(days_):
                if e > stop: break
                last[name, str(e)[:10]] = 0. if name in dead and w[q] else float(v[q])
        J.append((r[1], r[0], d1, r[2][0][0], noon(r[0]), noon(r[2][0][0]), rows, {k: v for k, v in r0.items() if k in {x[1] for x in rows} | {"SPY"}}, {k: v for k, v in r1.items() if k in {x[1] for x in rows} | {"SPY"}}, last))
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(rnd, J, chunksize=2))
    for w, a in (("2020-26", "2020"), ("2023-26", "2023")):
        q = [x for x in R if x[0] >= a]; A = [x[1] + x[2] for x in q if None not in x[1:3]]; B = [x[3] + x[5] * x[6] for x in q if None not in (x[3], x[5], x[6])]; C = [x[1] + x[4] * x[6] for x in q if None not in (x[1], x[4], x[6])]; print(w, "A", round(st.mean(A), 2), len(A), "| B", round(st.mean(B), 2), len(B), "| C", round(st.mean(C), 2), len(C), "| bought cheapest", round(st.mean(x[1] for x in q if x[1] is not None), 2), "sold dearest", round(st.mean(x[2] for x in q if x[2] is not None), 2))
