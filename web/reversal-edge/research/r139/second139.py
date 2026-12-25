"""Round 139 worked out a second time, written separately: plain lists and dictionaries, own light, own reading of the quotes, no code of insure139.py, exam138.py or fear138.py.
R138_OPEN=1 python3 second139.py index      T1: the PUT index held while the light is on, 2006-07-17 to 2012 and 2013-19
R138_OPEN=1 python3 second139.py rounds     the rule and T3 on the real quotes: what a round brought for each 100 set aside"""
import json, os, sys, csv, gzip, glob, math, bisect, statistics as st, datetime as dt
from concurrent.futures import ProcessPoolExecutor
TOP = os.path.dirname(os.environ["RE_WORK"].rstrip("/")); RAW = TOP + "/r138/raw/"; DOLT = TOP + "/r137/dolt/"; D8 = dt.date.fromisoformat
def closes(s): return {r[0]: r[4] for r in json.load(open(RAW + s + ".json"))["rows"] if r[4] is not None}


def light():
    v, w, sp = closes("_VIX"), closes("_VIX3M"), closes("_GSPC"); seen, on, o = [], False, {}
    for d in sorted(sp):
        x, y = v.get(d), w.get(d)
        if x is not None and y is not None and len(seen) >= 250:
            m = st.median(seen)                              # the middle of all evenings before this one
            if on: on = not (x / y >= 1 or x < .85 * m)
            else: on = x / y < .95 and x > m
        o[d] = on
        if x is not None: bisect.insort(seen, x)
    return o


def growth(p, a, b): k = [d for d in sorted(p) if a <= d <= b]; q = [d for d in sorted(p) if d < a][-1:] + k; r = [p[y] / p[x] for x, y in zip(q, q[1:])]; g = math.prod(r); top = lev = 1.; fall = 0.; return g, r, k


def index():
    L, P, B = light(), closes("_PUT"), closes("_IRX"); days = [d for d in sorted(closes("_GSPC")) if "2006-07-17" <= d <= "2019-12-31"]; bd = sorted(B); last = None; e = 1.; path = []; held = 0; want = prev = None; pp = None
    for d in days:
        p = P.get(d, pp)
        if prev is not None:
            rate = max(B[bd[bisect.bisect_left(bd, d) - 1]] - .25, 0) / 100 * (D8(d) - D8(prev)).days / 365; e *= (p / pp) if held else 1 + rate
            if want != held: e *= 1 - .002; held = want                                     # decided last evening, done at this close, 0.4% in and out
        path.append((d, e)); want = int(L[d]); prev, pp = d, p
    for a, b in (("2006-07-17", "2012-12-31"), ("2013-01-01", "2019-12-31")):
        i = [k for k, (d, _) in enumerate(path) if a <= d <= b]; E = [path[max(i[0] - 1, 0)][1]] + [path[k][1] for k in i]; top, fall = E[0], 0.
        for x in E: top = max(top, x); fall = max(fall, 1 - x / top)
        print(f"{a[:4]}-{b[:4]}: growth a year {100 * ((E[-1] / E[0]) ** (252 / len(i)) - 1):+.2f}, worst fall {100 * fall:.1f}, light on {sum(L[path[k][0]] for k in i)} of {len(i)} evenings")


def book(stamp):
    """the puts and calls of SPY, DIA, MDY of one stamp: {fund: {end: {strike: [bid, ask of the put, bid, ask of the call]}}}"""
    o = {}
    with gzip.open(DOLT + stamp + ".csv.gz", "rt") as f:
        for r in csv.reader(f):
            if r[1] in ("SPY", "DIA", "MDY") and r[5] and r[6] and float(r[6]) > 0 and float(r[6]) >= float(r[5]): o.setdefault(r[1], {}).setdefault(r[2], {}).setdefault(float(r[3]), [0, 0, 0, 0])[slice(0, 2) if r[4][0] == "P" else slice(2, 4)] = [float(r[5]), float(r[6])]
    return stamp, o


def price(b, day):
    """what a call less a put says the fund costs: end nearest 30 days (7 to 75), smallest gap."""
    best = None
    for end, S in b.items():
        n = (D8(end) - D8(day)).days
        if 7 <= n <= 75:
            for k, (pb, pa, cb, ca) in S.items():
                if pb > 0 and cb > 0: c, p = (cb + ca) / 2, (pb + pa) / 2; q = (abs(n - 30), abs(c - p) / k); best = min(best, (q, end, k + c - p)) if best else (q, end, k + c - p)
    return best[2] if best else None


def rounds():
    info = json.load(open(TOP + "/r137/days.json")); ev = {}
    for s in sorted(info):
        d = info[s]["day"]
        if d not in ev: ev[d] = s                                                            # first stamp of a session
    B = dict(ProcessPoolExecutor(4).map(book, list(ev.values()), chunksize=20)); S = sorted(ev); L = light(); C = {f: closes(f) for f in ("SPY", "DIA", "MDY")}; O = {}
    for shift, name in ((0, "the rule"), (7, "the other weeks")):
        block = {}
        for d in S: block[((D8(d) - dt.date(2019, 1, 7)).days - shift) // 14] = d
        R = []
        for d in sorted(block.values()):
            j = S.index(d) + 1
            if d < "2020-01-01" or not L.get(d) or j >= len(S) or (D8(S[j]) - D8(d)).days > 8: continue
            got = []
            for f in ("SPY", "DIA", "MDY"):
                b, z = B[ev[d]].get(f), B[ev[S[j]]].get(f)
                if not b or not z: continue
                p = price(b, d); best = None
                if p is None: continue
                for end in sorted(b, key=lambda e: (abs((D8(e) - D8(d)).days - 30), (D8(e) - D8(d)).days)):
                    if 20 <= (D8(end) - D8(d)).days <= 45:
                        k = [x for x, v in b[end].items() if v[0] > 0 and .93 * p - 1e-9 <= x <= .97 * p + 1e-9]
                        if k: best = (end, min(sorted(k), key=lambda x: round(abs(x / p - .95), 6))); break
                if not best: continue
                sold = None
                for end in sorted(z, key=lambda e: (abs((D8(e) - D8(best[0])).days), -D8(e).toordinal())):
                    if abs((D8(end) - D8(best[0])).days) <= 7:
                        k = [x for x, v in z[end].items() if v[0] > 0 and abs(x / best[1] - 1) <= .03 + 1e-9]
                        if k: x = min(sorted(k), key=lambda y: round(abs(y - best[1]), 6)); sold = (end, x, z[end][x][0]); break
                if not sold or sold[2] <= .0065: continue
                last = [x for x in sorted(C[f]) if x <= sold[0]]
                if sold[0] > max(C[f]): continue
                got.append(100 * (sold[2] - .0065 - max(0., sold[1] - C[f][last[-1]])) / sold[1])
            if got: R.append((d, st.mean(got), len(got)))
        for a in ("2020-01-01", "2023-01-01"): x = [r for d, r, _ in R if d >= a]; print(f"{name:16s} from {a[:4]}: {len(x)} rounds, {sum(n for d, _, n in R if d >= a)} puts, {st.mean(x):+.3f} for each 100 set aside, plain t {st.mean(x) / st.stdev(x) * math.sqrt(len(x)):.1f}, worst {min(x):.1f}")


if __name__ == "__main__": assert os.environ.get("R138_OPEN") == "1"; dict(index=index, rounds=rounds)[sys.argv[1]]()
