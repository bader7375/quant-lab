"""Checks usiv.py on made-up option prices whose swing is known (no download, no real price).
python3 test_usiv.py        ->  one line a check, and ALL THE SAME or what differs"""
import json, math, os, random, tempfile, contextlib, io, usiv as U
N = lambda x: .5 * math.erfc(-x / math.sqrt(2)); BAD = 0; random.seed(5); T = [5, 7, 10, 15, 21, 30, 42]; DAY = "2027-04-06"; DAYS = [10, 24, 38, 66]


def say(ok, what):
    global BAD; BAD += not ok; print("ok " if ok else "NO ", what)


def price(F, K, v, d, r, put):
    s = v * math.sqrt(d / 365); a = math.log(F / K) / s + s / 2; df = math.exp(-r * d / 365); return df * (K * N(s - a) - F * N(-a) if put else F * N(a) - K * N(a - s))


def table(shares, r, f):
    """shares: name -> (price, swing for each end date)"""
    from datetime import date, timedelta
    with open(f, "w") as g:
        for s, (S, V) in shares.items():
            for d, v in zip(DAYS, V):
                e = date.fromisoformat(DAY) + timedelta(days=d); F = S * math.exp(r * d / 365)
                for k in range(-14, 15):
                    K = round(S * math.exp(k * v * math.sqrt(d / 365) / 4), 2)
                    for put in (0, 1):
                        m = price(F, K, v, d, r, put)
                        if m > .02: w = min(.04 * m, .4); g.write(f"{DAY},{s},{e},{K},{'Put' if put else 'Call'},{m - w / 2:.6f},{m + w / 2:.6f},,\n")


def want(V, h):
    H = round(h * 7 / 5); lo, hi = [i for i, d in enumerate(DAYS) if d <= H], [i for i, d in enumerate(DAYS) if d >= H]; w = [v * v * d / 365 for v, d in zip(V, DAYS)]
    if lo and hi: a, b = lo[-1], hi[0]; tv = w[a] if a == b else w[a] + (w[b] - w[a]) * (H - DAYS[a]) / (DAYS[b] - DAYS[a])
    else: a = (lo or hi)[-1 if lo else 0]; tv = w[a] * H / DAYS[a]
    return round(1000 * .5 * math.log(tv / H * 365 / 252))


with tempfile.TemporaryDirectory() as D:
    f = lambda x: os.path.join(D, x); r = .04; X = {f"M{i:02d}": (random.uniform(8, 400), [random.uniform(.15, 1.4) * q for q in (1.1, 1.05, 1, .97)]) for i in range(20)}; X["M20.B"] = (55., [.4, .35, .33, .3]); X["M21"] = (90., [.5] * 4); table(X, r, f("day.csv"))
    scan = [dict(sym=s.replace(".", "-"), c=S) for s, (S, _) in X.items()]; scan[-1]["c"] = 45.; scan.append(dict(sym="M22", c=30.)); json.dump(dict(asof=DAY, scan=scan), open(f("us.json"), "w"))          # M21: half the price of its options, like after a share split; M22: no options
    old = dict(v=1, asof="2027-03-30", source="x", times=T, share=.5, level={"2026Q4": [-.05] * 7, "2027Q1": [-.02] * 7}, T={"5": [[1]]}, sh={s.replace(".", "-"): dict(o=[0] * 7, g=20.) for s in X}); json.dump(old, open(f("old.json"), "w"))
    with contextlib.redirect_stdout(io.StringIO()): U.make(f("old.json"), f("us.json"), f("new.json"), DAY, f("day.csv"), r)
    n = json.load(open(f("new.json"))); off = [abs(a - b) for s, (S, V) in X.items() if s != "M21" for a, b in zip(n["sh"][s.replace(".", "-")]["o"], [want(V, h) for h in T])]; say(max(off) <= 3, f"the swing of 21 shares until 7 times comes back from their option prices: largest difference {max(off)} thousandths"); say(sum(off) / len(off) < .6, f"on average {sum(off) / len(off):.2f} thousandths")
    say("M21" not in n["sh"], "a share whose price does not fit its options is left out"); say("M22" not in n["sh"], "a share without options is left out"); say(n["asof"] == DAY and n["T"] == old["T"] and n["share"] == .5, "the frozen parts stay, only the evening moves on"); say(n["level"]["2027Q2"] == n["level"]["2027Q1"] == [-.02] * 7 and n["level"]["2027Q3"] == [-.02] * 7, "a new quarter keeps the last surcharge")
    g = n["sh"]["M03"]["g"]; say(18.9 < g < 20, f"the usual gap moves a twentieth of the way a day (20 -> {g})")
    with contextlib.redirect_stdout(io.StringIO()): z = U.make(f("new.json"), f("us.json"), f("x.json"), DAY)
    say(z is None and not os.path.exists(f("x.json")), "the same evening again: nothing is asked and nothing is written")
    few = {s: X[s] for s in list(X)[:9]}; table(few, r, f("few.csv"))
    try: U.make(f("old.json"), f("us.json"), f("y.json"), DAY, f("few.csv"), r); say(False, "too few shares: must stop")
    except RuntimeError as e: say(not os.path.exists(f("y.json")), f"too few shares: nothing is written ({e})")
print("ALL THE SAME" if not BAD else f"{BAD} DIFFER"); raise SystemExit(bool(BAD))
