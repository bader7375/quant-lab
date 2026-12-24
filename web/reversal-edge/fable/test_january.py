"""Checks for the January rebound's list and paper book (no network; about 10 seconds): python3 test_january.py            with the research folder there (RE_WORK set): python3 test_january.py replay
Made-up funds. What must never happen: funds chosen with a later price, funds chosen again after the start, a said day rewritten, money made or lost by a payout, a wrong window."""
import os, sys, json, copy, tempfile, numpy as np, pandas as pd
REPLAY = "replay" in sys.argv; T0 = tempfile.mkdtemp(); os.environ["RE_WORK"] = os.environ["RE_WORK"] if REPLAY else os.path.join(T0, "work"); H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); n = 0
import january as J
Q, T, L = J.Q, J.T, J.L


def ok(c, what):
    global n; n += 1
    if not c: raise SystemExit(f"FAILED: {what}")


# the window: checked by hand against the calendar of the New York exchange
ok(J.window(2026) == dict(year=2026, signal="2026-12-24", buy="2026-12-28", sell="2027-02-01"), "this winter's window"); ok(J.window(2027) == dict(year=2027, signal="2027-12-27", buy="2027-12-28", sell="2028-02-01"), "next winter's window")
ok(J.current("2027-02-01")["year"] == 2026 and J.current("2027-02-02")["year"] == 2027 and J.current("2026-12-25")["year"] == 2026, "the window that counts today")
try: J.window(2028); ok(False, "a year without a calendar must stop")
except SystemExit as e: ok("holidays" in str(e), "a year without a calendar must stop")

if REPLAY:                                                          # the real past, day by day: the same funds and the same result as the exam
    Q.here(Q.RESEARCH); Q.funds(); proof = json.load(open(J.PROOF)); D = T.Data(); F2 = J.series(D); spy = D.Z["spy"].ffill().values
    for y in range(2005, 2026):
        i = [k for k in range(12, len(D.ends) - 1) if D.m[D.ends[k]].year == y and D.m[D.ends[k]].month == 12][0]; w = dict(year=y, signal=str(D.d[D.ends[i] - 4].date()), buy=str(D.d[D.ends[i] - 3].date()), sell=str(D.d[D.ends[i + 1] + 1].date())); Q.tonight = lambda Z: 10 ** 9; doc = {}
        full = D.d; stops = [D.ends[i] - 3, D.ends[i] + 5, D.ends[i] + 6, D.ends[i + 1], D.ends[i + 1] + 1]
        for e in stops:                                             # five visits, each knows only the prices up to its own day
            D.d = full[:e + 1]; doc["paper"] = J.paper(D, w, doc, F2 if y > 2010 else {}, spy)
        D.d = full; p = doc["paper"]; t = [q for q in proof["turns"] if q["y"] == y][0]; ok(p["done"] and len(p["funds"]) == t["n"], f"{y}: the same number of funds, finished"); ok(abs(p["eq"][-1][1] - 1 - t["net"]) < 2e-5, f"{y}: {p['eq'][-1][1]-1:.5f} against {t['net']}"); ok(t["two"] is None or y == 2010 or abs(p["eq"][-1][2] - 1 - t["two"]) < 2e-5, f"{y}: the two funds {p['eq'][-1][2]} {t['two']}"); ok(len(p["eq"]) == D.ends[i + 1] + 1 - (D.ends[i] - 3) + 1 and len({q[0] for q in p["eq"]}) == len(p["eq"]), "every session once")
    print(f"{n} checks passed: all 21 winters followed in five visits each give the exam's result"); sys.exit()

rng = np.random.default_rng(9); ix = pd.DatetimeIndex([d for d in pd.bdate_range("2024-06-03", "2027-02-05") if str(d.date()) not in J.SHUT]); K = len(ix); syms = [s for s, v in Q.funds().items() if v[1] in ("bond", "muni", "preferred")][:60] + [s for s, v in Q.funds().items() if v[1] == "equity"][:8]; F = {}
for k, s in enumerate(syms):
    w = 12 * np.exp(np.cumsum(rng.normal(-.0002, .002, K))); g = np.zeros(K)
    for t in range(1, K): g[t] = .97 * g[t - 1] + rng.normal(0, .005)
    y = np.zeros(K); y[rng.integers(5, 20)::21] = .005; w = w * np.cumprod(1 - y); F[s] = (pd.Series(w * (.93 + g), ix), pd.Series(w, ix), pd.Series(y, ix))


def write(end, worth_end=None, twist=0.):
    f = os.path.join(T0, "x"); Q.here(f); C = os.path.join(f, "r114", "cef"); out = {"price": os.path.join(C, "price"), "worth": os.path.join(C, "worth"), "etf": os.path.join(f, "r113", "funds", "etf"), "fof": os.path.join(f, "r114", "fof")}
    for d in out.values(): os.makedirs(d, exist_ok=True); [os.remove(os.path.join(d, x)) for x in os.listdir(d)]
    def put(d, s, c, y=None): k = (1 - y)[::-1].cumprod()[::-1].shift(-1).fillna(1) if y is not None else 1.; pd.DataFrame(dict(open=c * 1.001, high=c * 1.004, low=c * .996, close=c, adjclose=c * k, volume=3e5)).rename_axis("date").to_csv(os.path.join(d, s + ".csv"))
    for s, (p, w, y) in F.items(): e = pd.Timestamp(end); q = p.loc[:e].copy(); q.iloc[-1] *= 1 + twist; put(out["price"], s, q, y.loc[:e]); put(out["worth"], f"X{s}X", w.loc[:pd.Timestamp(worth_end or end)])
    for s, d in (("SPY", "etf"), ("PCEF", "fof"), ("XMPT", "fof")): put(out[d], s, pd.Series(100 + np.arange(K) * .01, ix).loc[:end])


write("2026-12-24", "2026-12-23"); early = J.build({}, "2026-12-25"); ok(early["asof"] == "2026-12-23" and early["priced"] == "2026-12-24" and not early["final"] and not early["started"] and early["paper"] is None, "before the worths of the evening are in, the list says so"); ok(len(early["picks"]) == 40 and all(p[8] < 0 and p[2] in "bmp" for p in early["picks"]), "40 income funds, all below last New Year's price")
write("2026-12-24"); z = J.build({}, "2026-12-25"); ok(z["final"] and z["asof"] == "2026-12-24" == z["win"]["signal"], "with them it is final"); D = T.Data(); zz = [D.z[-1][list(D.names).index(p[0])] for p in z["picks"]]; ok(zz == sorted(zz), "the furthest below its usual gap first")
write("2027-01-08"); late = J.build({}, "2027-01-08"); ok([p[0] for p in late["picks"]] == [p[0] for p in z["picks"]], "a later look back gives the same funds: nothing after the evening is used")

J.START = 2026; write("2026-12-24"); doc = J.build({}, "2026-12-25"); ok(doc["paper"]["eq"] == [] and doc["started"], "started: waits for the first open"); days = [str(d.date()) for d in ix if "2026-12-28" <= str(d.date()) <= "2027-02-01"]; said = []
for e in (days[0], days[1], days[4], days[5], days[-2], days[-1], "2027-02-03"):
    write(e, twist=.03 if e == days[4] else 0.); new = J.build(copy.deepcopy(doc), e); ok(new["paper"]["funds"] == doc["paper"]["funds"], "never chosen again"); ok(new["paper"]["eq"][:len(said)] == said, "a said day is never rewritten"); said = new["paper"]["eq"]; doc = new
ok(doc["paper"]["done"] and [q[0] for q in said] == days, "every session once, finished on the selling day"); write("2027-02-03"); D = T.Data(); at = {s: j for j, s in enumerate(D.names)}; a, b = (int(D.d.searchsorted(pd.Timestamp(x))) for x in (days[0], days[-1])); r = np.mean([D.O[b, at[s]] / D.O[a, at[s]] for s in doc["paper"]["funds"]]) * .998 / 1.002
J.START = 2026; one = J.build({}, "2027-02-01"); ok(abs(one["paper"]["eq"][-1][1] - r) < 2e-6, "in one go: next open to next open, payouts in, costs off")
c = F[doc["paper"]["funds"][0]]; k = [c[0].loc[days[-1]] * 1.001 / (c[0].loc[days[0]] * 1.001) * np.prod(1 / (1 - c[2].loc[days[1]:days[-1]]))]; ok(abs(dict(one["paper"]["rows"])[doc["paper"]["funds"][0]] - (k[0] * .998 / 1.002 - 1)) < 1e-4, "one fund by hand: price change times payouts, less costs"); J.words(one); json.dumps(one, allow_nan=False); print(f"{n} checks passed")
