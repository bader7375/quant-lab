"""Round 136: writes the numbers of the page's third class (fable/terminal/src/js/491-usonumbers.js) from the result files. Nothing on the page is typed by hand.
python3 page136.py        needs second136.json, record136.json (here) and <root>/years_old.json, years_new.json (years136.py); keeps the money part that round 137 wrote (page137.py)"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", ".")]
import record136 as R
R1 = lambda f: json.load(open(os.path.join(HERE, f))); OUT = os.path.join(HERE, "..", "..", "fable", "terminal", "src", "js", "491-usonumbers.js"); NAMES = ("50 to 70", "70 to 80", "80 to 90", "90 to 95", "95 to 98", "98 or more")


def main():
    s, r = R1("second136.json"), R1("record136.json"); F = R.N.ROOT + "/years_%s.json"; import second136 as S2; old = F % "old"; old = old if os.path.exists(old) else f"{S2.OLD}/years_old.json"; Y = json.load(open(old)) | json.load(open(F % "new"))
    at = {"1994-2004": "fresh", "2013-19": "design", "2020-26": "seen", "2023-26": "seen"}; O = dict(eras=list(at), groups=list(NAMES), rel={}, sort={}, cost={}, worst={}, months={}, beat={})
    for e, k in at.items():
        for sd in "du":
            O["rel"][f"{sd}|{e}"] = [[g[3], g[4]] for g in s[k][f"line 1, {e}|{sd}"]]; O["sort"][f"{sd}|{e}"] = s[k][f"sort {sd} {e}"]; c = r["cost"][f"21|10|{sd}"][e]; O["cost"][f"{sd}|{e}"] = [c["fair"], c["came"], c["broke"], c["touched"], c["deeper"]]
    for sd in "du":
        O["worst"][sd] = []
        for i in range(6): L = [(v[i][2], int(k[2:]), v[i][1]) for k, v in Y.items() if k[0] == sd and v[i][0] >= 2000]; w = min(L); O["worst"][sd].append([w[2], w[0], w[1], len(L)])
        m = r["months"][sd]; O["months"][sd] = [[round(v[0]), round(v[2])] for v in m.values()]
    O["over"] = {sd: round(max(sum(v[e]["came"] for k, v in r["cost"].items() if k[-1] == sd) / sum(v[e]["fair"] for k, v in r["cost"].items() if k[-1] == sd) for e in R.WIN), 2) for sd in "du"}   # the dearest group of years against the forecast, all judged times and percentages together
    ks = list(r["months"]["d"]); assert ks == list(r["months"]["u"]); runs = []
    for k in ks:
        n = int(k[:4]) * 12 + int(k[5:]) - 1
        if runs and runs[-1][0] + runs[-1][1] == n: runs[-1][1] += 1
        else: runs.append([n, 1])
    O["runs"] = runs                                                                                                  # stretches of months without a hole: [year * 12 + month - 1, how many]
    if os.path.exists(OUT):
        t = open(OUT).read(); q = json.loads(t[t.index("{"):t.rindex("}") + 1])
        if "money" in q: O["money"] = q["money"]
    open(OUT, "w").write("/* ---------- written by research/r136/page136.py (and r137/page137.py) from the result files of rounds 136 and 137: do not edit by hand ---------- */\nconst ON = " + json.dumps(O, separators=(",", ":")) + ";\n"); print(os.path.getsize(OUT), "bytes"); print({k: v for k, v in O.items() if k not in ("months",)})


if __name__ == "__main__": main()
