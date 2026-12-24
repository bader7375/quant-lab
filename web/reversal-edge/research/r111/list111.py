"""Round 111, step 1: every US-listed share in Yahoo's public lists, with its sector. Symbols, names and today's trading only: no price history, no rule.
python3 list111.py     -> <work>/../r107/list111.json"""
import os, json, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
OUT = os.path.join(os.path.dirname(os.environ["RE_WORK"]), "r107", "list111.json"); UA = {"User-Agent": "Mozilla/5.0"}
SECT = {"ms_basic_materials": "materials", "ms_communication_services": "communication", "ms_consumer_cyclical": "consumer cyclical", "ms_consumer_defensive": "consumer defensive", "ms_energy": "energy", "ms_financial_services": "financial", "ms_healthcare": "health care", "ms_industrials": "industrials", "ms_real_estate": "real estate", "ms_technology": "technology", "ms_utilities": "utilities"}
LISTS = ["most_actives", "day_gainers", "day_losers", "growth_technology_stocks", "undervalued_large_caps", "undervalued_growth_stocks", "aggressive_small_caps", "small_cap_gainers", "most_shorted_stocks", "most_active_penny_stocks", "most_active_small_caps", "most_institutionally_bought_large_cap_stocks", "most_institutionally_held_large_cap_stocks", "recent_52_week_highs", "recent_52_week_lows", "portfolio_actions_most_added", "portfolio_actions_most_deleted", "top_stocks_owned_by_goldman_sachs"] + list(SECT)
US = {"NMS", "NYQ", "NGM", "NCM", "ASE"}


def page(scr, start, count=250):
    u = f"https://query1.finance.yahoo.com/v1/finance/screener/predefined/saved?formatted=false&lang=en-US&region=US&scrIds={scr}&count={count}&start={start}"
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u if k % 2 == 0 else u.replace("query1", "query2"), headers=UA), timeout=30) as r: return json.load(r)["finance"]["result"][0]
        except urllib.error.HTTPError as e:
            if e.code in (400, 404): return {}
            time.sleep(2 * (k + 1))
        except Exception: time.sleep(2 * (k + 1))
    return {}


def whole(scr):
    o, st, tot = [], 0, None
    while True:
        r = page(scr, st); q = r.get("quotes") or []; tot = r.get("total", tot); o += q; st += len(q)
        if not q or st >= (tot or 0): break
        time.sleep(.3)
    return scr, tot, o


if __name__ == "__main__":
    Z = {}
    with ThreadPoolExecutor(3) as ex: R = list(ex.map(whole, LISTS))
    for scr, tot, q in R:
        print(f"{scr:46s} {len(q):5d} of {tot}")
        for x in q:
            if x.get("quoteType") != "EQUITY" or x.get("exchange") not in US: continue
            z = Z.setdefault(x["symbol"], dict(name=x.get("longName") or x.get("shortName") or "", ex=x["exchange"], first=x.get("firstTradeDateMilliseconds"), px=x.get("regularMarketPrice"), vol=x.get("averageDailyVolume3Month"), cap=x.get("marketCap"), sector=None))
            if scr in SECT: z["sector"] = SECT[scr]
    json.dump(Z, open(OUT, "w")); mine = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../fable/us100_symbols.json")))
    print(f"{len(Z)} US-listed shares; {sum(s in Z for s in mine)} of my {len(mine)} are among them; with a sector: {sum(z['sector'] is not None for z in Z.values())}"); print("mine but not in Yahoo's lists:", " ".join(s for s in mine if s not in Z)[:900])
