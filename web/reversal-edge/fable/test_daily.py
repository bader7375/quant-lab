"""Checks for the two silent daily jobs (no network, no work folder, about 3 seconds): python3 test_daily.py
What must never happen: a list written from incomplete prices, an earlier evening rewritten, the paper account started again, a problem nobody sees."""
import os, sys, json, types, shutil, tempfile, subprocess, contextlib, io
import pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); T = tempfile.mkdtemp(); n = 0


def ok(c, what):
    global n; n += 1
    if not c: raise SystemExit(f"FAILED: {what}")


def listing(path, docs): open(path, "w").write("".join(json.dumps(dict(notice="x", id=i, data=d, version=v, updatedAt="t")) + "\n" for i, (d, v) in docs.items()))
def sent(out): return {f["path"]: f for l in out.splitlines() if l.startswith("SEND") for f in json.loads(l.split(": ", 1)[1])}


# ---- the listing helper: two pages, versions kept, an odd id stops it
a, b, s = os.path.join(T, "a.txt"), os.path.join(T, "b.txt"), os.path.join(T, "s"); listing(a, {"c0": ({"x": 1}, 7)}); listing(b, {"c1": ({"x": 2}, 9)})
r = subprocess.run([sys.executable, os.path.join(H, "store_from_list.py"), s, f"chart={a}", f"chart={b}", f"us={a}"], capture_output=True, text=True); ok(r.returncode == 0, r.stderr); ok(json.load(open(os.path.join(s, "_versions.json"))) == {"chart/c0": 7, "chart/c1": 9, "us/c0": 7}, "versions")
listing(b, {"../x": ({}, 1)}); r = subprocess.run([sys.executable, os.path.join(H, "store_from_list.py"), b, s, "chart"], capture_output=True, text=True); ok(r.returncode != 0 and "odd document id" in r.stderr, "an odd id must stop it")

# ---- the morning update: Rebound 100's list around the rule, and the positions
import datetime as dt
from zoneinfo import ZoneInfo
import updatelog as U
OLD = dict(asof="2026-12-23", next="2026-12-24", shares=[["AAA"], ["BBB"]], said=[dict(d="2026-12-23", buy=[], sell=[])], eq=[["2026-12-23", 1]], pos=[])
NEW = {**OLD, "asof": "2026-12-24", "next": "2026-12-28", "said": OLD["said"] + [dict(d="2026-12-24", buy=[["AAA", 1]], sell=[])], "eq": OLD["eq"] + [["2026-12-24", 1]]}
POS = dict(sym="9999", bought="2026-12-01", entry=10.0, w=.025, strat="Strategy A"); LIVE = lambda held=(POS,), **k: dict(date="2026-12-24", opt7=dict(book=dict(held=list(held), due=[], today=[], strategy="Strategy A", **k))); FAB = dict(asof="2026-12-24", live=dict(buys=[], due=[], held=[]), scan=[dict(sym="9999", name="Made Up Company")])


def job(got=100, want=100, new=NEW, last="2026-12-24", lab=None, fail=None, live=LIVE(), plan=None, ny=dt.datetime(2026, 12, 24, 23, 20)):
    W = os.path.join(T, "w"); shutil.rmtree(W, ignore_errors=True); a = []
    for coll, docs in (("lab", {"rebpaper": (OLD, 3), "st_rebound": ({}, 5)} if lab is None else lab), ("plan", {"now": (plan or {}, 4)}), ("fable", {"latest": (FAB, 28)}), ("ml", {"latest": (live, 9)} if live else None)):
        if docs is not None: f = os.path.join(T, coll + ".txt"); listing(f, docs); a.append(f"{coll}={f}")
    F = {s_: pd.DataFrame({"c": [1.]}, index=[pd.Timestamp(last)]) for s_ in ("AAA", "BBB")}; calls = []
    def fetch():
        calls.append(1)
        if fail: raise RuntimeError(fail)
        return got, want
    sys.modules["rebound100"] = types.SimpleNamespace(fetch=fetch, raw=lambda: F, run=lambda F_, d: json.loads(json.dumps(new)), OUT=os.path.join(W, "fable", "lab_rebpaper.json"), words=lambda z: "words", day_over=lambda t: t.hour >= 16)
    sys.argv = ["morning.py", W] + a; sys.modules.pop("morning", None); import morning
    morning.time = types.SimpleNamespace(sleep=lambda s_: None); morning.ny_now = lambda: ny.replace(tzinfo=ZoneInfo("America/New_York")); o = io.StringIO()
    with contextlib.redirect_stdout(o): morning.main()
    x = sent(o.getvalue()); pn = json.load(open(x["plan/now"]["file_path"])) if "plan/now" in x else None; return x, json.load(open(os.path.join(W, "fable", "st_rebound.json"))), pn, len(calls)


ALL = {"lab/rebpaper", "plan/now", "lab/st_rebound"}; REST = ALL - {"lab/rebpaper"}
f, st, pn, _ = job(); ok(set(f) == ALL and f["lab/rebpaper"]["ifVersion"] == 3 and f["lab/st_rebound"]["ifVersion"] == 5 and f["plan/now"]["ifVersion"] == 4, "a normal morning writes all three"); ok(st["asof"] == st["positions"] == "2026-12-24" and st["live"]["same"] and not st["problems"] + st["notes"], f"a normal morning has nothing to tell: {st}"); ok(pn["positions"][0]["name"] == "Made Up" and pn["through"] == "2026-12-24", f"the copy: {pn}")
ok(set(job(plan=pn)[0]) == ALL - {"plan/now"}, "unchanged positions are not written again")
f, st, _, c = job(got=60); ok(set(f) == REST and "Only 60 of 100" in st["problems"][0] and st["asof"] == "2026-12-23" and c == 2, "incomplete prices: a second try, then no list")
f, st, _, _ = job(last="2026-12-23"); ok(set(f) == REST and "are not there yet" in st["problems"][0], "the 100 shares have no new price: no list")
f, st, _, _ = job(new=OLD); ok(set(f) == REST and not st["problems"] and "No new New York close" in st["notes"][0], "a holiday: a note")
f, st, _, c = job(new=OLD, lab={"rebpaper": ({**OLD, "asof": "2026-12-25"}, 3)}, ny=dt.datetime(2026, 12, 27, 23, 20)); ok(set(f) == REST and c == 0 and not st["problems"] + st["notes"], "Monday morning: nothing to fetch, nothing to tell")
f, st, _, c = job(new=OLD, lab={"rebpaper": ({**OLD, "asof": "2026-12-24"}, 3)}, ny=dt.datetime(2026, 12, 25, 15, 0)); ok(c == 0, "the session is not over yet: nothing to fetch")
f, st, _, _ = job(new={**NEW, "said": [dict(d="2026-12-23", buy=[["AAA", 1]], sell=[])] + NEW["said"][1:]}); ok(set(f) == REST and "earlier evening" in st["problems"][0], "an earlier evening is never rewritten")
f, st, _, c = job(lab={"leaders": ({}, 1)}); ok(set(f) == REST and "ifVersion" not in f["lab/st_rebound"] and "could not be made" in st["problems"][0] and c == 0, "no stored list: the account must not start again")
f, st, _, _ = job(fail="no network"); ok(set(f) == REST and "no network" in st["error"], "an error is written down, and the positions still go")
f, st, _, _ = job(new={**NEW, "said": NEW["said"] + [dict(d="2026-12-28", buy=[], sell=[])]}); ok("2 evenings were added" in st["notes"][0], "a missed evening is mentioned")
f, st, _, _ = job(live=None); ok(set(f) == ALL - {"plan/now"} and "could not be read" in st["problems"][0], "no live list: the Rebound list still goes")
f, st, _, _ = job(live=LIVE(held=[{**POS, "entry": None}])); ok(set(f) == ALL - {"plan/now"} and "a position that could not be read" in st["problems"][0], "a broken position is never copied")

# ---- the refresh: the last step
import daily_end as E


def end(F=FAB, L=LIVE(), outs=None, said=(), old=None):
    R = os.path.join(T, "r"); shutil.rmtree(R, ignore_errors=True); W, S = os.path.join(R, "work"), os.path.join(R, "store"); [os.makedirs(p) for p in (os.path.join(W, "fable", "us"), os.path.join(S, "plan"), os.path.join(S, "fable"))]
    if F: json.dump(F, open(os.path.join(W, "fable", "fable_latest.json"), "w"))
    json.dump(dict(asof="2026-12-23"), open(os.path.join(W, "fable", "us", "us_latest.json"), "w")); json.dump(dict(asof="2026-12-23"), open(os.path.join(S, "fable", "latest.json"), "w")); json.dump({"plan/now": 4}, open(os.path.join(S, "_versions.json"), "w"))
    if old: json.dump(old, open(os.path.join(S, "plan", "now.json"), "w"))
    for k, v in (outs or {}).items(): open(os.path.join(R, k), "w").write(v)
    p = os.path.join(R, "live.json"); json.dump(L, open(p, "w")) if L else None; o = io.StringIO()
    with contextlib.redirect_stdout(o): E.main(R, W, S, p if L else "-", list(said))
    x = sent(o.getvalue()); return x, json.load(open(os.path.join(R, "st_refresh.json"))), (json.load(open(x["plan/now"]["file_path"])) if "plan/now" in x else None)


x, st, pn = end(); ok(set(x) == {"plan/now", "lab/st_refresh"} and x["plan/now"]["ifVersion"] == 4 and pn["positions"][0]["sym"] == "9999" and pn["source"] == "your live list", "positions are copied"); ok(st["saudi"] == "2026-12-24" and st["us"] == "2026-12-23" and st["live"]["same"] and not st["problems"], "a normal day")
ok(set(end(old=pn)[0]) == {"lab/st_refresh"}, "unchanged positions are not written again")
_, st, _ = end(L=None); ok("could not be read" in st["problems"][0] and st["live"] is None, "no live list")
_, st, _ = end(F={**FAB, "live": dict(buys=[dict(sym="1030")], due=[dict(sym="6004")], held=[])}); ok(st["live"]["same"] is False and st["live"]["buys"] == [], "other orders than the live list are told; a sale of something you do not hold is not")
_, st, _ = end(F={**FAB, "asof": "2026-12-23"}); ok(st["live"] is None and st["saudi"] == "2026-12-23", "another close is not compared")
_, st, _ = end(outs={"saudi_run.out": "NOT UPDATED: Yahoo has not published today's close\n", "us_run.out": "US 200 prices: 199 of 200 stocks, newest close 2026-12-23; behind (Yahoo has no bar for the newest close): PSNL 2026-12-10\n"}); ok(not st["problems"] and len(st["notes"]) == 2 and st["notes"][1] == "Yahoo has no new New York price for PSNL (its last one is of Thu 10 Dec).", f"a holiday and a missing share are notes: {st['notes']}")
_, st, _ = end(outs={"saudi_run.out": "FAILED at ranker\n", "fable_run.out": "FAILED at the company figures (the terminal keeps the ones it has)\n", "us_run.out": "FAILED at the US price refresh\n"}, said=["Not everything could be written today."]); ok(st["problems"] == ["Not everything could be written today.", "The Saudi pages could not be renewed.", "The company accounts could not be renewed.", "The New York prices could not be renewed."], str(st["problems"]))
_, st, _ = end(F=None); ok(st["saudi"] == "2026-12-23", "without a new export the page's own close is told")
_, st, _ = end(outs={"saudi_run.out": "FAILED at us_signal\nFAILED at us30\n"}); ok(not st["problems"] and st["notes"] == ["The US index figures (SPY and QQQ) could not be renewed."], "a side step is a note")

# ---- the upload plan: which documents, which versions, which order
def plan(sa="2026-12-24", had="2026-12-23", us="2026-12-23", ushad="2026-12-23", ld="2026-12-24", ldhad="2026-12-23", drop=(), lab=True):
    R = os.path.join(T, "p"); shutil.rmtree(R, ignore_errors=True); W, S = os.path.join(R, "work"), os.path.join(R, "store"); v = {}
    def put(path, d): os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(d, open(path, "w"))
    def has(doc, d, ver): put(os.path.join(S, doc + ".json"), d); v[doc] = ver
    F = os.path.join(W, "fable"); put(f"{F}/fable_latest.json", dict(asof=sa)); put(f"{F}/market.json", {}); put(f"{F}/chart_0.json", {}); put(f"{F}/chart_1.json", {}); put(f"{F}/day_{sa}.json", {}); put(f"{F}/fin_table.json", dict(asof=sa)); put(f"{F}/lab_leaders.json", dict(asof=ld))
    ix = dict(asof=sa, strategies=[dict(key="A")]); put(f"{F}/strat_index.json", ix); put(f"{F}/strat_A.json", {}); put(f"{F}/us/us_latest.json", dict(asof=us)); put(f"{F}/us/us_market.json", {}); put(f"{F}/us/us_chart_0.json", {}); put(f"{F}/us/us_s_index.json", dict(asof=us, strategies=[dict(key="rsi")])); put(f"{F}/us/us_s_rsi.json", {})
    has("fable/latest", dict(asof=had, chart=dict(chunks=2)), 28); has("fable/s_index", dict(strategies=[dict(key="A")]), 14); has("fable/s_A", {}, 12); has("fable/fin", {}, 7); has("us/latest", dict(asof=ushad, chart=dict(chunks=1)), 16); has("us/s_index", dict(strategies=[dict(key="rsi")]), 6); has("us/s_rsi", {}, 6)
    for d, ver in (("chart/c0", 20), ("chart/c1", 20), ("chart/market", 19), ("uschart/c0", 15), ("uschart/market", 15), (f"days/{had}", 1)): has(d, {}, ver) if d not in drop else None
    if lab: has("lab/leaders", dict(asof=ldhad), 2); has("lab/rebpaper", {}, 3)
    put(os.path.join(S, "_versions.json"), v); r = subprocess.run([sys.executable, os.path.join(H, "upload_plan.py"), W, S], capture_output=True, text=True); x = [json.loads(l.split(": ", 1)[1]) for l in r.stdout.splitlines() if l.startswith("SEND")]; return r, x, {f["path"]: f.get("ifVersion") for b in x for f in b}


r, x, f = plan(); ok(f == {"chart/c0": 20, "chart/c1": 20, "chart/market": 19, "fable/s_A": 12, "fable/s_index": 14, "fable/fin": 7, "lab/leaders": 2, "days/2026-12-24": None, "fable/latest": 28}, f"a new Saudi close: {f}"); ok(x[-1][-1]["path"] == "fable/latest" and len(x) == 2, "the page's own document goes last")
r, x, f = plan(sa="2026-12-23"); ok(f == {} and "Nothing to upload." in r.stdout, "a book for a later close than the page's stays out")
r, x, f = plan(had="2026-12-24"); ok(f == {"lab/leaders": 2}, f"no new close, but the stored Leaders are older: they go alone: {f}")
r, x, f = plan(had="2026-12-24", ldhad="2026-12-24"); ok(f == {} and "Nothing to upload." in r.stdout, "nothing new: nothing is written")
r, x, f = plan(had="2026-12-24", lab=False); ok(f == {}, "without the listing of lab the Leaders stay as they are")
r, x, f = plan(had="2026-12-24", ldhad="2026-12-24", us="2026-12-24"); ok(set(f) == {"uschart/c0", "uschart/market", "us/s_rsi", "us/s_index", "us/latest"} and x[-1][-1]["path"] == "us/latest", "a new New York close alone")
r, x, f = plan(drop=("chart/c1",)); ok(r.returncode != 0 and "misses c1" in r.stderr and not x, "a listing that stopped too early stops the plan")
shutil.rmtree(T); print(f"all {n} checks passed")
