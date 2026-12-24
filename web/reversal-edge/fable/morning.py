"""The silent morning update of the Fable terminal (scheduled task, Monday to Saturday 07:20 Riyadh; schedule_prompt_morning.txt): everything between
reading the terminal's documents and writing them back. Paper only: no order is sent anywhere. The live list is read, never changed.
  1. lab/rebpaper: Rebound 100's paper list for the next New York open, when New York has closed since the stored one (rebound100.py)
  2. plan/now: your real positions, copied from your live list, and the check that this terminal gives the same orders as it (plan_now.py)
  3. lab/st_rebound: when this ran and what went wrong. The page shows it (terminal/src/js/85-update.js); nothing goes into the chat

Usage: python3 morning.py <work folder> lab=<saved listing> [lab=<its next page>] plan=<saved listing> fable=<saved fable/latest> fable=<saved fable/fin> ml=<saved ml/latest of the live terminal>
It prints one line "SEND: [...]", the files of one db_write_files call. A part whose file is missing is skipped and told. The Rebound list is written
only when the prices are complete and the close is newer than the stored one: what was said on an evening is never rewritten, and a missed evening is
added by the next run. Without the stored list the paper account would start again, so then nothing of it is written."""
import os, sys, json, time, shutil, datetime as dt
from zoneinfo import ZoneInfo
if len(sys.argv) < 3 or any("=" not in a for a in sys.argv[2:]): raise SystemExit(__doc__)
W = os.path.abspath(sys.argv[1]); os.environ["RE_WORK"] = W; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import updatelog as U, store_from_list as SL, plan_now as P

NEED = .97                                                                     # of all shares, and of the 100 on the last list
ny_now = lambda: dt.datetime.now(ZoneInfo("America/New_York"))


def load(p):
    try: return json.load(open(p))
    except (OSError, ValueError): return None


def newest(R):
    """the newest weekday whose New York session is over (a holiday counts here: only Yahoo knows)"""
    ny = ny_now(); d = ny.date() if R.day_over(ny) else ny.date() - dt.timedelta(days=1)
    while d.weekday() > 4: d -= dt.timedelta(days=1)
    return str(d)


def rebound(store, ver, problems, notes):
    """-> (the files to send, the facts for the status document)"""
    facts = {}
    try:
        import rebound100 as R
        p = os.path.join(store, "lab", "rebpaper.json")
        if not os.path.exists(p): raise RuntimeError("the stored list (lab/rebpaper) was not in the listing")
        old = json.load(open(p)); facts = dict(asof=old["asof"], next=old["next"])
        if old["asof"] >= newest(R): return [], facts                          # Monday, or a second run on the same day: nothing to fetch
        shutil.copy(p, R.OUT); got, want = R.fetch()
        if got < NEED * want: time.sleep(90); got, want = R.fetch()
        facts["shares"] = [got, want]; F = R.raw(); new = R.run(F, old); last = [r[0] for r in old["shares"]]; there = sum(s in F and str(F[s].index[-1].date()) >= new["asof"] for s in last)
        if got < NEED * want: problems.append(f"Only {got:,} of {want:,} US share prices came, so no new Rebound 100 list was written.")
        elif new["asof"] <= old["asof"]: notes.append(f"No new New York close since {U.day(old['asof'])}: the market was closed.")
        elif there < NEED * len(last): problems.append(f"The {U.day(new['asof'])} prices of {len(last) - there} of the {len(last)} shares are not there yet, so no new Rebound 100 list was written.")
        elif new["said"][:len(old["said"])] != old["said"] or new["eq"][:len(old["eq"])] != old["eq"]: problems.append("The new list would have changed what was said on an earlier evening, so it was not written.")
        else:
            json.dump(new, open(R.OUT, "w"), separators=(",", ":"), allow_nan=False); facts.update(asof=new["asof"], next=new["next"]); add = len(new["said"]) - len(old["said"]); print(R.words(new))
            if add > 1: notes.append(f"{add} evenings were added at once, because earlier runs had not come.")
            gone = [q["name"] for q in new["pos"] if q.get("gone")]
            if gone: notes.append("No price last night for " + ", ".join(gone) + ", held on paper: look at the news.")
            return [U.entry("lab/rebpaper", R.OUT, ver)], facts
    except Exception as e: facts["error"] = f"{type(e).__name__}: {e}"[:300]; problems.append("The Rebound 100 list could not be made this time; the page keeps the older one."); print("ERROR", facts["error"])
    return [], facts


def main():
    store = os.path.join(W, "store"); shutil.rmtree(store, ignore_errors=True); os.makedirs(os.path.join(W, "fable"), exist_ok=True); problems, notes = [], []
    for a in sys.argv[2:]:
        coll, _, f = a.partition("=")
        try: SL.keep(f, store, coll)
        except (Exception, SystemExit) as e: print("could not read", a, "|", e)                                        # the part that needs it says so below
    ver = U.versions(store); D = lambda *q: load(os.path.join(store, *q)); mine, facts = rebound(store, ver, problems, notes); his, more = P.copy(D("ml", "latest.json"), D("fable", "latest.json"), D("fable", "fin.json"), D("plan", "now.json"), ver, os.path.join(W, "fable", "plan_now.json"), problems)
    st = os.path.join(W, "fable", "st_rebound.json"); U.status(st, "rebound", problems, notes, **facts, **more); print("problems:", problems or "none", "| notes:", notes or "none", "| orders as in the live list:", "not compared" if not more["live"] else more["live"]["same"])
    U.send(mine + his + [U.entry("lab/st_rebound", st, ver)])


if __name__ == "__main__": main()
