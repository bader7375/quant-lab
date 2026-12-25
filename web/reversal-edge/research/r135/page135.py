"""Round 135: writes the numbers the US side of the map shows straight from the result files of rounds 131 to 135, so the screen cannot say anything the research did not.
python3 page135.py      -> fable/terminal/src/js/46-usnumbers.js"""
import os, json
H = os.path.dirname(os.path.abspath(__file__)); J = lambda f: json.load(open(os.path.join(H, "..", f))); r1 = lambda x: round(float(x), 1) + 0.
C = J("r135/partc135.json"); B = C["busy"]; ERAS = ["2005-12", "2013-19", "2020-26", "2023-26", "2005-26"]; K = ("n", "won", "mean", "average", "better", "t", "worst_tenth", "lost10", "held"); row = lambda v: [v[k] for k in K]
assert all(C["lines"].values()) and len(C["lines"]) == 4                                  # the four lines of PREREG.md, part C: without them nothing is painted
rec = {"all": {e: row(B[e]) for e in ERAS}, "calm": {e: row(B["calm"][e]) for e in ERAS}, "bad": {e: row(B["other"][e]) for e in ERAS}}
eve = {e: [C["evenings"][e][k] for k in ("none_calm", "none_other", "mean_calm", "mean_other", "calm_share")] for e in ERAS}; ex = "2005-26"; m2 = lambda v: [v["mean"], v["average"]]
# what was tried and dropped: [name, what it was, how long the answer took, [[years, points better than the average share]...], why it was dropped]
E, A, Q, QX, T, R = J("r131/judge131_marks.json"), J("r132/score132.json"), J("r133/judge133.json"), J("r133/exam133.json"), J("r134/judge134.json"), J("r135/examr135.json")
f = lambda D, k: float(D[k][0]); old = lambda D, k, *e: [f(D, k.replace("#", x)) for x in e]
tree = [float(E["Mks|1-1000|" + e][0]) for e in ("1994-2003", "2004-12", "2013-19")]; acc = old(A, "C|1-1000|#", "2011-15", "2016-19"); news = old(Q, "Q|20|1-1000|#", "2005-12", "2013-19") + [float(QX["Q|20|1-1000"]["2020-26"][0])]
deep = old(T, "T|1-1000|#|fav", "2004-12", "2013-19"); lean = old(T, "R|1-1000|#|fav", "2004-12", "2013-19") + [float(R["us1000"]["fav"][0][0])]; alone = float(R["parts"]["strength alone"][0][0])
assert lean[2] < .4 and deep[0] < lean[0] and deep[1] < lean[1] and acc[1] < 0 and tree[2] < 0 and news[2] < 0 and alone > lean[2]
DROP = [["What the price alone can teach", "A machine learned from 48 price facts, taught again every January on all the years before.", "8 weeks", [["1994–2003", tree[0]], ["2004–12", tree[1]], ["2013–19", tree[2]]], "It was strong until about 2003. After that almost nothing was left."],
        ["The companies’ own accounts", "6.8 million figures from official reports, turned into 16 facts about each company.", "8 weeks", [["2011–15", acc[0]], ["2016–19", acc[1]]], "Good companies did better until 2015, and not since."],
        ["Was there news behind the move?", "A move with a company report behind it often goes on, a move without one often turns.", "4 weeks", [["2005–12", news[0]], ["2013–19", news[1]], ["2020–26", news[2]]], "It passed every old year. In the years it had never seen, nothing was left."],
        ["A machine that looks for the bounce", "Decision trees taught by 4.2 million old cases from 42 countries.", "2 weeks", [["2004–12", deep[0]], ["2013–19", deep[1]]], "The simple rule of this map did a little better in the same years."],
        ["The rule as a score for every share", "Not only the marked area: every share gets a number, from best to worst.", "2 weeks", [["2004–12", lean[0]], ["2013–19", lean[1]], ["2020–26", lean[2]]], "It put the shares in a good order. But the gain is smaller than the 0.4 points a trade costs, and strength alone did as well since 2020. So only the marked area has a meaning."]]
DROP = [d[:3] + [[[y, r1(v)] for y, v in d[3]]] + d[4:] for d in DROP]
N = dict(eras=ERAS, keys=list(K), rec=rec, eve=eve, late=m2(C["late"][ex]), cost=m2(C["cost08"][ex]), first3=m2(C["first3"][ex]), nth=[[k, v["mean"], v["average"]] for k, v in C["nth"].items()], biggest={e: m2(C["200"][e]) for e in ERAS}, drop=DROP)
out = os.path.join(H, "../../fable/terminal/src/js/46-usnumbers.js"); open(out, "w", encoding="utf-8").write("/* ---------- written by research/r135/page135.py from the result files of rounds 131 to 135: do not edit by hand ---------- */\nconst UN = " + json.dumps(N, ensure_ascii=False, separators=(",", ":")) + ";\n")
print(os.path.normpath(out), os.path.getsize(out), "bytes"); [print(f"{d[0]:42s}{d[2]:9s}", "  ".join(f"{y} {v:+.1f}" for y, v in d[3])) for d in DROP]; print(rec["all"], N["late"], N["cost"], N["first3"], sep="\n")
