"""Plan the daily upload of the Fable terminal's database: which documents to write, in which batches, with which versions.
It never writes anything itself; it prints the batches for the ArtifactData tool (one JSON array per line) and saves them as files.

Usage: python3 upload_plan.py <work folder> <store folder> [collection=version ...] [collection/doc=version ...] [--force-saudi] [--force-us]
  <store folder>: where the current documents were saved with ArtifactData list/query out_dir (fable/, chart/, us/, uschart/, days/).
  Versions come from those list results: "chart=5" is the version of every chart document, "chart/market=4" overrides one.
A market is uploaded only when its new close is later than the stored one (or with --force-<market>). Chart documents go first and
the "latest" documents last, so the terminal never points at chart data that is not there yet. A day's record (days/<close>) is
written once and never rewritten. Each batch stays under the 1 MiB request limit and 50 writes."""
import os, sys, json, glob, re

LIMIT_BATCH, LIMIT_DOC, MAX_WRITES = 850_000, 250_000, 50
args = [a for a in sys.argv[1:] if not a.startswith("--")]; flags = {a for a in sys.argv[1:] if a.startswith("--")}
if len(args) < 2: raise SystemExit(__doc__)
W, D = os.path.abspath(args[0]), os.path.abspath(args[1]); FD, UD = os.path.join(W, "fable"), os.path.join(W, "fable", "us")
VER = {}
for a in args[2:]:
    k, _, v = a.partition("="); VER[k] = int(v)

def stored(coll):
    return {os.path.basename(f)[:-5] for f in glob.glob(os.path.join(D, coll, "*.json"))}
def version(coll, doc):
    v = VER.get(f"{coll}/{doc}", VER.get(coll))
    if v is None: raise SystemExit(f"STOP: {coll}/{doc} exists in the store but no version was given (pass {coll}={'{version}'} or {coll}/{doc}={'{version}'})")
    return v
def read_asof(path):
    try: return json.load(open(path)).get("asof")
    except FileNotFoundError: return None
def write(coll, doc, path):
    x = json.load(open(path))                                  # a broken file stops the plan here, before anything is written
    n = os.path.getsize(path)
    if n > LIMIT_DOC: raise SystemExit(f"STOP: {path} is {n} bytes, over the {LIMIT_DOC}-byte document limit")
    w = dict(op="set", collection=coll, doc_id=doc, file_path=path)
    if doc in stored(coll): w["if_version"] = version(coll, doc)
    return w, n

def complete(coll, latest_path):                                # a listing that stopped at a page break would make existing documents look new
    try: n = int(json.load(open(latest_path))["chart"]["chunks"])
    except Exception: return
    miss = ({f"c{k}" for k in range(n)} | {"market"}) - stored(coll)
    if miss: raise SystemExit(f"STOP: the saved listing of {coll} misses {', '.join(sorted(miss))}: list {coll} again and follow next_cursor until it ends")
complete("chart", os.path.join(D, "fable", "latest.json")); complete("uschart", os.path.join(D, "us", "latest.json"))
charts, last, notes = [], [], []
# ---- Saudi
new_sa, old_sa = read_asof(os.path.join(FD, "fable_latest.json")), read_asof(os.path.join(D, "fable", "latest.json"))
if new_sa is None: notes.append("Saudi: no export found (fable_latest.json is missing): nothing to upload")
elif old_sa is not None and new_sa <= old_sa and "--force-saudi" not in flags: notes.append(f"Saudi: the export is for the {new_sa} close, the terminal already has {old_sa}: skipped")
else:
    notes.append(f"Saudi: upload the {new_sa} close (the terminal has {old_sa or 'nothing'})")
    files = sorted(glob.glob(os.path.join(FD, "chart_*.json")), key=lambda f: int(re.findall(r"\d+", os.path.basename(f))[0]))
    have = set()
    for f in files:
        doc = "c" + re.findall(r"\d+", os.path.basename(f))[0]; have.add(doc); charts.append(write("chart", doc, f))
    charts.append(write("chart", "market", os.path.join(FD, "market.json"))); have.add("market")
    for doc in sorted(stored("chart") - have): charts.append((dict(op="delete", collection="chart", doc_id=doc, if_version=version("chart", doc)), 0))
    day = os.path.join(FD, f"day_{new_sa}.json")
    if new_sa in stored("days"): notes.append(f"Saudi: days/{new_sa} already exists: kept as it is")
    elif os.path.exists(day): last.append(write("days", new_sa, day))
    else: notes.append(f"Saudi: no day_{new_sa}.json: the day record is missing")
    last.append(write("fable", "latest", os.path.join(FD, "fable_latest.json")))
# ---- US 200
new_us, old_us = read_asof(os.path.join(UD, "us_latest.json")), read_asof(os.path.join(D, "us", "latest.json"))
if new_us is None: notes.append("US: no export found (us/us_latest.json is missing): nothing to upload")
elif old_us is not None and new_us <= old_us and "--force-us" not in flags: notes.append(f"US: the export is for the {new_us} close, the terminal already has {old_us}: skipped")
else:
    notes.append(f"US: upload the {new_us} close (the terminal has {old_us or 'nothing'})")
    files = sorted(glob.glob(os.path.join(UD, "us_chart_*.json")), key=lambda f: int(re.findall(r"\d+", os.path.basename(f))[0]))
    have = set()
    for f in files:
        doc = "c" + re.findall(r"\d+", os.path.basename(f))[0]; have.add(doc); charts.append(write("uschart", doc, f))
    charts.append(write("uschart", "market", os.path.join(UD, "us_market.json"))); have.add("market")
    for doc in sorted(stored("uschart") - have): charts.append((dict(op="delete", collection="uschart", doc_id=doc, if_version=version("uschart", doc)), 0))
    last.append(write("us", "latest", os.path.join(UD, "us_latest.json")))

def pack(items):
    out, cur, size = [], [], 0
    for w, n in items:
        if cur and (size + n > LIMIT_BATCH or len(cur) >= MAX_WRITES): out.append(cur); cur, size = [], 0
        cur.append(w); size += n
    if cur: out.append(cur)
    return out
batches = pack(charts) + pack(last)
od = os.path.join(W, "fable", "upload"); os.makedirs(od, exist_ok=True)
for f in glob.glob(os.path.join(od, "batch_*.json")): os.remove(f)
for n in notes: print(n)
if not batches: print("Nothing to upload."); sys.exit(0)
print(f"{len(batches)} batch(es), in this order (charts first, the 'latest' documents last):")
for k, b in enumerate(batches, 1):
    p = os.path.join(od, f"batch_{k}.json"); json.dump(b, open(p, "w"))
    print(f"BATCH {k} ({len(b)} writes, {sum(os.path.getsize(w['file_path']) for w in b if 'file_path' in w) // 1000} KB): " + json.dumps(b, separators=(",", ":")))
