"""Your real positions for the terminal's Today screen (the document plan/now), copied from your own live list.
It reads a saved copy of the live terminal's ml/latest (read only) and prints nothing but what the live book says it holds.
It never writes to the live terminal, and it changes no position: the live list stays the record.

Usage: python3 plan_now.py <saved live ml/latest .json> <work folder>/fable/fable_latest.json <out file>"""
import os, re, sys, json
HOLD = 40; KEY = {"Strategy A": "A", "Bader strategy": "bader", "Market returned": "MR"}


def build(L, *names):
    """L: the live ml/latest; names: this terminal's own files, read for the company names only. -> the plan/now document, or None when the live list has no book."""
    bk = (L.get("opt7") or {}).get("book")
    if not bk or not L.get("date") or not isinstance(bk.get("held"), list): return None
    nm = {}
    for D in names:                                                           # the company figures: one flat list, a row every len(fields) values
        n = len(D.get("fields") or []); r = D.get("rows") or []
        if n and not isinstance(r[0] if r else {}, dict): nm.update({str(r[k]): str(r[k + 1]) for k in range(0, len(r), n)})
    for D in names + (L,):                                                    # the longest name on file is the full one (some tables cut it)
        for v in D.values():
            for x in (v if isinstance(v, list) else []):
                if isinstance(x, dict) and x.get("sym") and x.get("name") and len(x["name"]) > len(nm.get(str(x["sym"]), "")): nm[str(x["sym"])] = x["name"].strip()
    nm = {k: re.sub(r"^The\s+|[\s,]+(Company|Co\.?|Corporation|Corp\.?)$", "", v) for k, v in nm.items()}
    pos = []
    for p in list(bk["held"]) + list(bk.get("due") or []):
        if not (p.get("sym") and p.get("bought") and p.get("entry") and p.get("w")): raise SystemExit(f"STOP: a holding in the live list misses its stock, buy date, price or size: {p}")
        pos.append(dict(sym=str(p["sym"]), name=nm.get(str(p["sym"]), str(p["sym"])), signal=p.get("signal"), bought=p["bought"], entry=p["entry"], w=p["w"], strat=KEY.get(p.get("strat") or bk.get("strategy"), p.get("strat") or bk.get("key") or "A"), hold=HOLD))
    return dict(v=1, asof=L["date"], through=L["date"], source="your live list", positions=sorted(pos, key=lambda p: p["bought"]))


if __name__ == "__main__":
    if len(sys.argv) != 4: raise SystemExit(__doc__)
    fin = os.path.join(os.path.dirname(sys.argv[2]), "fin_table.json"); fin = fin if os.path.exists(fin) else os.path.join(os.path.dirname(sys.argv[2]), "fin.json")
    doc = build(*[json.load(open(f)) for f in (sys.argv[1], sys.argv[2], fin) if os.path.exists(f)])
    if doc is None: raise SystemExit("plan/now: the live list has no book to copy: nothing written, the terminal keeps the positions it has")
    json.dump(doc, open(sys.argv[3], "w"), ensure_ascii=False); print(f"plan/now: {len(doc['positions'])} position(s) at the {doc['asof']} close: " + (", ".join(f"{p['sym']} {p['name'][:22]} {100 * p['w']:g}% bought {p['bought']}" for p in doc["positions"]) or "none"))
