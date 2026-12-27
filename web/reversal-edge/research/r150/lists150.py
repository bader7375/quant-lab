"""Round 150: joins the hand-made lists of index reviews into list150.csv. No price is read here.
python3 lists150.py <folder with msci_2020_2022.csv, msci_2023_2026.csv, ftse_2020_2026.csv> <complete.json>
complete.json = {"MSCI 2021-05 small": "yes", ...}: for each review and group, whether the number of added names equals the number the index company or the press gives (decided from the sources, before any price is opened).
A row is kept as it was written; only codes and days are checked: four digits, a session day from Sunday to Thursday, notice before the index day, no share twice in one review."""
import sys, os, json, csv, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); F = ["family", "review", "notice", "index_day", "segment", "action", "code", "name", "source", "source2", "sure"]
src, comp = sys.argv[1], json.load(open(sys.argv[2])); rows, bad = [], []
for f in ("msci_2020_2022.csv", "msci_2023_2026.csv", "ftse_2020_2026.csv"):
    for r in csv.DictReader(open(os.path.join(src, f), encoding="utf-8")):
        r = {k: (r.get(k) or "").strip() for k in F}; key = f"{r['family']} {r['review']} {r['segment']}"
        if not r["code"] or r["action"] not in ("add", "up", "down", "delete", "early"): bad.append((f, "not a change of a share", r["review"], r["action"], r["name"])); continue
        day = dt.date.fromisoformat(r["index_day"]) if r["index_day"] else None
        if not (r["code"].isdigit() and len(r["code"]) == 4): bad.append((f, "code", r["code"], r["name"])); continue
        if not day or day.weekday() in (4, 5): bad.append((f, "index day", r["index_day"], r["review"], r["name"])); continue
        if r["notice"] and dt.date.fromisoformat(r["notice"]) >= day: bad.append((f, "notice after the index day", r["notice"], r["index_day"])); continue
        r["complete"] = "yes" if comp.get(key) == "yes" else "no"; rows.append(r)
seen = set(); out = []
for r in rows:
    k = (r["family"], r["review"], r["code"], r["action"])
    if k in seen: bad.append(("twice", *k)); continue
    seen.add(k); out.append(r)
with open(os.path.join(HERE, "list150.csv"), "w", newline="", encoding="utf-8") as g: w = csv.DictWriter(g, F + ["complete"]); w.writeheader(); [w.writerow(r) for r in sorted(out, key=lambda r: (r["index_day"], r["family"], r["segment"], r["code"]))]
A = [r for r in out if r["complete"] == "yes" and r["action"] in ("add", "up") and r["segment"] in ("standard", "small", "large", "mid")]
print(len(out), "rows;", len(A), "added shares in complete reviews on", len({r["index_day"] for r in A}), "index days; MSCI", sum(r["family"] == "MSCI" for r in A), "on", len({r["index_day"] for r in A if r["family"] == "MSCI"}), "days, FTSE", sum(r["family"] == "FTSE" for r in A), "on", len({r["index_day"] for r in A if r["family"] == "FTSE"}))
for b in bad: print("  left out:", b)
