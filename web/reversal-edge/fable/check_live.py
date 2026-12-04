"""Check the Fable view's copy of the live plan against the live list itself (the live terminal's ml/latest, read only).
The Fable refresh runs its own copy of the live pipeline, so on a rare day the two could differ (round 71: a model refit can move a
gate that sits near its edge). This prints one line; when they differ, the live list is the one that counts.
Usage: python3 check_live.py <work folder>/fable/fable_latest.json <saved live ml/latest .json>"""
import sys, json

F, L = (json.load(open(p)) for p in sys.argv[1:3])
fa, la = F.get("asof"), L.get("date")
if fa != la:
    print(f"Live list check: not compared (the live list is for the {la} close, the Fable view for the {fa} close)."); sys.exit(0)
bk = (L.get("opt7") or {}).get("book")
if not bk:
    print(f"Live list check: not compared (the live list for {la} has no plan book)."); sys.exit(0)
lv = F.get("live") or {}
fab = dict(buys=sorted(b["sym"] for b in lv.get("buys", [])), sells=sorted(p["sym"] for p in lv.get("due", [])), held=sorted(p["sym"] for p in lv.get("held", [])))
liv = dict(buys=sorted(t["sym"] for t in bk.get("today", []) if t.get("act") == "buy"), sells=sorted(p["sym"] for p in bk.get("due", [])),
           held=sorted(p["sym"] for p in bk.get("held", [])))
show = lambda x: ", ".join(x) or "none"
if fab == liv:
    print(f"Live list check ({la} close): the Fable view matches your live list (buy {show(liv['buys'])}; sell {show(liv['sells'])}; held {show(liv['held'])}).")
else:
    diff = "; ".join(f"{k}: live list {show(liv[k])}, Fable view {show(fab[k])}" for k in ("buys", "sells", "held") if fab[k] != liv[k])
    print(f"Live list check ({la} close): DIFFERENT. {diff}. Your live list is the one that counts.")
