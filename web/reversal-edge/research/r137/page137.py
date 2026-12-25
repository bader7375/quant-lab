"""Round 137: writes the money part of the page's third class (`money` in fable/terminal/src/js/491-usonumbers.js) from this round's result files. Nothing on the page is typed by hand.
python3 page137.py        needs parta137.json; takes partb137.json too once real option prices were tested"""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "..", "fable", "terminal", "src", "js", "491-usonumbers.js"); R = lambda f: json.load(open(os.path.join(HERE, f)))


def page(o, a):
    """what the page shows of part B. o: the exam, a: looked at after it. table: growth a year and worst fall; pay: came in, went out again for every 100 set aside; crash: the worst round and the day on which the account was back where it had stood before; knew: result by pay against my forecast's price, all months and without February and March 2020."""
    p, c = o["puts"], o["calls"]; L = list(o["lines"].values()); cv = o["curve"]; W = "2020-26"; P, C = a["puts"], a["calls"]
    know = lambda x: [[u[3], v[3], u[0]] for u, v in zip(x["knew"][W], x["knew"]["without the crash"])]
    low = min(range(len(cv)), key=lambda k: cv[k][1]); before = max(q[1] for q in cv[:low + 1]); back = next((q[0] for q in cv[low:] if q[1] >= before), None)
    return dict(table=[dict(era=e, puts=v["puts"], shares=v["shares"], sp=v["sp"]) for e, v in o["3"].items()], lines=L[:5], clines=L[5:], rounds=p["rounds"], sold=p["sold"], csold=c["sold"], held=p["promise"][W], callheld=c["promise"][W], call=c["the 20, per contract"][W][0], pay=[p["paid"][0], p["paid"][2]], crash=[*p["worst"][0], back], sorted=P[W]["sorted100"], gained=P[W]["gained"], lost=P[W]["lost"], one=P[W]["one_contract"][1], twenty=P[W]["list_of_20"], knew=know(P), cknew=know(C), warn=[a["puts"]["paid against fair"][k] for k in ("worst", "usual")], curve=cv[::2] + ([cv[-1]] if (len(cv) - 1) % 2 else []))


def money():
    """everything the page says about money, from this round's result files"""
    a = R("parta137.json"); m = dict(iv=[[e, a["A1 " + e]["charged"], a["A1 " + e]["came"], a["A1 " + e]["more"]] for e in ("2011-19", "2020-26", "2023-26")], knew=a["lines"]["A2"], index=[[e] + a["A3 " + e]["put"] + a["A3 " + e]["sp"] for e in ("2007-12", "2013-19", "2020-26", "2023-26")])
    if os.path.exists(os.path.join(HERE, "partb137.json")): m["b"] = page(R("partb137.json"), R("after137.json"))
    return m


def main():
    m = money(); t = open(OUT).read(); i, j = t.index("{"), t.rindex("}") + 1; q = json.loads(t[i:j]); w = q.get("money", {}).get("ways"); q["money"] = m; m.update(dict(ways=w) if w else {}); open(OUT, "w").write(t[:i] + json.dumps(q, separators=(",", ":")) + t[j:]); print(json.dumps(m)[:600])


if __name__ == "__main__": main()
