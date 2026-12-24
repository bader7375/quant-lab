"""Turn a saved database listing into the store folder that upload_plan.py reads.

Since 2026-12-23 the terminal's database is read with the claude-artifacts tools: db_list (fable, chart, us, uschart) and
db_query (days) with as_file: true save one JSON object a line (notice, id, data, version, updatedAt) in a text file. This
writes each document's data to <store>/<collection>/<id>.json, the layout upload_plan.py expects, and prints every id with its
version. The versions are also kept in <store>/_versions.json, where upload_plan.py, daily_end.py and morning.py find them (since
2026-12-24), so nobody has to copy them by hand. A collection listed in two pages takes both files.
It only reads the listing and writes the store folder.

Usage: python3 store_from_list.py <saved listing file> <store folder> <collection>
       python3 store_from_list.py <store folder> <collection>=<saved listing file> [<collection>=<file> ...]"""
import json, os, sys


def keep(src, store, coll):
    """one saved listing -> <store>/<collection>/<id>.json and the versions; -> {id: version}"""
    out = os.path.join(store, *coll.split("/")); os.makedirs(out, exist_ok=True); vers = {}; vf = os.path.join(store, "_versions.json")
    for line in open(src):
        line = line.strip()
        if not line: continue
        o = json.loads(line); i = o["id"]
        if "/" in i or "\\" in i or i in (".", ".."): raise SystemExit(f"STOP: odd document id {i!r}; nothing more was written")
        if "data" not in o or o.get("tooLarge"): print(f"NO DATA for {coll}/{i} (version {o.get('version')}): read it with db_get"); continue
        json.dump(o["data"], open(os.path.join(out, i + ".json"), "w")); vers[i] = o["version"]
    old = json.load(open(vf)) if os.path.exists(vf) else {}; json.dump({**old, **{f"{coll}/{i}": v for i, v in vers.items()}}, open(vf, "w")); return vers


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and all("=" in x for x in a[1:]): jobs = [(x.partition("=")[2], a[0], x.partition("=")[0]) for x in a[1:]]
    elif len(a) == 3: jobs = [tuple(a)]
    else: raise SystemExit(__doc__)
    for src, store, coll in jobs: v = keep(src, store, coll); print(coll, len(v), "documents:", " ".join(f"{k}={x}" for k, x in sorted(v.items())))
