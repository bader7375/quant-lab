"""Round 112, data: the number of shares each company has had (Yahoo's own record, from 2014-15) and its share splits / bonus shares.
python3 fetch112.py sa | us      -> <root>/r112/shares/<market>/<symbol>.json   (dates and numbers only; no price result is looked at)"""
import os, sys, json, time, glob, urllib.request
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.join(os.path.dirname(os.environ["RE_WORK"].rstrip("/")), "r112"); UA = {"User-Agent": "Mozilla/5.0"}


def get(u):
    err = None
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u if k % 2 == 0 else u.replace("query2", "query1"), headers=UA), timeout=30) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (400, 404): return None
            err = e; time.sleep(2 * (k + 1))
        except Exception as e: err = e; time.sleep(2 * (k + 1))
    raise RuntimeError(str(err))


def one(a):
    s, y, out = a; f = os.path.join(out, s + ".json")
    if os.path.exists(f): return s, "kept"
    now = int(time.time()); q = urllib.request.quote(y); rec = dict(shares=[], splits=[])
    try:
        j = get(f"https://query2.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/timeseries/{q}?symbol={q}&period1=0&period2={now}")
        for x in ((j or {}).get("timeseries") or {}).get("result") or []:
            if x.get("shares_out"): rec["shares"] = [[time.strftime("%Y-%m-%d", time.gmtime(t)), v] for t, v in zip(x["timestamp"], x["shares_out"]) if v]
        j = get(f"https://query2.finance.yahoo.com/v8/finance/chart/{q}?period1=0&period2={now}&interval=3mo&events=split"); r = ((j or {}).get("chart") or {}).get("result")
        if r: rec["splits"] = sorted([time.strftime("%Y-%m-%d", time.gmtime(v["date"] + (r[0]["meta"].get("gmtoffset") or 0))), v["numerator"], v["denominator"]] for v in ((r[0].get("events") or {}).get("splits") or {}).values())
        json.dump(rec, open(f, "w")); return s, len(rec["shares"])
    except Exception as e: return s, "ERR " + str(e)[:80]


if __name__ == "__main__":
    mk = sys.argv[1]; out = os.path.join(ROOT, "shares", mk); os.makedirs(out, exist_ok=True)
    if mk == "sa": L = [(os.path.basename(f)[:-7], os.path.basename(f)[:-4], out) for f in sorted(glob.glob(os.path.join(os.environ["RE_WORK"], "edge26/data/d/*.SR.csv")))]
    else: L = [(s, s, out) for s in json.load(open(os.path.join(os.path.dirname(ROOT), "r107", "keep111.json")))]
    t0 = time.time()
    with ThreadPoolExecutor(6) as ex: R = list(ex.map(one, L))
    n = [v for _, v in R if isinstance(v, int)]; print(f"{mk}: {len(L)} asked, {len(n)} new, {sum(v > 0 for v in n)} with share counts, {sum(v == 'kept' for _, v in R)} kept, errors: {[x for x in R if str(x[1]).startswith('ERR')][:5]}, {time.time()-t0:.0f} s")
