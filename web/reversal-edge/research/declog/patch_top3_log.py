"""Patch daily/top3.py (the live copy and the Hold Edge copy) for the decision log (2026-12-23): one line under the plan book line,
plus a check line after a machine reset. Usage: python3 patch_top3_log.py <top3.py>"""
import sys
p = sys.argv[1]; s = open(p).read()
old = '''        if len(keep):\n'''
assert s.count(old) == 1, s.count(old)
s = s.replace(old, '''        if ST.get("log"):   # 2026-12-23: the decision log (planbook.apply_log)
            L += ["", "Held positions come from the **decision log** (daily/decisions.json): once the list shows a buy it stays fixed until its sale, so data revisions can no longer add or drop a position."]
            if ST.get("log_check"): L += ["", f"**Check against your account:** {', '.join(ST['log_check'])} (re-derived from the data after a machine reset; the log did not have them)."]
            if ST.get("log_miss"): L += ["", f"Not in today's data (still in the log): {', '.join(ST['log_miss'])}."]
''' + old)
open(p, "w").write(s); print("patched", p)
