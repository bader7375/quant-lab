"""Round 132, data: what US companies filed with their regulator, with the day it arrived. Official and free (sec.gov). Dates and figures only; no share price result is looked at here.
python3 filings132.py tickers       ticker -> company number                                       python3 filings132.py bulk       the two nightly archives (accounts as data; list of all filings)
python3 filings132.py bosses        quarterly tables of forms 3, 4 and 5 (2006 on)                 python3 filings132.py parse      -> <root>/r132/<accounts|days|bosses>.pkl, only companies of the list
python3 filings132.py splits        share splits of the list (Yahoo)"""
import os, sys, json, time, zipfile, io, pickle, urllib.request, datetime as dt, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(os.environ["RE_WORK"].rstrip("/")); ROOT = os.path.join(TOP, "r132"); RAW = os.path.join(ROOT, "raw"); UA = {"User-Agent": "research-script/1.0", "Accept-Encoding": "identity"}
U = {"tickers.json": "https://www.sec.gov/files/company_tickers.json", "companyfacts.zip": "https://www.sec.gov/Archives/edgar/daily-index/xbrl/companyfacts.zip", "submissions.zip": "https://www.sec.gov/Archives/edgar/daily-index/bulkdata/submissions.zip"}
Q = "https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{}q{}_form345.zip"
FLOW = dict(rev=["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueGoodsNet", "RevenuesNetOfInterestExpense", "SalesRevenueServicesNet"], cogs=["CostOfRevenue", "CostOfGoodsAndServicesSold", "CostOfGoodsSold", "CostOfServices"], gp=["GrossProfit"], ni=["NetIncomeLoss", "ProfitLoss", "NetIncomeLossAvailableToCommonStockholdersBasic"],
            cfo=["NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"], capex=["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets", "PaymentsToAcquireOtherPropertyPlantAndEquipment"], rd=["ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"], buy=["PaymentsForRepurchaseOfCommonStock", "PaymentsForRepurchaseOfEquity"],
            iss=["ProceedsFromIssuanceOfCommonStock", "ProceedsFromIssuanceOrSaleOfEquity"], div=["PaymentsOfDividendsCommonStock", "PaymentsOfDividends"], shd=["WeightedAverageNumberOfDilutedSharesOutstanding", "WeightedAverageNumberOfShareOutstandingBasicAndDiluted", "WeightedAverageNumberOfSharesOutstandingBasic"], eps=["EarningsPerShareDiluted", "EarningsPerShareBasicAndDiluted", "EarningsPerShareBasic"])
STOCK = dict(assets=["Assets"], equity=["StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"], cover=["EntityCommonStockSharesOutstanding"], out=["CommonStockSharesOutstanding"])


def get(u, path=None, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120) as r:
                if path is None: return r.read()
                with open(path + ".part", "wb") as f:
                    while True:
                        b = r.read(1 << 20)
                        if not b: break
                        f.write(b)
                os.replace(path + ".part", path); return path
        except urllib.error.HTTPError as e:
            if e.code in (403, 404): return e.code
            time.sleep(5 * (k + 1))
        except Exception: time.sleep(5 * (k + 1))
    return None


def mine():
    """symbol of the price list -> company number (today's ticker)."""
    T = {v["ticker"].upper(): v["cik_str"] for v in json.load(open(f"{RAW}/tickers.json")).values()}; L = json.load(open(os.path.join(TOP, "r131", "syms.json"))); return {s: T[s.upper()] for s in L if s.upper() in T}


def one_company(a):
    """every wanted figure with the day it was filed: (filed, name, rank of the tag, start, end, value, filing number)."""
    cik, = a; Z = zipfile.ZipFile(f"{RAW}/companyfacts.zip")
    try: j = json.loads(Z.read(f"CIK{cik:010d}.json"))
    except KeyError: return cik, None
    o = []
    for want in (FLOW, STOCK):
        for name, tags in want.items():
            for p, tag in enumerate(tags):
                x = (j["facts"].get("us-gaap") or {}).get(tag) or (j["facts"].get("dei") or {}).get(tag)
                for unit, L in ((x or {}).get("units") or {}).items():
                    if unit not in ("USD", "shares", "USD/shares"): continue
                    o += [(e["filed"], name, p, e.get("start") or "", e["end"], float(e["val"]), e["accn"]) for e in L if e.get("filed") and e.get("val") is not None]
    d = pd.DataFrame(o, columns=["filed", "name", "p", "start", "end", "val", "accn"])
    for c in ("filed", "start", "end"): d[c] = pd.to_datetime(d[c], errors="coerce")
    return cik, d.drop_duplicates()


def one_days(a):
    """days and times of the results announcements (8-K, item 2.02)."""
    cik, = a; Z = zipfile.ZipFile(f"{RAW}/submissions.zip"); o = []
    try: j = json.loads(Z.read(f"CIK{cik:010d}.json"))
    except KeyError: return cik, None, None
    B = [j["filings"]["recent"]] + [json.loads(Z.read(f["name"])) for f in j["filings"].get("files") or [] if f["name"] in Z.namelist()]
    for b in B: o += [t for f, i, t in zip(b["form"], b["items"], b["acceptanceDateTime"]) if f.startswith("8-K") and "2.02" in (i or "")]
    return cik, sorted(o), j.get("sic")


def parse():
    M = mine(); C = sorted(set(M.values())); t0 = time.time(); print(len(M), "shares matched,", len(C), "companies")
    with ProcessPoolExecutor(4) as ex: A = {c: d for c, d in ex.map(one_company, [(c,) for c in C], chunksize=16) if d is not None and len(d)}
    pickle.dump(A, open(f"{ROOT}/accounts.pkl", "wb"), protocol=4); print(len(A), "companies with accounts,", sum(len(d) for d in A.values()), f"figures, {time.time()-t0:.0f} s", flush=True)
    with ProcessPoolExecutor(4) as ex: R = [x for x in ex.map(one_days, [(c,) for c in C], chunksize=16) if x[1] is not None]
    pickle.dump(dict(days={c: d for c, d, _ in R}, sic={c: s for c, _, s in R}), open(f"{ROOT}/days.pkl", "wb"), protocol=4); print(sum(len(d) > 0 for _, d, _ in R), "companies with results days,", sum(len(d) for _, d, _ in R), f"days, {time.time()-t0:.0f} s", flush=True)


def one_quarter(f):
    Z = zipfile.ZipFile(f); rd = lambda n, c: pd.read_csv(Z.open(next(x for x in Z.namelist() if x.upper().endswith(n))), sep="\t", usecols=c, dtype=str, on_bad_lines="skip")
    S = rd("SUBMISSION.TSV", ["ACCESSION_NUMBER", "FILING_DATE", "ISSUERCIK", "DOCUMENT_TYPE"]); O = rd("REPORTINGOWNER.TSV", ["ACCESSION_NUMBER", "RPTOWNERCIK", "RPTOWNER_RELATIONSHIP"]); T = rd("NONDERIV_TRANS.TSV", ["ACCESSION_NUMBER", "TRANS_DATE", "TRANS_CODE", "TRANS_SHARES", "TRANS_PRICEPERSHARE"]); T = T[T.TRANS_CODE.isin(["P", "S"])]
    O = O[O.RPTOWNER_RELATIONSHIP.fillna("").str.contains("Officer|Director", case=False)].drop_duplicates("ACCESSION_NUMBER"); d = T.merge(S, on="ACCESSION_NUMBER").merge(O, on="ACCESSION_NUMBER"); d = d[d.DOCUMENT_TYPE.isin(["4", "4/A", "5"])]
    return pd.DataFrame(dict(cik=pd.to_numeric(d.ISSUERCIK, errors="coerce"), who=pd.to_numeric(d.RPTOWNERCIK, errors="coerce"), filed=pd.to_datetime(d.FILING_DATE, errors="coerce", format="mixed"), day=pd.to_datetime(d.TRANS_DATE, errors="coerce", format="mixed"), code=d.TRANS_CODE, usd=pd.to_numeric(d.TRANS_SHARES, errors="coerce") * pd.to_numeric(d.TRANS_PRICEPERSHARE, errors="coerce")))


def bosses():
    os.makedirs(f"{RAW}/bosses", exist_ok=True); J = [(y, q) for y in range(2006, 2027) for q in range(1, 5) if (y, q) <= (2026, 4)]; t0 = time.time()
    def one(a): p = f"{RAW}/bosses/{a[0]}q{a[1]}.zip"; return a, (p if os.path.exists(p) else get(Q.format(*a), p))
    with ThreadPoolExecutor(3) as ex: R = list(ex.map(one, J))
    fs = [p for _, p in R if isinstance(p, str)]; print(len(fs), "quarters,", [a for a, p in R if not isinstance(p, str)], f"{time.time()-t0:.0f} s"); K = set(mine().values())
    with ProcessPoolExecutor(4) as ex: d = pd.concat(list(ex.map(one_quarter, fs)), ignore_index=True)
    d = d[d.cik.isin(K) & d.filed.notna() & d.who.notna()]; d.to_pickle(f"{ROOT}/bosses.pkl"); print(len(d), "trades of officers and directors,", d.cik.nunique(), "companies", d.filed.min(), d.filed.max(), dict(d.code.value_counts()), f"{time.time()-t0:.0f} s")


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
    if w == "tickers": print(get(U["tickers.json"], f"{RAW}/tickers.json"))
    elif w == "bulk":
        for n in ("companyfacts.zip", "submissions.zip"): t = time.time(); r = get(U[n], f"{RAW}/{n}"); print(n, r if not isinstance(r, str) else f"{os.path.getsize(r)/1e6:.0f} MB, {time.time()-t:.0f} s", flush=True)
    else: dict(parse=parse, bosses=bosses, splits=splits)[w]()
