"""The last step of the 16:55 refresh (schedule_prompt.txt), after the uploads. Nothing goes into the chat: what the user should know goes on the page.
  1. your real positions: copied from the live list (read only) into plan/now, only when they or their date changed
  2. the live list check: does this terminal's copy of the plan say the same as your live list? The page shows it when the orders differ
  3. lab/st_refresh: when the refresh ran, which closes the page has now, and what went wrong, read from the output files of the run

Usage: python3 daily_end.py <run folder with saudi_run.out, fable_run.out, us_run.out> <work folder> <store folder> <saved live ml/latest .json or -> [--problem "one plain sentence"] ...
It prints one line "SEND: [...]", the files of one db_write_files call."""
import os, re, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import updatelog as U, plan_now as P

SAY = {"the strategy book": "The Saudi strategy pages could not be renewed.", "the Saudi short book": "The Saudi short-trade pages could not be renewed.", "the company figures": "The company accounts could not be renewed.",
       "the Leaders' paper book": "The Leaders' paper book could not be renewed.", "the US price refresh": "The New York prices could not be renewed.", "the US export": "The New York pages could not be renewed.",
       "the US strategy book": "The US strategy pages could not be renewed.", "fable export": "The Saudi pages could not be renewed.", "fable brief": "The Saudi pages could not be renewed."}


def text(folder, name):
    try: return open(os.path.join(folder, name), errors="replace").read()
    except FileNotFoundError: return ""


def load(p):
    try: return json.load(open(p))
    except (OSError, ValueError, TypeError): return None


def orders(F, L):
    """this terminal's copy of the plan against the live list for the same close: -> dict(asof, same, buys, sells) or None. Holdings are not compared: the page shows the live ones."""
    bk = ((L or {}).get("opt7") or {}).get("book")
    if not F or not bk or F.get("asof") != L.get("date"): return None
    lv = F.get("live") or {}; mine = (sorted(b["sym"] for b in lv.get("buys", [])), sorted(p["sym"] for p in lv.get("due", []) if p["sym"] in {q["sym"] for q in list(bk.get("held", [])) + list(bk.get("due", []))}))
    his = (sorted(t["sym"] for t in bk.get("today", []) if t.get("act") == "buy"), sorted(p["sym"] for p in bk.get("due", []))); return dict(asof=L["date"], same=mine == his, buys=his[0], sells=his[1])


def main(run, work, store, live, said):
    fd = os.path.join(work, "fable"); F, S_ = load(os.path.join(fd, "fable_latest.json")), load(os.path.join(store, "fable", "latest.json")); X, SU = load(os.path.join(fd, "us", "us_latest.json")), load(os.path.join(store, "us", "latest.json")); L = load(live) if live != "-" else None; ver = U.versions(store); problems, notes, files = list(said), [], []
    for name, who in (("saudi_run.out", "The Saudi pages could not be renewed."), ("fable_run.out", None), ("us_run.out", None)):
        for m in re.finditer(r"^FAILED at ([^(\n]+)", text(run, name), re.M): 
            k = m.group(1).strip()
            if name == "saudi_run.out" and k.startswith("us"): notes.append("The US index figures (SPY and QQQ) could not be renewed.")          # a side step of the Saudi pipeline: the rest of the page is new
            else: problems.append(SAY.get(k) or who or f"One step did not work ({k}).")
    if re.search(r"^NOT UPDATED", text(run, "saudi_run.out"), re.M): notes.append("No new Saudi close: the market was closed, or Yahoo was late.")
    m = re.search(r"behind \(Yahoo has no bar for the newest close\): ([^;\n]+)", text(run, "us_run.out"))
    if m: notes.append("Yahoo has no new New York price for " + ", ".join(f"{q.split()[0]} (its last one is of {U.day(q.split()[1])})" for q in m.group(1).split(", ") if len(q.split()) == 2) + ".")
    chk = orders(F, L); doc = P.build(L, *[d for d in (F, load(os.path.join(fd, "fin_table.json"))) if d]) if L else None
    if L and doc is None: problems.append("Your live list had no positions to copy; the page keeps the ones it has.")
    if not L: problems.append("Your live list could not be read, so your positions were not copied again.")
    if doc and doc != load(os.path.join(store, "plan", "now.json")):
        f = os.path.join(run, "plan_now.json"); json.dump(doc, open(f, "w"), ensure_ascii=False); files.append(U.entry("plan/now", f, ver))
    a = lambda new, old: max((d["asof"] for d in (new, old) if d and d.get("asof")), default=None)
    st = os.path.join(run, "st_refresh.json"); U.status(st, "refresh", problems, notes, saudi=a(F, S_), us=a(X, SU), positions=(doc or {}).get("asof"), live=chk); files.append(U.entry("lab/st_refresh", st, ver))
    print("problems:", problems or "none", "| notes:", notes or "none", "| orders as in the live list:", "not compared" if not chk else chk["same"]); U.send(files)


if __name__ == "__main__":
    a, said = [], []; q = iter(sys.argv[1:])
    for x in q: said.append(next(q, "")) if x == "--problem" else a.append(x)
    if len(a) != 4: raise SystemExit(__doc__)
    main(*a, said)
