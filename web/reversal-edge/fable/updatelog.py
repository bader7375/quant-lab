"""The daily update writes nothing in the chat any more (the user, 2026-12-24: "Update the data daily on artifact only no need to write
anything in the chat"). So whatever goes wrong has to be seen on the page: each of the two scheduled tasks ends by writing one small
document, and the terminal shows it (src/js/85-update.js) and says so by itself when a run did not come.
  lab/st_refresh   the 16:55 refresh (daily_end.py)
  lab/st_rebound   the 07:20 morning update: Rebound 100's paper list and the copy of the user's positions (morning.py)
Shared by both: the clock, the document, and the line that tells the task what to write."""
import os, json, datetime as dt
from zoneinfo import ZoneInfo

RIYADH = ZoneInfo("Asia/Riyadh")
now = lambda: dt.datetime.now(RIYADH).replace(microsecond=0).isoformat()
day = lambda s: dt.date.fromisoformat(s).strftime("%a %-d %b")
versions = lambda store: json.load(open(os.path.join(store, "_versions.json"))) if os.path.exists(os.path.join(store, "_versions.json")) else {}


def status(path, job, problems, notes, **facts):
    """problems: plain sentences the user must see at the top of the page; notes: smaller things, shown with the update itself."""
    d = dict(v=1, job=job, at=now(), **facts, problems=[p for p in dict.fromkeys(problems) if p][:6], notes=[n for n in dict.fromkeys(notes) if n][:6])
    json.dump(d, open(path, "w"), ensure_ascii=False); return d


def entry(doc, path, ver):
    """one entry of db_write_files: the version is left out only for a document that does not exist yet."""
    e = dict(op="set", path=doc, file_path=os.path.abspath(path))
    if ver.get(doc): e["ifVersion"] = ver[doc]
    return e


def send(files, n=""): print(f"SEND{n and ' ' + str(n)}: " + json.dumps(files, separators=(",", ":")))
