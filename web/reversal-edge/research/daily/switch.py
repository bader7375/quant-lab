"""Switch the live Z score strategy (2026-12-04, the user: "Let's name the current strategy (bader strategy) and we can go back to whenever
we want"). Strategies live in settings.json "strategies" (Bader strategy = "bader", Strategy A = "A"); "periods" records which strategy
governed which signal closes, so the plan book replays each period with its own rule and positions keep the size they were bought with.

Usage: python3 switch.py <strategy key> [first signal close it governs, YYYY-MM-DD; default: the last close in the export]
Example: python3 switch.py bader        -> the Bader strategy governs signals from the last close on (its buys start at the next open)
Then rebuild the list for that close: cd ../r27 && PICK=C python3 final27.py && cp today27.json ../ml26/today.json, then
cd ../daily && python3 top3.py && python3 us_signal.py && python3 us30_signal.py, and write today27.json to the terminal database."""
import os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(H, "settings.json")
s = json.load(open(P)); keys = sorted((s.get("strategies") or {}).keys())
if len(sys.argv) < 2 or sys.argv[1] not in keys: sys.exit(f"usage: python3 switch.py <{'|'.join(keys)}> [YYYY-MM-DD]")
key = sys.argv[1]
f = sys.argv[2] if len(sys.argv) > 2 else json.load(open(os.path.join(os.path.dirname(H), "r27", "today27.json")))["date"]
per = [p for p in s.get("periods", []) if p[1] < f] + [[key, f]]
s.update(strategy=key, periods=per, z_size=s["strategies"][key]["size"])
open(P, "w").write(json.dumps(s, indent=1) + "\n")
print(f"live strategy: {s['strategies'][key]['name']} for signals from the {f} close; periods: {per}")
