"""Numbers for the class "Saudi short" on the Fable terminal: where past trades of a short rule stood on each evening, from the purchase to the sale.
Ten figures for each evening: the middles of ten equal groups of past trades (5, 15, ... 95 of 100), before costs, in percent. Only counts and summaries, no prices.
And the outcome of the tested ideas (rounds 146 to 150), read from the result files of these rounds.
RE_WORK=<work folder> python3 short_page.py      -> terminal/src/js/495-ssnumbers.js
python3 short_page.py tests                      only the outcomes of the tests anew; the evenings stay as they are in the file"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import saudi, strategies_short as SS
from engine import Book
import library as LB


def paths(B, X, s, start, a, b):
    """close against the purchase price on each evening of every finished trade bought between a and b."""
    _, _, rows, *_ = SS.run_rule(B, X, s, start); h = int(s["hold"]); W = []
    for i, j, act, d1, e, xo, xp, net, why, w in rows:
        if act != 1 or xo is None or not e or not (np.datetime64(a) <= B.dates.values[d1] <= np.datetime64(b)): continue
        W.append(np.r_[B.Cf[d1:d1 + h - 1, j] / e - 1, B.Cf[xo - 1, j] / e - 1, xp / e - 1][:h + 1] if h > 1 else np.r_[B.Cf[d1, j] / e - 1, xp / e - 1])
    return np.array(W)


def tests():
    """average result of one trade after 0.4% [practice 2013-19, 2020-26, since 2023] and how many [evenings or trades]; the free-share week: [years, cases, share, less the average share, of 100 fell];
    index: the shares that joined an index [2020-26, since 2023]: result after 0.4%, over the average share, trades, index days, on how many of them the average share fell, the biggest day's part of the profit, of 100 fell in the week after, of 100 leavers fell in the week before, and the path from ten sessions before the index day to ten after"""
    R = lambda f: json.load(open(os.path.join(HERE, "..", "research", f))); m, p = R("r147/exam147.json")["rule"], R("r147/practice147b.json"); a, b = p["2013-16"][0], p["2017-19"][0]; n = a[3] + b[3]; c, q = R("r149/exam149.json")["exam"], R("r149/rehearsal149.json")["practice as an exam"]["rule"]
    h, k = R("r148/exam148.json"), R("r148/practice148.json"); d = R("r146/exam146.json")["honest"]; far = [d[f"mix d 10 {w}"][2][3:5] for w in ("2020-26", "2023-26")]; s = R("r149/second149.json"); o = R("r149/practice149.json")["2010-12"]["the five sessions after"]
    week = [["2010–12", o["meetings"], round(100 * ((1 + o["net"] / 100) / .996 - 1), 1), round(o["over"], 1), 100 - o["won"]]] + [[lab] + [s[f"the five sessions after | {w}"][x] if x in ("trades", "fell") else round(s[f"the five sessions after | {w}"][x], 1) for x in ("trades", "raw", "over", "fell")] for lab, w in (("2013–19", "2013-19"), ("2020–26", "2020-26"), ("since 2023", "2023-26"))]
    e, z, u = R("r150/exam150.json"), R("r150/path150.json"), R("r150/facts150.json"); r = [e["exam"]["rule"], e["exam"]["rule since"]]; g = lambda lab, k: [u[lab][w][k] for w in ("2020-26", "2023-26")]; b4, af, lf = "joined, the five sessions before", "joined, the five sessions after", "left, the five sessions before"
    ix = dict(net=[x["net"] for x in r], over=[x["over"] for x in r], n=[x["trades"] for x in r], days=[x["days"] for x in r], fell=g(b4, "market_fell"), day=e["exam"]["biggest day's part of the profit"], after=g(af, "fell"), left=g(lf, "fell"), dumped=[e["part B"]["rule"]["net"], e["part B"]["rule since"]["net"]], start=z["from"], path=[z["added 2020-26"]["path"], z["added 2023-26"]["path"]])
    return dict(index=ix, money=[[round((a[2] * a[3] + b[2] * b[3]) / n, 2), m["0.4% 2020-26"]["average"], m["0.4% 2023-26"]["average"]], [n, m["0.4% 2020-26"]["evenings"], m["0.4% 2023-26"]["evenings"]]], crowd=[[q["net"], c["rule"]["net"], c["rule since"]["net"]], [q["meetings"], c["rule"]["meetings"], c["rule since"]["meetings"]]],
                hot=[[k["2013-16"]["less"], k["2017-19"]["less"]], h["2020-26"]["less"], h["2023-26"]["less"]], far=far, week=week)


def main():
    F = os.path.join(HERE, "terminal", "src", "js", "495-ssnumbers.js")
    if sys.argv[1:] == ["tests"]: s = open(F, encoding="utf-8").read(); i = s.index("life: ") + 6; return write(F, json.JSONDecoder().raw_decode(s[i:])[0])
    t0 = time.time(); BY, PB = saudi.load(); P = PB.P; XY = SS.extras(BY, P["C"], P["VAL"], P["elig"]); PL = LB.panel(start="2001-01-01", end="2012-12-31"); BL = Book(C=PL["C"], O=PL["O"], elig=PL["elig"], week="W-THU"); XL = SS.extras(BL, PL["C"], PL["VAL"], PL["elig"]); O = {}
    for s in SS.S_:
        A = np.concatenate([paths(BL, XL, s, "2004-01-01", "2004-01-01", "2012-12-31"), paths(BY, XY, s, "2013-01-01", "2013-01-01", "2026-12-31")]); A = A[np.isfinite(A).all(1)]; q = 100 * np.quantile(A, np.arange(.05, 1, .1), axis=0).T
        O[s["key"]] = dict(n=len(A), hold=int(s["hold"]), q=np.round(q, 1).tolist(), low=np.round(100 * A.min(0), 0).tolist(), up=np.round(100 * (A > 0).mean(0)).astype(int).tolist()); print(s["key"], len(A), "trades; last evening before the sale", O[s["key"]]["q"][-2], "| sale", O[s["key"]]["q"][-1], "| up", O[s["key"]]["up"], "| lowest", O[s["key"]]["low"][-1])
    write(F, O); print(f"{time.time()-t0:.0f} s")


def write(F, O):
    js = ("/* ---------- numbers of the Saudi short class: made by fable/short_page.py, never by hand. SN.life[rule] = {n trades, hold, q: for each evening ten typical results in %, before costs; the last line is the sale at the open, low, up}. SN.tests: the outcomes of rounds 146 to 150 ---------- */\n"
          f"const SN = {{ life: {json.dumps(O, separators=(',', ':'))},\n  tests: {json.dumps(tests(), separators=(',', ':'), ensure_ascii=False)} }};\n")
    open(F, "w", encoding="utf-8").write(js); print(len(js), "bytes")


if __name__ == "__main__": main()
