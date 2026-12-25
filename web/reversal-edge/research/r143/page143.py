"""Rounds 137 to 143: writes the part "What earns?" of the page's third class (`money.ways` in fable/terminal/src/js/491-usonumbers.js) from the result files of the rounds. Nothing on the page is typed by hand.
For every way: growth a year above waiting money, worst fall on the way, and what a piece of the S&P 500 with the same worst fall brought above waiting money, in 2020-26 and since 2023.
(The piece is traded only when its share has drifted by a quarter, as in round 138, so its fall can stop short of the way's: 7.0 against 8.2 for way 7 since 2023. A mix brought back every day: 8.2 and +6.7 instead of +6.3.)
R138_OPEN=1 python3 page143.py same     the S&P pieces that no result file holds   -> same143.json (needs the price files)
python3 page143.py                      writes the page's numbers
python3 page143.py check                are the page's numbers still those of the result files?"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "..", "fable", "terminal", "src", "js", "491-usonumbers.js"); R = lambda f: json.load(open(os.path.join(HERE, "..", f))); W = {"2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31")}


def bare():
    """ways whose result files do not hold the S&P piece: name -> window -> (above waiting money, worst fall)"""
    p, b, q = R("r137/partb137.json")["3"], R("r138/exam138.json")["B"]["S&P 500"], R("r142/exam142.json")["account"]
    return dict(sell={w: [p[w]["puts"][0], -p[w]["puts"][1]] for w in W}, steer={w: [b[w]["steered"]["above"], b[w]["steered"]["fall"]] for w in W}, cheap={w: [q["A"][w]["above"], q["A"][w]["fall"]] for w in W}, whole={w: [q["B"][w]["above"], q["B"][w]["fall"]] for w in W})


def same():
    [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../../fable", "../edge26", "../r106", "../r107", "../r108", "../r109", "../r111", "../r131", "../r136", "../r137", "../r138")]
    import numpy as np, pandas as pd
    from fear138 import rd, bills, judge, dials, account
    from steer138 import market
    sp = market(dials().sp, rd("_SP500TR").c); cash = bills(sp.index); O = {}
    for n, x in bare().items():
        for w, (a, b) in W.items():
            g, i = sp[a:b], cash.reindex(sp.index).fillna(0)[a:b]; lo, hi = 0., 1.
            for _ in range(22):
                s = (lo + hi) / 2; r, *_ = account(pd.Series(s, g.index), g, i); e = np.r_[1., (1 + r).cumprod().values]; lo, hi = (s, hi) if 100 * float((1 - e / np.maximum.accumulate(e)).max()) < x[w][1] else (lo, s)
            r, *_ = account(pd.Series(lo, g.index), g, i); O.setdefault(n, {})[w] = dict(share=round(100 * lo, 1), above=judge(r, i, a, b)["above"], fall=judge(r, i, a, b)["fall"])
    json.dump(O, open(os.path.join(HERE, "same143.json"), "w"), indent=0); print(O)


def ways():
    S = R("r143/same143.json"); o = {n: {w: [round(x[w][0], 1), round(x[w][1], 1), round(S[n][w]["above"], 1)] for w in W} for n, x in bare().items()}; full = lambda x: {w: [round(x[w]["above"], 1), round(x[w]["fall"], 1), round(x[w]["sp"]["above"], 1)] for w in W}
    a = R("r138/exam138.json")["A"]; o["fear"] = {w: [round(a["main"][w]["above"], 1), a["main"][w]["fall"], round(a["market of the same fall"][w]["above"], 1)] for w in W}; o["index"] = full(R("r139/insure139.json")["real"]["the rule"]); i = R("r140/info140.json"); o["dips"] = full(i["P0"]); o["call"] = full(R("r140/after140.json")["2020-26 real quotes"]["C0 at the price, 30 days"]["call"]); o["reb"] = full(i["H, all buys"]); sp = a["S&P 500"]; o["sp"] = {w: [round(sp[w]["above"], 1), sp[w]["fall"], round(sp[w]["above"], 1)] for w in W}
    o["bills"] = {w: round(sp[w]["growth"] - sp[w]["above"], 1) for w in W}; o["won"] = {w: i["H, all buys"][w]["trades"]["won"] for w in W}
    e, x = R("r143/exam143.json"), R("r142/exam142.json"); b = R("r138/exam138.json")["B"]["sum"]["plain"]["2020-26"]; ty = R("r139/insure139.json")["real"]["the rule"]["years"]
    # single facts used in the words: a trade with the put, the call, the share; countries of the steered market; options' groups; a late evening; favourites from option prices; the insured market's first year
    o["say"] = dict(trade=[i["P0"]["2020-26"]["trades"]["mean"], R("r140/after140.json")["2020-26 real quotes"]["C0 at the price, 30 days"]["call"]["2020-26"]["trades"]["mean"], i["H"]["2020-26"]["trades"]["mean"]], lands=[b["smaller_fall"], b["of"], b["of"] - b["countries_with_more"]], gap=[min(g["gap"] for g in x["groups"]), max(g["gap"] for g in x["groups"])], late=x["one more evening late"]["B"]["2020-26"][0], main=x["main"]["B"]["2020-26"][0], read=[e["1-1000"]["fav"][w][0] for w in W], years=[min(v[1] for v in ty.values()), len(ty)], shares=e["1-1000"]["n"], worst=round(-x["worst"]["B"][0][1] / x["main"]["B"]["2020-26"][0])); return o


def main():
    m = ways(); t = open(OUT).read(); i, j = t.index("{"), t.rindex("}") + 1; q = json.loads(t[i:j]); q["money"]["ways"] = m; open(OUT, "w").write(t[:i] + json.dumps(q, separators=(",", ":")) + t[j:]); [print(k, v) for k, v in m.items()]


def check():
    t = open(OUT).read(); q = json.loads(t[t.index("{"):t.rindex("}") + 1])["money"].get("ways"); m = json.loads(json.dumps(ways())); print("the page's numbers are those of the result files" if q == m else "DIFFERENT: run page143.py"); sys.exit(q != m)


if __name__ == "__main__": check() if sys.argv[1:] == ["check"] else same() if sys.argv[1:] == ["same"] else main()
