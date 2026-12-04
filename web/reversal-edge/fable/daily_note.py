"""The daily refresh's message, read straight from the export files, so no price, pick or date is retyped by hand.
Usage: python3 daily_note.py <work folder>     (reads <work>/fable/fable_latest.json and <work>/fable/us/us_latest.json)"""
import os, sys, json, datetime as dt

W = sys.argv[1]
def load(*p):
    try: return json.load(open(os.path.join(W, "fable", *p)))
    except FileNotFoundError: return None
day = lambda s: dt.date.fromisoformat(s).strftime("%a %-d %b")
names = lambda xs: ", ".join(f"{x['sym']} {x.get('name', '')[:22]}".strip() for x in xs) or "none"
syms = lambda xs: ", ".join(x["sym"] for x in xs) or "none"
wx = lambda w: f"{w['state'][0].upper() + w['state'][1:]} (momentum {w['ms']:+.2f})"
F, U = load("fable_latest.json"), load("us", "us_latest.json")
L = ["| | Prices to | Orders for | Weather | Buy | Sell | Held |", "|---|---|---|---|---|---|---|"]
if F:
    when = [f"{day(F['asof'])} close" + (" (not the newest)" if F.get("stale") else ""), f"{day(F['day'])}, 10:00 open", wx(F["weather"])]
    for k, (lab, b) in enumerate((("Saudi, your live plan", F["live"]), ("Saudi, Fable swing (paper)", F["swing"]["book"]), ("Saudi, ladder (paper)", F["fable"]))):
        L.append(f"| {lab} | " + (" | ".join(when) if k == 0 else " | | ") + f" | {names(b['buys'])} | {names(b['due'])} | {syms(b['held'])} |")
if U:
    b = U["swing"]["book"]; opn = " (already open)" if U.get("opened") else ""
    L.append(f"| US 200 swing (paper) | {day(U['asof'])} close{' (not the newest)' if U.get('stale') else ''} | {day(U['day'])}, 9:30 New York open{opn} | {wx(U['weather'])} | "
             f"{names(b['buys'])} | {names(b['due'])} | {syms(b['held'])} |")
if not (F or U): L = ["No export files found."]
print("\n".join(L))
