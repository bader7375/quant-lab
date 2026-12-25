"""Round 132, data: what US companies filed with their regulator, with the day it arrived. Official and free: data.sec.gov, at most seven requests a second, a generic client name. Dates and figures only; no share price result is looked at here.
python3 filings132.py who        6,439 companies that filed accounts lately: tickers, industry, times of the results announcements         python3 filings132.py accounts    the wanted figures of the matched companies
python3 filings132.py parse      -> <root>/r132/<accounts|days>.pkl                                                                          python3 filings132.py splits      share splits of the list (Yahoo)"""
import os, sys, json, time, gzip, pickle, urllib.request, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(os.environ["RE_WORK"].rstrip("/")); ROOT = os.path.join(TOP, "r132"); RAW = os.path.join(ROOT, "raw"); UA = {"User-Agent": "research-script/1.0", "Accept-Encoding": "identity"}
FLOW = dict(rev=["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueGoodsNet", "RevenuesNetOfInterestExpense", "SalesRevenueServicesNet"], cogs=["CostOfRevenue", "CostOfGoodsAndServicesSold", "CostOfGoodsSold", "CostOfServices"], gp=["GrossProfit"], ni=["NetIncomeLoss", "ProfitLoss", "NetIncomeLossAvailableToCommonStockholdersBasic"],
            cfo=["NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"], capex=["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets", "PaymentsToAcquireOtherPropertyPlantAndEquipment"], rd=["ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"], buy=["PaymentsForRepurchaseOfCommonStock", "PaymentsForRepurchaseOfEquity"],
            iss=["ProceedsFromIssuanceOfCommonStock", "ProceedsFromIssuanceOrSaleOfEquity"], div=["PaymentsOfDividendsCommonStock", "PaymentsOfDividends"], shd=["WeightedAverageNumberOfDilutedSharesOutstanding", "WeightedAverageNumberOfShareOutstandingBasicAndDiluted", "WeightedAverageNumberOfSharesOutstandingBasic"], eps=["EarningsPerShareDiluted", "EarningsPerShareBasicAndDiluted", "EarningsPerShareBasic"])
STOCK = dict(assets=["Assets"], equity=["StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"], cover=["EntityCommonStockSharesOutstanding"], out=["CommonStockSharesOutstanding"])


class Pace:
    """never more than `n` requests a second, whoever asks (the service allows ten)."""
    def __init__(self, n): import threading; self.gap, self.next, self.lock = 1 / n, 0., threading.Lock()
    def wait(self):
        with self.lock: t = max(time.time(), self.next); self.next = t + self.gap
        time.sleep(max(0, t - time.time()))


PACE = Pace(7); EXTRA = ["OperatingIncomeLoss", "InterestExpense", "Liabilities", "LongTermDebt", "LongTermDebtNoncurrent", "CashAndCashEquivalentsAtCarryingValue", "InventoryNet", "AccountsReceivableNetCurrent", "AssetsCurrent", "LiabilitiesCurrent", "DepreciationDepletionAndAmortization", "IncomeTaxExpenseBenefit", "SellingGeneralAndAdministrativeExpense", "Goodwill", "EntityPublicFloat"]
WANT = sorted({t for d in (FLOW, STOCK) for L in d.values() for t in L} | set(EXTRA))


def ask(u, tries=4):
    for k in range(tries):
        PACE.wait()
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=dict(UA, **{"Accept-Encoding": "gzip"})), timeout=60) as r: b = r.read(); return json.loads(gzip.decompress(b) if r.headers.get("Content-Encoding") == "gzip" else b)
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            if e.code in (403, 429): time.sleep(30 * (k + 1))
        except Exception: time.sleep(5 * (k + 1))
    return "failed"


def save(p, x):
    with gzip.open(p + ".part", "wt") as f: json.dump(x, f)
    os.replace(p + ".part", p)


rd = lambda p: json.load(gzip.open(p, "rt"))


def who():
    """one small file a company: tickers, industry code, times of the results announcements."""
    os.makedirs(f"{RAW}/who", exist_ok=True); N = json.load(open(f"{RAW}/filers.json")); L = [int(c) for c in N if not os.path.exists(f"{RAW}/who/{int(c)}.gz")]; t0 = time.time(); n = [0, 0]
    def one(c):
        j = ask(f"https://data.sec.gov/submissions/CIK{c:010d}.json"); n[0] += 1
        if n[0] % 500 == 0: print(n[0], "of", len(L), f"{time.time()-t0:.0f} s", flush=True)
        if j in (None, "failed"): n[1] += 1; return
        r = j["filings"]["recent"]; save(f"{RAW}/who/{c}.gz", dict(cik=c, name=j.get("name"), tickers=j.get("tickers") or [], exchanges=j.get("exchanges") or [], sic=j.get("sic"), sicd=j.get("sicDescription"), cat=j.get("category"), t=[t for f, i, t in zip(r["form"], r["items"], r["acceptanceDateTime"]) if f.startswith("8-K") and "2.02" in (i or "")], first=min(r["filingDate"], default=None), more=[(f["name"], f["filingFrom"], f["filingTo"]) for f in j["filings"].get("files") or []]))
    with ThreadPoolExecutor(4) as ex: list(ex.map(one, L))
    print(len(L), "asked,", n[1], f"without an answer, {time.time()-t0:.0f} s")


def mine():
    """symbol of the price list -> company number (today's ticker, as the company's own record gives it)."""
    f = f"{ROOT}/match.json"
    if not os.path.exists(f):
        L = set(json.load(open(os.path.join(TOP, "r131", "syms.json")))); T = {}
        for p in sorted(os.listdir(f"{RAW}/who")):
            if p.endswith(".gz"):
                w = rd(f"{RAW}/who/{p}")
                for t in w["tickers"]:
                    if t.upper() in L: T.setdefault(t.upper(), []).append(w["cik"])
        json.dump({k: v[0] for k, v in T.items()}, open(f, "w")); print(len(T), "of", len(L), "shares found,", sum(len(v) > 1 for v in T.values()), "with two companies")
    return json.load(open(f))


def accounts():
    """the wanted figures of every matched company, and older results days where the first page does not reach back."""
    os.makedirs(f"{RAW}/facts", exist_ok=True); os.makedirs(f"{RAW}/more", exist_ok=True); C = sorted(set(mine().values())); L = [c for c in C if not os.path.exists(f"{RAW}/facts/{c}.gz")]; t0 = time.time(); n = [0, 0, 0]
    def one(c):
        j = ask(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json"); n[0] += 1
        if n[0] % 300 == 0: print(n[0], "of", len(L), f"{time.time()-t0:.0f} s", flush=True)
        if j == "failed": n[1] += 1; return
        F = (j or {}).get("facts") or {}; save(f"{RAW}/facts/{c}.gz", {t: x["units"] for k in ("us-gaap", "dei") for t, x in (F.get(k) or {}).items() if t in WANT or t in ("EntityCommonStockSharesOutstanding",)})
    def old(c):
        w = rd(f"{RAW}/who/{c}.gz"); q = [m for m in w["more"] if m[2] >= "2009-01-01"]
        if not q or os.path.exists(f"{RAW}/more/{c}.gz"): return
        o = []
        for m in q:
            r = ask("https://data.sec.gov/submissions/" + m[0])
            if r in (None, "failed"): n[2] += 1; return
            o += [t for f, i, t in zip(r["form"], r["items"], r["acceptanceDateTime"]) if f.startswith("8-K") and "2.02" in (i or "")]
        save(f"{RAW}/more/{c}.gz", o)
    with ThreadPoolExecutor(4) as ex: list(ex.map(one, L)); print(len(L), "companies asked,", n[1], f"failed, {time.time()-t0:.0f} s", flush=True); list(ex.map(old, C))
    print("older results days,", n[2], f"failed, {time.time()-t0:.0f} s")


def one_company(a):
    """every wanted figure with the day it was filed: (filed, name, rank of the tag, start, end, value, filing number)."""
    cik, = a; p = f"{RAW}/facts/{cik}.gz"
    if not os.path.exists(p): return cik, None
    j = rd(p); o = []
    for want in (FLOW, STOCK):
        for name, tags in want.items():
            for p, tag in enumerate(tags):
                for unit, L in (j.get(tag) or {}).items():
                    if unit not in ("USD", "shares", "USD/shares"): continue
                    o += [(e["filed"], name, p, e.get("start") or "", e["end"], float(e["val"]), e["accn"]) for e in L if e.get("filed") and e.get("val") is not None]
    d = pd.DataFrame(o, columns=["filed", "name", "p", "start", "end", "val", "accn"])
    for c in ("filed", "start", "end"): d[c] = pd.to_datetime(d[c], errors="coerce")
    return cik, d.drop_duplicates()


def one_days(a):
    """days and times of the results announcements (8-K, item 2.02)."""
    cik, = a; p = f"{RAW}/who/{cik}.gz"
    if not os.path.exists(p): return cik, None, None
    w = rd(p); m = f"{RAW}/more/{cik}.gz"; return cik, sorted(set(w["t"]) | set(rd(m) if os.path.exists(m) else [])), w["sic"]


def parse():
    M = mine(); C = sorted(set(M.values())); t0 = time.time(); print(len(M), "shares matched,", len(C), "companies")
    with ProcessPoolExecutor(4) as ex: A = {c: d for c, d in ex.map(one_company, [(c,) for c in C], chunksize=16) if d is not None and len(d)}
    pickle.dump(A, open(f"{ROOT}/accounts.pkl", "wb"), protocol=4); print(len(A), "companies with accounts,", sum(len(d) for d in A.values()), f"figures, {time.time()-t0:.0f} s", flush=True)
    with ProcessPoolExecutor(4) as ex: R = [x for x in ex.map(one_days, [(c,) for c in C], chunksize=16) if x[1] is not None]
    pickle.dump(dict(days={c: d for c, d, _ in R}, sic={c: s for c, _, s in R}), open(f"{ROOT}/days.pkl", "wb"), protocol=4); print(sum(len(d) > 0 for _, d, _ in R), "companies with results days,", sum(len(d) for _, d, _ in R), f"days, {time.time()-t0:.0f} s", flush=True)


def splits(threads=8):
    sys.path.insert(0, os.path.join(HERE, "../r112")); import fetch112 as F; f = f"{ROOT}/splits.json"; have = json.load(open(f)) if os.path.exists(f) else {}; L = [s for s in json.load(open(os.path.join(TOP, "r131", "syms.json"))) if s not in have]; t0 = time.time(); bad = []

    def one(s):
        q = urllib.request.quote(s)
        try: j = F.get(f"https://query2.finance.yahoo.com/v8/finance/chart/{q}?period1=0&period2={int(time.time())}&interval=3mo&events=split")
        except Exception as e: bad.append(s); return
        r = ((j or {}).get("chart") or {}).get("result"); have[s] = sorted([time.strftime("%Y-%m-%d", time.gmtime(v["date"] + (r[0]["meta"].get("gmtoffset") or 0))), v["numerator"], v["denominator"]] for v in ((r[0].get("events") or {}).get("splits") or {}).values()) if r else []
    with ThreadPoolExecutor(threads) as ex: list(ex.map(one, L))
    json.dump(have, open(f, "w")); print(len(L), "asked,", len(bad), "failed,", sum(len(v) > 0 for v in have.values()), "with splits,", f"{time.time()-t0:.0f} s")


if __name__ == "__main__":
    os.makedirs(RAW, exist_ok=True); w = sys.argv[1]
    dict(who=who, accounts=accounts, parse=parse, splits=splits)[w]()
