"""Round 138: strategy A worked out a second time, written separately (plain lists, own least squares, no code of fear138.py or exam138.py).
python3 second138.py 2012-01-03 2019-12-31       practice years, fund at half of the old full-size SVXY until 27 February 2018 (its own small share), to compare with the rehearsal
R138_OPEN=1 python3 second138.py 2020-01-01 2026-12-31"""
import json, math, os, sys, datetime as dt, bisect, statistics
RAW = os.path.dirname(os.environ["RE_WORK"].rstrip("/")) + "/r138/raw/"; A, B = sys.argv[1:3]; assert B <= "2019-12-31" or os.environ.get("R138_OPEN") == "1"


def rows(s): d = {}; [d.__setitem__(r[0], r) for r in json.load(open(RAW + s + ".json"))["rows"] if r[4] is not None and r[0] <= B]; return dict(sorted(d.items()))


sp, vix, v3, irx, fu = (rows(s) for s in ("_GSPC", "_VIX", "_VIX3M", "_IRX", "SVXY")); day = [d for d in sp if d >= "1950-01-01"]; c = [sp[d][4] for d in day]; r2 = [None] + [math.log(b / a) ** 2 for a, b in zip(c, c[1:])]; cum = [0., 0.]
for x in r2[1:]: cum.append(cum[-1] + x)                                  # cum[i + 1] = sum of r2[1..i]
mean = lambda i, n: max((cum[i + 1] - cum[i + 1 - n]) / n, 1e-8)
X = {i: [1.] + [math.log(mean(i, n)) for n in (5, 21, 63, 126, 252)] for i in range(252, len(day))}; Y = {i: math.log(mean(i + 21, 21)) for i in X if i + 21 < len(day)}


def solve(M, v):
    n = len(v); M = [r[:] + [v[k]] for k, r in enumerate(M)]
    for k in range(n):
        p = max(range(k, n), key=lambda q: abs(M[q][k])); M[k], M[p] = M[p], M[k]
        for q in range(n):
            if q != k: f = M[q][k] / M[k][k]; M[q] = [a - f * b for a, b in zip(M[q], M[k])]
    return [M[k][n] / M[k][k] for k in range(n)]


F = {}; XX = [[0.] * 6 for _ in range(6)]; XY = [0.] * 6; YY = 0.; m = 0; done = 252
for yr in range(1960, int(B[:4]) + 1):
    first = bisect.bisect_left(day, f"{yr}-01-01")
    for i in range(done, first - 21):
        x, y = X[i], Y[i]; m += 1; YY += y * y
        for a in range(6): XY[a] += x[a] * y; XX[a] = [q + x[a] * z for q, z in zip(XX[a], x)]
    done = first - 21; b = solve(XX, XY); sse = YY - 2 * sum(p * q for p, q in zip(b, XY)) + sum(b[a] * b[z] * XX[a][z] for a in range(6) for z in range(6)); ybar = 0.; var = sse / m          # the line has a constant, so the mean error is 0
    for i in range(first, bisect.bisect_left(day, f"{yr + 1}-01-01")): F[day[i]] = 100 * math.sqrt(252 * math.exp(sum(p * q for p, q in zip(b, X[i])) + var / 2))
on, want, seen = False, {}, []
for d in day:
    v = vix.get(d); mid = statistics.median(seen) if len(seen) >= 250 else None; q = v3.get(d)
    if v is None or q is None or d not in F or mid is None: on = False if v is None or q is None else on; want[d] = 0
    else:
        t, u = v[4] / q[4], v[4] / mid
        if on and (t >= 1 or u < .85): on = False
        elif not on and t < .95 and u > 1: on = True
        want[d] = int(on)
    if v is not None: bisect.insort(seen, v[4])
D = [d for d in fu if d >= A and d <= B]; prev = max(d for d in fu if d < A); D = [prev] + D; days_ = lambda a, b: (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days; ir = sorted(irx)
def bill(a, b): k = [x for x in (ir[bisect.bisect_right(ir, a) - 1],)][0]; return max(irx[k][4] - .25, 0) / 100 * days_(a, b) / 365
cash, n, pend, last, path = 1., 0., None, None, []
for j, d in enumerate(D):
    full = d < "2018-02-28"; o, cl = fu[d][1], fu[d][4]
    if j: cash *= 1 + bill(D[j - 1], d)
    if pend is not None: cash -= (pend - n) * o + abs(pend - n) * o * .002; n = pend; pend = None
    e = cash + n * cl; path.append((d, e)); w = .2 * want.get(d, 0) * (.5 if full and d < "2018-02-27" else 1.); h = n * cl / e
    if w == 0 and n: pend = 0.
    elif w and (not n or abs(w - h) >= .25 * w): pend = w * e / cl
E = [e for _, e in path]; y = (len(E) - 1) / 252; top, fall = 0, 0
for e in E: top = max(top, e); fall = max(fall, 1 - e / top)
R = [b / a - 1 for a, b in zip(E, E[1:])]; print(f"{A} to {B}: growth a year {100 * ((E[-1] / E[0]) ** (1 / y) - 1):+.3f}, worst fall {100 * fall:.2f}, worst evening {100 * min(R):.2f}, evenings wanted {sum(want[d] for d in D if d in want)} of {len(D)}, forecast on the last evening {F[max(F)]:.3f}, middle of the VIX {statistics.median(seen):.2f}")
