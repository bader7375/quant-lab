"""Round 114 data: the splits and distributions of every fund (Yahoo events). python3 events114.py <folder>"""
import os, sys, json, time, datetime as dt
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../edge26")); import yf
out = sys.argv[1]
def one(s):
    for k in range(3):
        try:
            r = yf.chart(s, f"period1=0&period2={int(time.time())+86400}&interval=3mo&events=div%2Csplit")["chart"]["result"][0]; e = r.get("events") or {}; off = r["meta"].get("gmtoffset", 0); d = lambda t: dt.datetime.utcfromtimestamp(t + off).strftime("%Y-%m-%d")
            return s, dict(split=sorted([d(v["date"]), v["numerator"] / v["denominator"]] for v in (e.get("splits") or {}).values()), div=sorted([d(v["date"]), v["amount"]] for v in (e.get("dividends") or {}).values()))
        except Exception as x: err = str(x)[:60]; time.sleep(2 * (k + 1))
    return s, dict(error=err)
S = [f[:-4] for f in sorted(os.listdir(os.path.join(out, "price")))]
with ThreadPoolExecutor(3) as ex: R = dict(ex.map(one, S))
json.dump(R, open(os.path.join(out, "events.json"), "w")); print(len(R), "funds;", sum("error" in v for v in R.values()), "errors;", "with splits:", {s: v["split"] for s, v in R.items() if v.get("split")})
