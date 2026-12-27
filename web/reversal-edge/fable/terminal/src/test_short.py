"""The class "Saudi short" of the terminal (js/496-ssview.js) against the research book and a second calculation written from the description alone, on the terminal's own documents.
python3 test_short.py <store>
  evenings   the page works out by itself on which evenings the relief rule woke up; the book has its own; this file has a third calculation
  picks      the three shares bought are the most stretched of the candidates, the stretch worked out again from the closes in the page's share files; the list for the next evening leaves out what is held
  sales      sold at the open ten sessions after the purchase, and the result after 0.4%
  numbers    average, wins and evenings of every group of years; the ten typical results at the sale; the outcomes of rounds 146 to 149 as they stand in the result files"""
import glob, json, os, subprocess, sys, datetime as dt, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); STORE = os.path.abspath(sys.argv[1]); BAD = 0; J = lambda f: json.load(open(os.path.join(STORE, f), encoding="utf-8"))
sys.path.insert(0, os.path.join(HERE, "..", ".."))


def say(ok, text):
    global BAD; BAD += not ok; print(f"  {'same ' if ok else 'WRONG'} {text}")


def rows(k): s = J(f"fable/s_short_{k}.json")["sig"]; return [s[i:i + 15] for i in range(0, len(s), 15)]


def stretch(c):
    """tonight's fall or rise in units of the share's own normal swing: the moves of 10, 20 and 60 sessions, each divided by its usual size in the 60 sessions before that move began, averaged"""
    r = np.clip(np.diff(np.log(c)), -.25, .25); return np.mean([r[-n:].sum() / (r[-n - 60:-n].std(ddof=1) * np.sqrt(n)) for n in (10, 20, 60)])


O = json.loads(subprocess.run(["node", os.path.join(HERE, "test_short.cjs"), STORE], capture_output=True, text=True, check=True).stdout); M = J("chart/market.json"); d, ix, ms = M["d"], np.array(M["idx"], float), np.array([np.nan if v is None else v for v in M["ms"]], float)
third = [(d[t], int(ix[t] / ix[t - 1] - 1 >= .015 and np.nanmin(ms[max(0, t - 4):t + 1]) <= -1.18 and ix[t] / ix[max(0, t - 249):t + 1].max() - 1 > -.30)) for t in range(len(d) - 250, len(d))]
R = rows("relief10"); book = {r[0] for r in R}; n = sum(w for _, w in third); say([tuple(x) for x in O["own"]] == third, f"evenings, the page alone and the third calculation: {n} of the last 250"); say([(a, int(a in book)) for a, _ in third] == [tuple(x) for x in O["book"]] == third, "evenings, the research book and the page with its book")
up = np.array([ix[-1] / ix[-250:].max() * (1 + v) - 1 > -.30 and v >= .015 and np.nanmin(ms[-4:]) <= -1.18 for v in (-.02, 0, .01, .0149, .015, .03)]).astype(int).tolist(); say(up == O["wakes"], f"what would wake it tomorrow (moves of -2, 0, 1, 1.49, 1.5 and 3%): {O['wakes']}")
C = {}
for f in glob.glob(os.path.join(STORE, "chart", "c*.json")): C.update(json.load(open(f, encoding="utf-8"))["stocks"])
at = {x: i for i, x in enumerate(d)}; worst, seen, order, late, sales, net = 0, 0, 0, 0, 0, 0
for e in sorted(book & set(d)):
    L = [r for r in R if r[0] == e]; own = {r[1] for r in R if r[5] == 1 and r[6] and r[6] <= e and (not r[8] or r[8] > e)}; free = [r for r in L if r[1] not in own]; order += {r[1] for r in L if r[5] == 1} != {r[1] for r in sorted(free, key=lambda r: r[2])[:3]}
    for r in L:
        c = C.get(r[1], {}).get("c")
        if c is None or at[e] < 121: continue
        c = np.array([np.nan if v is None else v for v in c[:at[e] + 1]], float)[-121:]
        if np.isfinite(c).all(): worst = max(worst, abs(stretch(c) - r[2])); seen += 1
say(seen > 20 and worst <= .06, f"stretch of {seen} candidates worked out again from the page's closes: largest difference {worst:.3f}"); say(order == 0, f"on each of the {len(book & set(d))} evenings of the page's file the three most stretched were bought")
P = rows("relief10_old"); past = [r for r in P if r[0] < 20130101] + [r for r in R if r[0] >= 20130101]; T = [r for r in past if r[5] == 1 and r[8] and r[10] is not None]
for r in T:
    net = max(net, abs(r[9] / r[7] - 1 - .004 - r[10]))
    if r[6] in at: sales += 1; late += d.index(r[8]) - at[r[6]] != 10 if r[8] in at else 1
say(late == 0 and sales > 0, f"{sales} sales in the page's file stand ten sessions after the purchase"); say(net < .0015, f"result = sale / purchase less 0.4%: largest difference {100 * net:.3f} points over {len(T)} trades")
scan = [(r["z"], r["sym"]) for r in J("fable/latest.json")["scan"] if r.get("z") is not None and r["sym"] not in {h[0] for h in O["held"]}]; say(O["next"] == [s for _, s in sorted(scan)[:3]], f"the next three on the list: {O['next']}")
def later(a, n):
    x = dt.date.fromisoformat(a)
    while n: x += dt.timedelta(1); n -= x.weekday() in (6, 0, 1, 2, 3)
    return x.isoformat()
say(all(h[2] == later(h[1], 10) for h in O["held"]), f"days of sale of what is held: {[h[2] for h in O['held']]}")
for k, (a, b) in {"all": (2000, 2099), "2004-12": (2004, 2012), "2013-19": (2013, 2019), "2020-26": (2020, 2026), "2023-26": (2023, 2026)}.items():
    V = [r for r in T if a <= r[0] // 10000 <= b]; p = O["past"][k]; say(len(V) == p["n"] and abs(np.mean([r[10] for r in V]) - p["mean"]) < 1e-9 and sum(r[10] > 0 for r in V) == p["won"] and len({r[0] for r in V}) == p["evenings"], f"{k}: {p['n']} trades on {p['evenings']} evenings, average {100 * p['mean']:+.2f}%, {p['won']} won")
q = 100 * np.quantile([r[9] / r[7] - 1 for r in T], np.arange(.05, 1, .1)); L = O["SN"]["life"]["relief10"]; say(L["n"] == len(T) and np.abs(np.array(L["q"][-1]) - q).max() <= .11, f"ten typical results at the sale, from the book: largest difference {np.abs(np.array(L['q'][-1]) - q).max():.2f} points")
os.environ.setdefault("RE_WORK", STORE)
try: import short_page; say(json.loads(json.dumps(short_page.tests())) == O["SN"]["tests"], "outcomes of the tested ideas, as in the result files")
except ModuleNotFoundError as e: print("  not checked: the outcomes of the tested ideas need", e.name)
print("ALL THE SAME" if not BAD else f"{BAD} WRONG"); sys.exit(bool(BAD))
