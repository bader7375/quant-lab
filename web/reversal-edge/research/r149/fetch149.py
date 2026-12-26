"""Round 149: the outside list of free-share days. Yahoo's list of share splits (free shares are written there as 3:2, 5:4 ...) for every Saudi share of the price file. One small request a share.
python3 fetch149.py <out.json>      -> {code: [[day, new shares for one old one], ...]}. Nothing about prices is kept."""
import os, sys, json, time, concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "edge26")); sys.path.insert(0, os.path.join(HERE, "..", "r147"))
import yf
from back147 import WORK
import pickle


def one(s):
    for a in range(3):
        try:
            r = yf.chart(s + ".SR", f"period1=0&period2={int(time.time()) + 86400}&interval=3mo&events=split")["chart"]["result"][0]; off = r["meta"].get("gmtoffset") or 10800
            return s, sorted([time.strftime("%Y-%m-%d", time.gmtime(v["date"] + off)), v["numerator"] / v["denominator"]] for v in ((r.get("events") or {}).get("splits") or {}).values())
        except Exception as e: err = repr(e)[:90]; time.sleep(2 * (a + 1))
    return s, err


if __name__ == "__main__":
    cols = [str(c) for c in pickle.load(open(os.path.join(WORK, "r100_snapshot.pkl"), "rb"))["cols"]]; cols = [c for c in cols if c.isdigit()]; t0 = time.time()
    with cf.ThreadPoolExecutor(3) as ex: R = dict(ex.map(one, cols))
    bad = {k: v for k, v in R.items() if isinstance(v, str)}; good = {k: v for k, v in R.items() if not isinstance(v, str)}; json.dump(good, open(sys.argv[1], "w")); ev = [d for v in good.values() for d, _ in v]
    print(len(cols), "shares asked;", len(good), "answered;", len(ev), "events;", round(time.time() - t0), "s; no answer:", dict(list(bad.items())[:5])); print({y: sum(d[:4] == y for d in ev) for y in sorted({d[:4] for d in ev})})
