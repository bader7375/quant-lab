"""Round 137: writes the money part of the page's third class (`money` in fable/terminal/src/js/491-usonumbers.js) from this round's result files. Nothing on the page is typed by hand.
python3 page137.py        needs parta137.json; takes partb137.json too once real option prices were tested"""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "..", "fable", "terminal", "src", "js", "491-usonumbers.js"); R = lambda f: json.load(open(os.path.join(HERE, f)))


def main():
    a = R("parta137.json"); m = dict(iv=[[e, a["A1 " + e]["charged"], a["A1 " + e]["came"], a["A1 " + e]["more"]] for e in ("2011-19", "2020-26", "2023-26")], knew=a["lines"]["A2"], index=[[e] + a["A3 " + e]["put"] + a["A3 " + e]["sp"] for e in ("2007-12", "2013-19", "2020-26", "2023-26")])
    if os.path.exists(os.path.join(HERE, "partb137.json")): m["b"] = R("partb137.json")["page"]
    t = open(OUT).read(); i, j = t.index("{"), t.rindex("}") + 1; q = json.loads(t[i:j]); q["money"] = m; open(OUT, "w").write(t[:i] + json.dumps(q, separators=(",", ":")) + t[j:]); print(json.dumps(m)[:600])


if __name__ == "__main__": main()
