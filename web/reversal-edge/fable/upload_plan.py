"""Plan the daily upload of the Fable terminal's database: which documents to write, in which batches, with which versions.
It never writes anything itself; it prints one line per call of the db_write_files tool ("SEND n: [...]", the call's files) and saves the batches as files.

Usage: python3 upload_plan.py <work folder> <store folder> [collection=version ...] [collection/doc=version ...] [--force-saudi] [--force-us] [--us-book]
  <store folder>: where store_from_list.py put the current documents (fable/, chart/, us/, uschart/, days/, lab/) and their versions
  (_versions.json). With that file no version has to be given. By hand, "chart=5" is the version of every chart document, "chart/market=4" overrides one.
  "fable=<v>" is the version of fable/latest. The strategy book (fable/s_index, fable/s_<key>, fable/s_<key>_old; strategies.py) is
  written as one set, so its documents share a version: pass "fable/s_*=<v>" (or fable/s_<name>=<v> for one that differs). The US
  strategy book (us/s_index, us/s_<key>, us/s_<key>_old; strategies_us.py) likewise: "us/s_*=<v>". --us-book uploads the US book alone
  when the US close did not move (for example after a change to the book itself). The Saudi short book (fable/s_short_*;
  strategies_short.py) goes with the Saudi book and keeps its own version: "fable/s_short_*=<v>" (the longest matching * wins).
  The company figures (fable/fin; fundamentals.py) go with the Saudi upload when they are for the same close: pass "fable/fin=<v>".
  The Leaders' paper book (lab/leaders; leadersbook.py) goes with it too when the collection lab was listed (by hand: "lab=<v>", 0 = the document does not exist yet).
A market is uploaded only when its new close is later than the stored one (or with --force-<market>). Chart documents go first and
the "latest" documents last, so the terminal never points at chart data that is not there yet. A day's record (days/<close>) is
written once and never rewritten. Each batch stays under the 1 MiB request limit and 50 writes."""
import os, sys, json, glob, re

LIMIT_BATCH, LIMIT_DOC, MAX_WRITES = 850_000, 250_000, 50
args = [a for a in sys.argv[1:] if not a.startswith("--")]; flags = {a for a in sys.argv[1:] if a.startswith("--")}
if len(args) < 2: raise SystemExit(__doc__)
W, D = os.path.abspath(args[0]), os.path.abspath(args[1]); FD, UD = os.path.join(W, "fable"), os.path.join(W, "fable", "us")
VER, GIVEN = {}, os.path.join(D, "_versions.json")
if os.path.exists(GIVEN): VER.update(json.load(open(GIVEN)))                      # every document's own version, kept by store_from_list.py: nothing to copy by hand
for a in args[2:]:
    k, _, v = a.partition("="); VER[k] = int(v)

def stored(coll):
    return {os.path.basename(f)[:-5] for f in glob.glob(os.path.join(D, coll, "*.json"))}
def wild(coll, doc):
    """the longest matching collection/prefix* version. The Saudi short book's documents (s_short_...) keep their own version:
    only fable/s_short_* (or the document itself) covers them, never the main book's fable/s_*."""
    key = f"{coll}/{doc}"; c = [k for k in VER if k.endswith("*") and key.startswith(k[:-1])]
    if doc.startswith("s_short_"): c = [k for k in c if k[:-1].startswith(f"{coll}/s_short_")]
    return VER[max(c, key=len)] if c else None
def version(coll, doc):
    if coll in ("fable", "us") and doc.startswith("s_"):                        # a strategy book: its own version, never the latest document's
        v = VER.get(f"{coll}/{doc}", wild(coll, doc))
        if v is None: raise SystemExit(f"STOP: the strategy book documents ({coll}/s_...) need their version: pass {coll}/s_*=<version> (they share one; see the {coll} listing; the Saudi short book's fable/s_short_*=<version>), and {coll}/{doc}=<version> for any that differs. Nothing was written.")
        return v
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
def leaders(close, alone=False):
    """the Leaders' paper book (leadersbook.py), only for the close the terminal shows. alone: the Saudi close did not move, but the stored book is still for an older one."""
    lab = os.path.join(FD, "lab_leaders.json"); mine, theirs = read_asof(lab), read_asof(os.path.join(D, "lab", "leaders.json"))
    v_ = VER.get("lab/leaders", VER.get("lab", 0 if os.path.exists(GIVEN) and any(k.startswith("lab/") for k in VER) else None))
    if mine is None or (alone and (mine != close or v_ is None or (theirs or "") >= mine)): return
    if mine != close: notes.append(f"Saudi: the Leaders' paper book is for {mine}, not {close}: not uploaded, the terminal keeps its own")
    elif v_ is None: notes.append("Saudi: the Leaders' paper book was built but not uploaded (list the collection lab and pass lab=<version>)")
    else:
        w_, n_ = write("lab", "leaders", lab)
        if v_ > 0: w_["if_version"] = v_
        charts.append((w_, n_)); notes.append(f"Saudi: the Leaders' paper book goes {'up alone, the stored one is for ' + (theirs or 'no close') if alone else 'with it'} (lab/leaders)")
# ---- Saudi
new_sa, old_sa = read_asof(os.path.join(FD, "fable_latest.json")), read_asof(os.path.join(D, "fable", "latest.json"))
if new_sa is None: notes.append("Saudi: no export found (fable_latest.json is missing): nothing to upload")
elif old_sa is not None and new_sa <= old_sa and "--force-saudi" not in flags: notes.append(f"Saudi: the export is for the {new_sa} close, the terminal already has {old_sa}: skipped"); leaders(old_sa, alone=True)
else:
    notes.append(f"Saudi: upload the {new_sa} close (the terminal has {old_sa or 'nothing'})")
    files = sorted(glob.glob(os.path.join(FD, "chart_*.json")), key=lambda f: int(re.findall(r"\d+", os.path.basename(f))[0]))
    have = set()
    for f in files:
        doc = "c" + re.findall(r"\d+", os.path.basename(f))[0]; have.add(doc); charts.append(write("chart", doc, f))
    charts.append(write("chart", "market", os.path.join(FD, "market.json"))); have.add("market")
    for doc in sorted(stored("chart") - have): charts.append((dict(op="delete", collection="chart", doc_id=doc, if_version=version("chart", doc)), 0))
    sb = sorted(glob.glob(os.path.join(FD, "strat_*.json"))); sb_asof = read_asof(os.path.join(FD, "strat_index.json"))     # the strategy book (strategies.py)
    if not sb: notes.append("Saudi: no strategy book files (strategies.py did not run): the book in the terminal stays as it was")
    elif sb_asof != new_sa: notes.append(f"Saudi: the strategy book is for {sb_asof}, not {new_sa}: not uploaded, the book in the terminal stays as it was")
    else:
        idx = json.load(open(os.path.join(FD, "strat_index.json"))); keys = [x["key"] for x in idx["strategies"]]
        old_idx = os.path.join(D, "fable", "s_index.json")
        if os.path.exists(old_idx):                                         # a listing that stopped at a page break would make stored documents look new
            miss = {f"s_{x['key']}" for x in json.load(open(old_idx)).get("strategies", [])} - stored("fable")
            if miss: raise SystemExit(f"STOP: the saved listing of fable misses {', '.join(sorted(miss))}: list fable again and follow next_cursor until it ends. Nothing was written.")
        have = set(); si = os.path.join(FD, "strat_short_index.json"); short_ok = read_asof(si) == new_sa    # the Saudi short book (strategies_short.py), same close
        if os.path.exists(si) and not short_ok: notes.append(f"Saudi: the short book is for {read_asof(si)}, not {new_sa}: not uploaded, the terminal keeps its own")
        old_sh = os.path.join(D, "fable", "s_short_index.json")
        if short_ok and os.path.exists(old_sh):
            miss = {f"s_short_{x['key']}" for x in json.load(open(old_sh)).get("strategies", [])} - stored("fable")
            if miss: raise SystemExit(f"STOP: the saved listing of fable misses {', '.join(sorted(miss))}: list fable again and follow next_cursor until it ends. Nothing was written.")
        for f in sorted(sb, key=lambda f: os.path.basename(f).endswith("_index.json")):              # the indexes after their documents
            doc = "s_" + os.path.basename(f)[6:-5]
            if doc == "s_index" or (doc.startswith("s_short_") and not short_ok): continue
            have.add(doc); charts.append(write("fable", doc, f))
        for doc in sorted(d_ for d_ in stored("fable") if d_.startswith("s_") and d_ != "s_index" and d_ not in have):
            if doc.startswith("s_short_") and not short_ok: continue                                  # the short book did not run today: keep the terminal's
            charts.append((dict(op="delete", collection="fable", doc_id=doc, if_version=version("fable", doc)), 0))
        charts.append(write("fable", "s_index", os.path.join(FD, "strat_index.json"))); have.add("s_index")
        nsh = len([h for h in have if h.startswith("s_short_")])
        notes.append(f"Saudi: the strategy book ({len(keys)} strategies, {len(have) - nsh} documents) goes with it" + (f", and the Saudi short book ({nsh} documents)" if nsh else ""))
    fin = os.path.join(FD, "fin_table.json")                                   # the company figures (fundamentals.py), when built today
    if os.path.exists(fin) and read_asof(fin) == new_sa: charts.append(write("fable", "fin", fin)); notes.append("Saudi: the company figures go with it (fable/fin)")
    elif os.path.exists(fin): notes.append(f"Saudi: the company figures are for {read_asof(fin)}, not {new_sa}: not uploaded, the terminal keeps its own")
    leaders(new_sa)
    day = os.path.join(FD, f"day_{new_sa}.json")
    if new_sa in stored("days"): notes.append(f"Saudi: days/{new_sa} already exists: kept as it is")
    elif os.path.exists(day): last.append(write("days", new_sa, day))
    else: notes.append(f"Saudi: no day_{new_sa}.json: the day record is missing")
    last.append(write("fable", "latest", os.path.join(FD, "fable_latest.json")))
# ---- US 200
def us_book():
    ub = sorted(glob.glob(os.path.join(UD, "us_s_*.json"))); ub_asof = read_asof(os.path.join(UD, "us_s_index.json"))     # the US strategy book (strategies_us.py)
    if not ub: notes.append("US: no strategy book files (strategies_us.py did not run): the US book in the terminal stays as it was"); return
    if ub_asof != new_us: notes.append(f"US: the strategy book is for {ub_asof}, not {new_us}: not uploaded, the US book in the terminal stays as it was"); return
    old_idx = os.path.join(D, "us", "s_index.json")
    if os.path.exists(old_idx):
        miss = {f"s_{x['key']}" for x in json.load(open(old_idx)).get("strategies", [])} - stored("us")
        if miss: raise SystemExit(f"STOP: the saved listing of us misses {', '.join(sorted(miss))}: list us again and follow next_cursor until it ends. Nothing was written.")
    have = set(); keys = [x["key"] for x in json.load(open(os.path.join(UD, "us_s_index.json")))["strategies"]]
    for f in ub:
        doc = "s_" + os.path.basename(f)[5:-5]
        if doc == "s_index": continue
        have.add(doc); charts.append(write("us", doc, f))
    for doc in sorted(d_ for d_ in stored("us") if d_.startswith("s_") and d_ != "s_index" and d_ not in have):
        charts.append((dict(op="delete", collection="us", doc_id=doc, if_version=version("us", doc)), 0))
    charts.append(write("us", "s_index", os.path.join(UD, "us_s_index.json"))); have.add("s_index")
    notes.append(f"US: the strategy book ({len(keys)} rules, {len(have)} documents) goes with it")
new_us, old_us = read_asof(os.path.join(UD, "us_latest.json")), read_asof(os.path.join(D, "us", "latest.json"))
if new_us is None: notes.append("US: no export found (us/us_latest.json is missing): nothing to upload")
elif old_us is not None and new_us <= old_us and "--force-us" not in flags:
    notes.append(f"US: the export is for the {new_us} close, the terminal already has {old_us}: skipped" + (" (the US strategy book alone is uploaded: --us-book)" if "--us-book" in flags else ""))
    if "--us-book" in flags: us_book()
else:
    notes.append(f"US: upload the {new_us} close (the terminal has {old_us or 'nothing'})")
    files = sorted(glob.glob(os.path.join(UD, "us_chart_*.json")), key=lambda f: int(re.findall(r"\d+", os.path.basename(f))[0]))
    have = set()
    for f in files:
        doc = "c" + re.findall(r"\d+", os.path.basename(f))[0]; have.add(doc); charts.append(write("uschart", doc, f))
    charts.append(write("uschart", "market", os.path.join(UD, "us_market.json"))); have.add("market")
    for doc in sorted(stored("uschart") - have): charts.append((dict(op="delete", collection="uschart", doc_id=doc, if_version=version("uschart", doc)), 0))
    us_book()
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
print(f"{len(batches)} call(s) of db_write_files, in this order (charts first, the 'latest' documents last); each line holds the files of one call:")
gone = []
for k, b in enumerate(batches, 1):
    json.dump(b, open(os.path.join(od, f"batch_{k}.json"), "w")); files = []
    for w in b:
        path = f"{w['collection']}/{w['doc_id']}"
        if w["op"] == "delete": gone.append(dict(op="delete", path=path, ifVersion=w["if_version"]))
        else: files.append(dict(op="set", path=path, file_path=w["file_path"], **({"ifVersion": w["if_version"]} if "if_version" in w else {})))
    if files: print(f"SEND {k}: " + json.dumps(files, separators=(",", ":")))
if gone: print("THEN DELETE (the ops of one db_write call, after the last SEND): " + json.dumps(gone, separators=(",", ":")))
