"""The silent daily job of Rebound 100 (scheduled task, Tuesday to Saturday 07:20 Riyadh; schedule_prompt_rebound.txt): everything between
reading the terminal's "lab" collection and writing it back. Paper only: no order is sent anywhere, nothing live is read or changed.

Usage: python3 rebjob.py <work folder> <saved listing of the collection lab> [<its next page> ...]
It prints one line "SEND: [...]", the files of one db_write_files call. A problem goes into lab/st_rebound (the page shows it), never into
the chat. The list is written only when the prices are complete and the close is newer than the stored one: what was said on an
evening is never rewritten, and a missed evening is added by the next run."""
import os, sys, json, time, shutil
if len(sys.argv) < 3: raise SystemExit(__doc__)
W = os.path.abspath(sys.argv[1]); os.environ["RE_WORK"] = W; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import updatelog as U, store_from_list as SL

NEED = .97                                                                     # of all shares, and of the 100 on the last list


def main():
    store = os.path.join(W, "store"); shutil.rmtree(store, ignore_errors=True); os.makedirs(os.path.join(W, "fable"), exist_ok=True); st = os.path.join(W, "fable", "st_rebound.json"); problems, notes, files, facts = [], [], [], {}
    try:
        for f in sys.argv[2:]: SL.keep(f, store, "lab")
        import rebound100 as R
        p = os.path.join(store, "lab", "rebpaper.json")
        if not os.path.exists(p): raise RuntimeError("the stored list (lab/rebpaper) was not in the listing")          # without it the account would start again: never write then
        old = json.load(open(p)); facts = dict(asof=old["asof"], next=old["next"]); shutil.copy(p, R.OUT); got, want = R.fetch()
        if got < NEED * want: time.sleep(90); got, want = R.fetch()
        facts["shares"] = [got, want]; F = R.raw(); new = R.run(F, old); last = [r[0] for r in old["shares"]]; there = sum(s in F and str(F[s].index[-1].date()) >= new["asof"] for s in last)
        if got < NEED * want: problems.append(f"Only {got:,} of {want:,} US share prices came, so no new Rebound 100 list was written.")
        elif new["asof"] <= old["asof"]: notes.append(f"No new New York close since {U.day(old['asof'])}: the market was closed.")
        elif there < NEED * len(last): problems.append(f"The {U.day(new['asof'])} prices of {len(last) - there} of the {len(last)} shares are not there yet, so no new Rebound 100 list was written.")
        elif new["said"][:len(old["said"])] != old["said"] or new["eq"][:len(old["eq"])] != old["eq"]: problems.append("The new list would have changed what was said on an earlier evening, so it was not written.")
        else:
            json.dump(new, open(R.OUT, "w"), separators=(",", ":"), allow_nan=False); files.append(U.entry("lab/rebpaper", R.OUT, U.versions(store))); facts.update(asof=new["asof"], next=new["next"]); add = len(new["said"]) - len(old["said"]); print(R.words(new))
            if add > 1: notes.append(f"{add} evenings were added at once, because earlier runs had not come.")
            gone = [q["name"] for q in new["pos"] if q.get("gone")]
            if gone: notes.append("No price last night for " + ", ".join(gone) + ", held on paper: look at the news.")
    except Exception as e: facts["error"] = f"{type(e).__name__}: {e}"[:300]; files = []; problems.append("The Rebound 100 list could not be made this time; the page keeps the older one."); print("ERROR", facts["error"])
    U.status(st, "rebound", problems, notes, **facts); files.append(U.entry("lab/st_rebound", st, U.versions(store))); print("problems:", problems or "none", "| notes:", notes or "none"); U.send(files)


if __name__ == "__main__": main()
