"""Company financials for every Saudi stock (the user, 2026-12-17: "I want to extract data financialy for all the stocks latest
data"). Yahoo only: the fundamentals time series (the last 4 years, the last 5 quarters and the last 12 months), the price files and
the dividend record the live pipeline already keeps. Real data only: a figure Yahoo does not give stays empty.

Usage: RE_WORK=<work folder> python3 fundamentals.py [--fetch] [--force]
  --fetch  download what is older than 6 days (or everything with --force) into <work>/fable/fin/<code>.json
  always   build <work>/fable/fin_table.json (the terminal's fable/fin document) and <work>/fable/financials.xlsx

Figures are in Saudi riyals (a company that reports in US dollars is converted at the fixed 3.75 peg; any other currency is left
empty). Ratios use the last 12 months ("TTM") where Yahoo gives them, else the sum of the last 4 quarters, else the last year."""
import os, sys, json, glob, time, urllib.request, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.environ.get("RE_WORK") or ""
if not WORK: raise SystemExit("set RE_WORK to the work folder")
FIN = os.path.join(WORK, "fable", "fin"); D = os.path.join(WORK, "edge26", "data")
BASE = ["OperatingRevenue", "TotalRevenue", "GrossProfit", "OperatingIncome", "NetIncome", "NetIncomeCommonStockholders", "PretaxIncome",
        "NormalizedEBITDA", "NetInterestIncome", "TotalAssets", "StockholdersEquity", "TotalDebt", "CashAndCashEquivalents", "OrdinarySharesNumber",
        "CurrentAssets", "CurrentLiabilities", "OperatingCashFlow", "FreeCashFlow", "CapitalExpenditure", "CashDividendsPaid"]
TYPES = [p + b for p in ("annual", "quarterly", "trailing") for b in BASE]
URL = "https://query2.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/timeseries/{s}?symbol={s}&type={t}&period1=1577836800&period2={p2}"


def codes():
    return sorted(os.path.basename(f)[:-7] for f in glob.glob(os.path.join(D, "d", "*.SR.csv")))


def fetch(force=False):
    os.makedirs(FIN, exist_ok=True); ok = skip = bad = 0
    for c in codes():
        out = os.path.join(FIN, c + ".json")
        if not force and os.path.exists(out) and time.time() - os.path.getmtime(out) < 6 * 86400: skip += 1; continue
        url = URL.format(s=c + ".SR", t=",".join(TYPES), p2=int(time.time())); err = None
        for a in range(3):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r: j = json.load(r)
                rec = {}
                for res in j["timeseries"]["result"]:
                    t = res["meta"]["type"][0]; v = [x for x in (res.get(t) or []) if x and x.get("reportedValue")]
                    if v: rec[t] = [[x["asOfDate"], x["reportedValue"]["raw"], x.get("currencyCode")] for x in v]
                json.dump(dict(code=c, fetched=time.strftime("%Y-%m-%d %H:%M"), data=rec), open(out, "w")); ok += 1; break
            except Exception as e:
                err = e; time.sleep(3 * (a + 1))
        else: bad += 1; print("could not fetch", c, err, flush=True)
        time.sleep(0.3)
    print(f"financials: fetched {ok}, still fresh {skip}, failed {bad}", flush=True)


def names():
    nm = {}
    try:
        for s, m in json.load(open(os.path.join(WORK, "tadawul/meta.json"))).items(): nm[s] = m.get("full") or m.get("name") or s
    except Exception: pass
    try:
        for s, n in json.load(open(os.path.join(WORK, "edge26/extra_names.json"))).items(): nm.setdefault(s, n.title())
    except Exception: pass
    for f in sorted(glob.glob(os.path.join(D, "fetch_*.json")))[-1:]:
        for s, v in json.load(open(f)).items():
            if isinstance(v, dict) and v.get("name"): nm[s] = v["name"]
    return nm


def series(rec, name):
    """[(date, value in SAR)] oldest first; values in a currency other than SAR or USD are dropped."""
    out = []
    for d_, v, cur in rec.get(name, []):
        if cur in (None, "SAR"): out.append((d_, float(v)))
        elif cur == "USD": out.append((d_, float(v) * 3.75))
    return sorted(out)


def last(rec, name):
    s = series(rec, name); return (s[-1][1], s[-1][0]) if s else (None, None)


def ttm(rec, base):
    """the last 12 months: Yahoo's trailing figure, else the sum of the last 4 quarters (if they are 4 consecutive quarters), else the last year."""
    v, d_ = last(rec, "trailing" + base)
    if v is not None: return v, d_, "ttm"
    q = series(rec, "quarterly" + base)
    if len(q) >= 4:
        ds = pd.to_datetime([x[0] for x in q[-4:]])
        if (ds[-1] - ds[0]).days <= 300: return sum(x[1] for x in q[-4:]), q[-1][0], "4q"
    v, d_ = last(rec, "annual" + base); return v, d_, "year" if v is not None else None


def yoy(rec, base):
    """growth of the latest quarter against the same quarter a year earlier, and of the latest year against the year before."""
    q = series(rec, "quarterly" + base); gq = None
    if len(q) >= 5:
        d1 = pd.Timestamp(q[-1][0]); prev = [x for x in q if abs((d1 - pd.Timestamp(x[0])).days - 365) <= 20]
        if prev and prev[0][1] != 0: gq = q[-1][1] / abs(prev[0][1]) - 1 if prev[0][1] > 0 else None
    a = series(rec, "annual" + base); ga = (a[-1][1] / a[-2][1] - 1) if len(a) >= 2 and a[-2][1] > 0 else None
    return gq, ga


def table():
    cwd = os.getcwd()                                                           # the sector groups of research/strat26 (they read ../tadawul and ../edge26 from the work folder's r27)
    try:
        sys.path.insert(0, os.path.join(HERE, "..", "research", "strat26")); os.chdir(os.path.join(WORK, "r27")); from sectors import industry
    except Exception: industry = lambda s: ""
    finally: os.chdir(cwd)
    NM = names(); today = pd.Timestamp.now().normalize(); rows = []; divs = {}
    for c in codes():
        f = os.path.join(FIN, c + ".json"); rec = json.load(open(f))["data"] if os.path.exists(f) else {}
        px = pd.read_csv(os.path.join(D, "d", c + ".SR.csv"), usecols=["date", "close"]).dropna()
        if not len(px): continue
        price, pdate = float(px.close.iloc[-1]), str(px.date.iloc[-1])[:10]
        if pd.Timestamp(pdate) < today - pd.Timedelta(days=30): continue                 # no longer trading
        dv = pd.read_csv(os.path.join(D, "div", c + ".SR.csv"), parse_dates=["date"]) if os.path.exists(os.path.join(D, "div", c + ".SR.csv")) else pd.DataFrame(columns=["date", "type", "value"])
        dv = dv[(dv.type == "div") & (pd.to_numeric(dv.value, errors="coerce") > 0)].sort_values("date")
        d12 = float(dv[dv.date > pd.Timestamp(pdate) - pd.Timedelta(days=365)].value.astype(float).sum()) if len(dv) else 0.0
        divs[c] = [v for x in dv[dv.date >= pd.Timestamp(pdate) - pd.Timedelta(days=3 * 365)].itertuples() for v in (int(x.date.strftime("%Y%m%d")), round(float(x.value), 4))]
        sh, shd = last(rec, "quarterlyOrdinarySharesNumber")
        if sh is None: sh, shd = last(rec, "annualOrdinarySharesNumber")
        rev, revd, revk = ttm(rec, "OperatingRevenue")
        if rev is None: rev, revd, revk = ttm(rec, "TotalRevenue")
        ni, nid, nik = ttm(rec, "NetIncomeCommonStockholders")
        if ni is None: ni, nid, nik = ttm(rec, "NetIncome")
        oi, _, _ = ttm(rec, "OperatingIncome"); ocf, _, _ = ttm(rec, "OperatingCashFlow"); fcf, _, _ = ttm(rec, "FreeCashFlow"); nii, _, _ = ttm(rec, "NetInterestIncome")
        eq_, eqd = last(rec, "quarterlyStockholdersEquity")
        if eq_ is None: eq_, eqd = last(rec, "annualStockholdersEquity")
        debt, _ = last(rec, "quarterlyTotalDebt"); cash, _ = last(rec, "quarterlyCashAndCashEquivalents")
        if debt is None: debt, _ = last(rec, "annualTotalDebt")
        if cash is None: cash, _ = last(rec, "annualCashAndCashEquivalents")
        ca, _ = last(rec, "quarterlyCurrentAssets"); cl, _ = last(rec, "quarterlyCurrentLiabilities")
        gq_r, ga_r = yoy(rec, "OperatingRevenue"); gq_n, ga_n = yoy(rec, "NetIncomeCommonStockholders")
        if gq_n is None and ga_n is None: gq_n, ga_n = yoy(rec, "NetIncome")
        qd = max([x[0] for k in rec if k.startswith("quarterly") for x in series(rec, k)] or [None]) if rec else None
        ann = series(rec, "annualNetIncomeCommonStockholders") or series(rec, "annualNetIncome")
        mcap = price * sh if sh else None; div_ = lambda a, b: (a / b) if (a is not None and b not in (None, 0)) else None
        rows.append(dict(sym=c, name=NM.get(c, c)[:40], sector=industry(c), price=price, pdate=pdate, mcap=mcap, rev=rev, ni=ni, oi=oi, ocf=ocf, fcf=fcf, nii=nii,
                         equity=eq_, debt=debt, cash=cash, ndebt=(debt - cash) if (debt is not None and cash is not None) else None,
                         eps=div_(ni, sh), pe=(div_(mcap, ni) if ni and ni > 0 else None), pb=(div_(mcap, eq_) if eq_ and eq_ > 0 else None),
                         roe=(div_(ni, eq_) if eq_ and eq_ > 0 else None), nm=(div_(ni, rev) if rev and rev > 0 else None), om=(div_(oi, rev) if rev and rev > 0 else None), de=(div_(debt, eq_) if eq_ and eq_ > 0 else None),
                         cr=(div_(ca, cl) if cl and cl > 0 else None), fcfy=(div_(fcf, mcap) if mcap and mcap > 0 else None), dps=d12, dy=div_(d12, price),
                         rev_q=gq_r, rev_y=ga_r, ni_q=gq_n, ni_y=ga_n, profit=(None if ni is None else bool(ni > 0)),
                         years_loss=int(sum(1 for _, v in ann if v < 0)), years=len(ann), last_q=qd, basis=nik, shares=sh, cassets=ca, cliab=cl))
    return pd.DataFrame(rows), divs


FIELDS = ["sym", "name", "sector", "price", "mcap", "rev", "ni", "ocf", "fcf", "equity", "debt", "cash", "eps", "pe", "pb", "roe", "nm", "om", "de", "cr", "fcfy",
          "dps", "dy", "rev_q", "rev_y", "ni_q", "ni_y", "profit", "years_loss", "years", "last_q"]


def build():
    T, divs = table(); T = T.sort_values("mcap", ascending=False, na_position="last").reset_index(drop=True)
    rnd = lambda v, n=4: None if v is None or (isinstance(v, float) and not np.isfinite(v)) else (round(float(v), n) if isinstance(v, (float, np.floating)) else v)
    flat = []
    for r in T.itertuples():
        for k in FIELDS:
            v = getattr(r, k)
            if k in ("mcap", "rev", "ni", "ocf", "fcf", "equity", "debt", "cash"): v = None if v is None or not np.isfinite(v) else round(float(v) / 1e6, 1)   # millions of riyals
            elif k in ("profit",): v = None if v is None or (isinstance(v, float) and np.isnan(v)) else bool(v)
            elif k in ("years_loss", "years"): v = int(v)
            elif isinstance(v, (float, np.floating)): v = rnd(v, 4)
            flat.append(v)
    n = len(T); prof = T.profit.dropna()
    summ = dict(n=n, with_accounts=int(T.ni.notna().sum()), profitable=int((prof == True).sum()), loss=int((prof == False).sum()),
                payers=int((T.dps > 0).sum()), median_pe=rnd(T.pe.median(), 1), median_dy=rnd(T.dy[T.dy > 0].median(), 4), median_roe=rnd(T.roe.median(), 4),
                growing=int(((T.ni_q > 0) & (T.profit == True)).sum()), last_q=str(T.last_q.dropna().max()) if T.last_q.notna().any() else None)
    secs = {}                                                                   # each sector's middle values, to read a company against its peers
    for sec, g in T.groupby("sector"):
        med = lambda x: rnd(x.dropna().median(), 4) if x.notna().any() else None
        secs[sec or "Other"] = dict(n=int(len(g)), pe=med(g.pe), dy=med(g.dy[g.dy > 0]), roe=med(g.roe), nm=med(g.nm), de=med(g.de), loss=int((g.profit == False).sum()))
    summ["sectors"] = secs
    doc = dict(v=1, asof=str(T.pdate.max()), made=time.strftime("%Y-%m-%d %H:%M"), units="money in millions of riyals; ratios as fractions", fields=FIELDS, rows=flat, divs=divs, summary=summ)
    out = os.path.join(WORK, "fable", "fin_table.json"); json.dump(doc, open(out, "w"), separators=(",", ":"), allow_nan=False)
    xl = os.path.join(WORK, "fable", "financials.xlsx")
    try: write_xlsx(T, xl, summ)
    except ModuleNotFoundError as e: xl = f"no Excel file ({e})"             # the terminal needs only fin_table.json: a missing package must not count as a failed update
    print(f"financials table: {n} stocks, {summ['with_accounts']} with accounts, {summ['profitable']} profitable, {summ['loss']} loss-making, "
          f"{summ['payers']} paid a dividend in 12 months | {os.path.getsize(out) // 1000} KB | {xl}", flush=True)
    return T, summ


# the spreadsheet: Yahoo's figures as inputs (blue), the ratios as formulas on them (black), so the sheet recalculates when a figure changes
XL = [  # (key or None for a formula, header, number format, formula template with {r} for the row)
    ("sym", "Code", "@", None), ("name", "Company", "@", None), ("sector", "Sector", "@", None),
    ("price", "Price (SAR)", "#,##0.00", None), ("shares_m", "Shares (m)", "#,##0.0", None),
    (None, "Market value (SAR m)", "#,##0;(#,##0);-", "=IF(AND(ISNUMBER(D{r}),ISNUMBER(E{r})),D{r}*E{r},\"\")"),
    ("rev_m", "Revenue, 12 months (SAR m)", "#,##0;(#,##0);-", None), ("ni_m", "Net profit, 12 months (SAR m)", "#,##0;(#,##0);-", None),
    (None, "Net margin", "0.0%;(0.0%);-", "=IF(AND(ISNUMBER(G{r}),ISNUMBER(H{r})),IF(G{r}>0,H{r}/G{r},\"\"),\"\")"),
    ("ni_q", "Profit growth, last quarter vs a year before", "0.0%;(0.0%);-", None), ("rev_q", "Revenue growth, last quarter vs a year before", "0.0%;(0.0%);-", None),
    ("equity_m", "Equity (SAR m)", "#,##0;(#,##0);-", None),
    (None, "Return on equity", "0.0%;(0.0%);-", "=IF(AND(ISNUMBER(L{r}),ISNUMBER(H{r})),IF(L{r}>0,H{r}/L{r},\"\"),\"\")"),
    (None, "Price / earnings", "0.0\"x\";(0.0\"x\");-", "=IF(AND(ISNUMBER(F{r}),ISNUMBER(H{r})),IF(H{r}>0,F{r}/H{r},\"\"),\"\")"),
    (None, "Price / book", "0.00\"x\";(0.00\"x\");-", "=IF(AND(ISNUMBER(F{r}),ISNUMBER(L{r})),IF(L{r}>0,F{r}/L{r},\"\"),\"\")"),
    ("dps", "Dividends per share, 12 months (SAR)", "0.00;(0.00);-", None),
    (None, "Dividend yield", "0.0%;(0.0%);-", "=IF(AND(ISNUMBER(D{r}),ISNUMBER(P{r})),IF(D{r}>0,P{r}/D{r},\"\"),\"\")"),
    ("debt_m", "Debt (SAR m)", "#,##0;(#,##0);-", None), ("cash_m", "Cash (SAR m)", "#,##0;(#,##0);-", None),
    (None, "Debt / equity", "0.00\"x\";(0.00\"x\");-", "=IF(AND(ISNUMBER(R{r}),ISNUMBER(L{r})),IF(L{r}>0,R{r}/L{r},\"\"),\"\")"),
    ("cassets_m", "Current assets (SAR m)", "#,##0;(#,##0);-", None), ("cliab_m", "Current liabilities (SAR m)", "#,##0;(#,##0);-", None),
    (None, "Current ratio", "0.00\"x\";(0.00\"x\");-", "=IF(AND(ISNUMBER(U{r}),ISNUMBER(V{r})),IF(V{r}>0,U{r}/V{r},\"\"),\"\")"),
    ("ocf_m", "Operating cash flow, 12 months (SAR m)", "#,##0;(#,##0);-", None), ("fcf_m", "Free cash flow, 12 months (SAR m)", "#,##0;(#,##0);-", None),
    (None, "Free cash flow yield", "0.0%;(0.0%);-", "=IF(AND(ISNUMBER(F{r}),ISNUMBER(Y{r})),IF(F{r}>0,Y{r}/F{r},\"\"),\"\")"),
    ("years_loss", "Loss years of the last 4", "0", None), ("years", "Years of accounts", "0", None), ("last_q", "Latest quarter", "@", None)]


def write_xlsx(T, path, summ):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    blue, black, hdr = Font(name="Arial", size=10, color="0000FF"), Font(name="Arial", size=10, color="000000"), Font(name="Arial", size=10, bold=True, color="FFFFFF")
    wb = Workbook(); ws = wb.active; ws.title = "All stocks"; ws.append([c[1] for c in XL])
    for cell in ws[1]: cell.font = hdr; cell.fill = PatternFill("solid", fgColor="1F3A4D"); cell.alignment = Alignment(wrap_text=True, vertical="top")
    m = lambda v: None if v is None or (isinstance(v, float) and not np.isfinite(v)) else float(v) / 1e6      # full precision: the cell format rounds the display
    num = lambda v: None if v is None or (isinstance(v, float) and not np.isfinite(v)) else (int(v) if isinstance(v, (int, np.integer)) else float(v))
    for k, r in enumerate(T.itertuples(), start=2):
        src = dict(sym=r.sym, name=r.name, sector=r.sector or None, price=num(r.price), shares_m=m(r.shares), rev_m=m(r.rev), ni_m=m(r.ni), ni_q=num(r.ni_q), rev_q=num(r.rev_q),
                   equity_m=m(r.equity), dps=num(r.dps), debt_m=m(r.debt), cash_m=m(r.cash), cassets_m=m(r.cassets), cliab_m=m(r.cliab), ocf_m=m(r.ocf), fcf_m=m(r.fcf),
                   years_loss=int(r.years_loss), years=int(r.years), last_q=r.last_q if isinstance(r.last_q, str) else None)
        for c, (key, _, fmt, f) in enumerate(XL, start=1):
            cell = ws.cell(row=k, column=c, value=(f.format(r=k) if f else src[key])); cell.number_format = fmt; cell.font = black if f else blue
    for c, (key, _, _, _) in enumerate(XL, start=1): ws.column_dimensions[get_column_letter(c)].width = 32 if key == "name" else (24 if key == "sector" else 13)
    ws.freeze_panes = "C2"; ws.auto_filter.ref = f"A1:{get_column_letter(len(XL))}{len(T) + 1}"; ws.row_dimensions[1].height = 54
    n = wb.create_sheet("Notes"); n.column_dimensions["A"].width = 22; n.column_dimensions["B"].width = 120
    rows = [("Source", "Yahoo Finance (finance.yahoo.com), fundamentals time series per stock (code.SR): the last 4 years, the last 5 quarters and the last 12 months; "
                       "prices and dividends from Yahoo's daily files kept by the Reversal Edge pipeline. Fetched " + time.strftime("%Y-%m-%d") + "; prices to the " + str(T.pdate.max()) + " close."),
            ("Blue / black", "Blue cells are Yahoo's figures (inputs). Black cells are formulas on them (market value, margins, returns, multiples, yields, ratios)."),
            ("Currency", "Saudi riyals. A company reporting in US dollars is converted at 3.75 riyals per dollar (the fixed peg); other currencies are left empty."),
            ("12 months", "Yahoo's trailing 12-month figure where given, else the sum of the last 4 quarters, else the last full year."),
            ("Growth", "The last quarter against the same quarter a year earlier, from Yahoo's quarterly figures; empty when Yahoo lacks that quarter or it was a loss."),
            ("Multiples", "Empty when the denominator is zero or negative (for example price / earnings of a loss-maker)."),
            ("Dividend yield", "Cash dividends per share that went ex in the last 365 days, divided by the last price."),
            ("Empty cells", "Yahoo gives no figure. Nothing is estimated."),
            ("Count", f"{summ['n']} stocks, {summ['with_accounts']} with accounts; over the last 12 months {summ['profitable']} profitable and {summ['loss']} loss-making; {summ['payers']} paid a dividend.")]
    for a_, b_ in rows:
        n.append([a_, b_])
    for row in n.iter_rows():
        for cell in row: cell.font = Font(name="Arial", size=10, bold=(cell.column == 1)); cell.alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(path)


if __name__ == "__main__":
    if "--fetch" in sys.argv: fetch(force="--force" in sys.argv)
    build()
