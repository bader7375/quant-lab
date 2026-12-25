"""Round 133, data: the whole list of filings of every matched company (form, minute of arrival, items), from the official service data.sec.gov, at most seven requests a second.
python3 filings133.py fetch       -> <root>/r132/raw/lists/<company>.gz            python3 filings133.py pack      -> <root>/r133/reports.pkl: company -> arrival times of 8-K, 10-Q, 10-K and of results"""
import os, sys, json, time, pickle, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../r132"))
import filings132 as R
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
OUT = f"{R.RAW}/lists"; ROOT = os.path.join(R.TOP, "r133")


def fetch():
    os.makedirs(OUT, exist_ok=True); L = [c for c in sorted(set(R.mine().values())) if not os.path.exists(f"{OUT}/{c}.gz")]; t0 = time.time(); n = [0, 0]
    def one(c):
        j = R.ask(f"https://data.sec.gov/submissions/CIK{c:010d}.json"); n[0] += 1
        if n[0] % 300 == 0: print(n[0], "of", len(L), f"{time.time()-t0:.0f} s", flush=True)
        if j in (None, "failed"): n[1] += 1; return
        B = [j["filings"]["recent"]]
        for f in j["filings"].get("files") or []:
            if f["filingTo"] >= "2004-08-01":
                r = R.ask("https://data.sec.gov/submissions/" + f["name"])
                if r in (None, "failed"): n[1] += 1; return
                B.append(r)
        R.save(f"{OUT}/{c}.gz", [[f, t, i or ""] for b in B for f, t, i in zip(b["form"], b["acceptanceDateTime"], b["items"]) if t >= "2004-08-01"])
    with ThreadPoolExecutor(4) as ex: list(ex.map(one, L))
    print(len(L), "companies asked,", n[1], f"failed, {time.time()-t0:.0f} s")


def one_pack(c):
    f = f"{OUT}/{c}.gz"
    if not os.path.exists(f): return c, None
    L = R.rd(f); k = {"8-K": 0, "10-Q": 1, "10-K": 2}; o = sorted((t, k[a.split("/")[0]], "2.02" in i) for a, t, i in L if a in ("8-K", "10-Q", "10-K")); return c, (pd.DatetimeIndex([x[0] for x in o]).tz_localize(None).values.astype("datetime64[s]"), np.array([x[1] for x in o], "int8"), np.array([x[2] for x in o], bool)) if o else None


def pack():
    os.makedirs(ROOT, exist_ok=True); C = sorted(set(R.mine().values()))
    with ProcessPoolExecutor(3) as ex: D = {c: x for c, x in ex.map(one_pack, C, chunksize=32) if x is not None}
    pickle.dump(D, open(f"{ROOT}/reports.pkl", "wb"), protocol=4); print(len(D), "companies,", sum(len(x[0]) for x in D.values()), "reports,", sum(int(x[2].sum()) for x in D.values()), "results announcements; by form", np.bincount(np.concatenate([x[1] for x in D.values()])))


if __name__ == "__main__": dict(fetch=fetch, pack=pack)[sys.argv[1]]()
