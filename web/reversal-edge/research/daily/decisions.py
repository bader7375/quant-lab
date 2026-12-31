"""Decision log editor (2026-12-23). The daily list writes daily/decisions.json itself; use this only to match it to your account.
  python3 decisions.py                                   show the log
  python3 decisions.py remove <code> [signal date]       a listed buy you did not make (kept under "removed")
  python3 decisions.py add <code> <signal close YYYY-MM-DD> <size, e.g. 0.025> [strategy key: A or bader]
                                                         a buy you made that the log lacks (bought at the open after that close)
Then rebuild the list: cd ../r27 && PICK=C python3 final27.py && cp today27.json ../ml26/today.json && cd ../daily && python3 top3.py"""
import os, sys, json
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "decisions.json")
L = json.load(open(P)); a = sys.argv[1:]
if not a:
    print(f"log through the {L.get('through')} close")
    for p in L["positions"]: print(f"  {p['sym']}  signal {p['signal']}  size {100 * float(p['w']):g}%  {p.get('strat', '')}  hold {p.get('hold', 40)}  ({p.get('src', '')})")
    for p in L.get("removed", []): print(f"  removed: {p['sym']} signal {p['signal']}")
    sys.exit()
if a[0] == "remove" and len(a) >= 2:
    m = [p for p in L["positions"] if p["sym"] == a[1] and (len(a) < 3 or p["signal"] == a[2])]
    if not m: sys.exit(f"no entry for {a[1]}")
    L["positions"] = [p for p in L["positions"] if p not in m]; L.setdefault("removed", []).extend(m)
elif a[0] == "add" and len(a) >= 4:
    L["positions"].append(dict(sym=a[1], signal=a[2], w=float(a[3]), strat=a[4] if len(a) > 4 else "A", hold=40, src="added by hand"))
else: sys.exit(__doc__)
tmp = P + ".tmp"; open(tmp, "w").write(json.dumps(L, indent=1, ensure_ascii=False) + "\n"); os.replace(tmp, P); print("saved", P)
