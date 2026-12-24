"""Round 112, data: the last four yearly accounts of every company (Yahoo serves no older ones), the fields fable/fundamentals.py uses.
python3 accounts112.py sa | us     -> <root>/r112/accounts/<market>/<symbol>.json   (figures only; no price result is looked at)"""
import os, sys, json, time, glob
from concurrent.futures import ThreadPoolExecutor
import fetch112 as F
BASE = ["OperatingRevenue", "TotalRevenue", "GrossProfit", "OperatingIncome", "NetIncome", "NetIncomeCommonStockholders", "TotalAssets", "StockholdersEquity", "TotalDebt", "LongTermDebt", "OrdinarySharesNumber", "CurrentAssets", "CurrentLiabilities", "OperatingCashFlow", "FreeCashFlow"]


def one(a):
    s, y, out = a; f = os.path.join(out, s + ".json")
    if os.path.exists(f): return "kept"
    q = F.urllib.request.quote(y); u = f"https://query2.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/timeseries/{q}?symbol={q}&type={','.join('annual' + b for b in BASE)}&period1=1420070400&period2={int(time.time())}"
    try:
        j = F.get(u); rec = {}
        for x in ((j or {}).get("timeseries") or {}).get("result") or []:
            t = x["meta"]["type"][0]; v = [y for y in (x.get(t) or []) if y and y.get("reportedValue")]
            if v: rec[t[6:]] = [[y["asOfDate"], y["reportedValue"]["raw"], y.get("currencyCode")] for y in v]
        json.dump(rec, open(f, "w")); return len(rec)
    except Exception as e: return "ERR " + str(e)[:60]


if __name__ == "__main__":
    mk = sys.argv[1]; out = os.path.join(F.ROOT, "accounts", mk); os.makedirs(out, exist_ok=True); t0 = time.time()
    if mk == "sa": L = [(os.path.basename(f)[:-7], os.path.basename(f)[:-4], out) for f in sorted(glob.glob(os.path.join(os.environ["RE_WORK"], "edge26/data/d/*.SR.csv")))]
    else: L = [(s, s, out) for s in json.load(open(os.path.join(os.path.dirname(F.ROOT), "r107", "keep111.json")))]
    with ThreadPoolExecutor(8) as ex: R = list(ex.map(one, L))
    n = [v for v in R if isinstance(v, int)]; print(f"{mk}: {len(L)} asked, {len(n)} new, {sum(v >= 8 for v in n)} with most figures, {sum(v == 0 for v in n)} without any, errors {[v for v in R if str(v).startswith('ERR')][:4]}, {time.time()-t0:.0f} s")
