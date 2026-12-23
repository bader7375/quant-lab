"""Turn a saved database listing into the store folder that upload_plan.py reads.

Since 2026-12-23 the terminal's database is read with the claude-artifacts tools: db_list (fable, chart, us, uschart) and
db_query (days) with as_file: true save one JSON object a line (notice, id, data, version, updatedAt) in a text file. This
writes each document's data to <store>/<collection>/<id>.json, the layout upload_plan.py expects, and prints every id with its
version (the versions upload_plan.py needs). Run it once per saved file; a collection listed in two pages takes two runs.
It only reads the listing and writes the store folder.

Usage: python3 store_from_list.py <saved listing file> <store folder> <collection>"""
import json, os, sys

if len(sys.argv) != 4: raise SystemExit(__doc__)
src, store, coll = sys.argv[1:4]
out = os.path.join(store, *coll.split("/")); os.makedirs(out, exist_ok=True); vers = {}
for line in open(src):
    line = line.strip()
    if not line: continue
    o = json.loads(line); i = o["id"]
    if "/" in i or "\\" in i or i in (".", ".."): raise SystemExit(f"STOP: odd document id {i!r}; nothing more was written")
    if "data" not in o or o.get("tooLarge"): print(f"NO DATA for {coll}/{i} (version {o.get('version')}): read it with db_get"); continue
    json.dump(o["data"], open(os.path.join(out, i + ".json"), "w")); vers[i] = o["version"]
print(coll, len(vers), "documents:", " ".join(f"{k}={v}" for k, v in sorted(vers.items())))
