"""Round 117 tools: preferred shares and small listed bonds of US companies ("twins": several papers of the same company). Nothing after 2019-12-31 is loaded unless R117_OPEN=1 (only the registered exam sets it).
Data: <RE_WORK>/../r117/raw, div (fetch117.py, Yahoo's price feed)."""
import os, sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.dirname(os.environ.get("RE_WORK", ".").rstrip("/")); DATA = os.path.join(BASE, "r117"); OPEN = os.environ.get("R117_OPEN") == "1"; CUT = "2019-12-31"
# symbols the letter search also found that are not preferred shares or small bonds: ordinary shares, warrants, exchange-traded funds, closed-end funds
NOT = set("HTZWW LFUS METCB UONEK YCBD ECPG CTAA CTY TBI DUKH SCJ RCD ACRV BNH OCCI PRHI CCIF XFLT ALLY ACP MSDL NXPI GSBD PDCC MCN TCRX PSEC GDV ARCC C DLNG EVLN GGN ITRN KEN KYN MNR MTB NAVI NSC PBI PRE PUK RLGT RNP SBR SNLP STI WRB WYY XEL XELB GLU BKSC PTY".split())
# papers whose symbol does not start with the company's own: company they belong to
SAME = {"TDS": "UZD UZE UZF", "T": "TBB", "SO": "SOJC SOJD SOJE SOJF GPJA", "DUK": "DUKB", "DTE": "DTB DTG DTW DTK", "CMS": "CMSA CMSC CMSD", "SRE": "SREA", "ETR": "ELC ENJ ENO EAI EMP", "TVA": "TVE TVC", "PRU": "PRH PRS", "RGA": "RZC", "AFG": "AFGB AFGC AFGD AFGE",
        "UNM": "UNMA", "AEG": "AEFC", "AIZ": "AIZN", "AMG": "MGR MGRB MGRD MGRE", "KKR": "KKRS KKRT", "APO": "APOS", "ATH": "ATHS", "CG": "CGABL", "BIP": "BIPH BIPI BIPJ", "BEP": "BEPH BEPI BEPJ", "BN": "BNJ", "BPY": "BPYPP BPYPO BPYPN BPYPM", "MFA": "MFAN MFAO", "CIM": "CIMN CIMO CIMP", "PMT": "PMTU PMTV PMTW",
        "MITT": "MITN MITP", "RWT": "RWTN RWTO RWTP RWTQ", "TWO": "TWOD", "SACH": "SCCD SCCE SCCF SCCG", "SAR": "SAY SAJ SAZ", "ECC": "ECCC ECCU ECCV", "OCCI": "OCCIN OCCIM", "EIC": "EICA", "CCIF": "CCID", "CUBI": "CUBB", "TRP": "TCPA", "SF": "SFB", "FNMA": "FNMAS FNMAT FMCKJ", "HTGC": "HCXY", "SLM": "SLMBP JSM",
        "OXLC": "OXLCP OXLCO OXLCN OXLCM OXLCZ OXLCL OXLCI OXLCG", "OFS": "OFSSH OFSSO", "RILY": "RILYP RILYL RILYG RILYT RILYZ", "NEWT": "NEWTI NEWTG NEWTH NEWTP", "MET": "", "NRU": "NRUC"}
CO = {s: k for k, v in SAME.items() for s in v.split()}
def company(s): return CO.get(s) or (s.split("-P")[0] if "-P" in s else s[:4])


def last(end=None):
    end = end or (None if OPEN else CUT)
    if not OPEN and str(end)[:10] > CUT: raise SystemExit("the exam years are closed")
    return end


def one(s, end=None):
    d = pd.read_csv(os.path.join(DATA, "raw", s + ".csv"), index_col=0, parse_dates=True); d = d[~d.index.duplicated(keep="last")].sort_index(); d = d[d.close > 0].loc[:last(end)]
    f = os.path.join(DATA, "div", s + ".csv"); v = pd.read_csv(f, parse_dates=["date"]) if os.path.exists(f) else pd.DataFrame(columns=["date", "type", "value"]); v = v[v.date <= (d.index[-1] if len(d) else pd.Timestamp("1900-01-01"))] if len(v) else v
    pay = v[v.type == "div"]; pay = pay.assign(value=pd.to_numeric(pay.value, errors="coerce")).groupby("date").value.sum(); return d, pay


def symbols(): return [s for s in json.load(open(os.path.join(DATA, "found.json"))) if s not in NOT]


def panel(end=None, tax=0.):
    """dates x papers: P close, O next-open prices and A closes with payments in, V dollars traded, H, L. A payment counts on its ex-day; one above 4% of the price only if the price fell by at least half of it that day (Yahoo books some wrongly)."""
    spy = pd.read_csv(os.path.join(BASE, "r113", "funds", "etf", "SPY.csv"), index_col=0, parse_dates=True).adjclose.loc[:last(end)]; idx = spy.index[spy.index >= "2004-06-01"]; D = {}
    for s in symbols():
        d, pay = one(s, end); d = d.reindex(idx)
        if d.close.notna().sum() < 2: continue                     # young papers stay in: they are not bought before 120 sessions, but they count in the average of the twins, today as in the test
        x = pd.Series(0., idx)
        for t, v in pay.items():                                   # a payment on a day without a row counts on the paper's next row
            j = idx.searchsorted(t); k = np.flatnonzero(d.close.notna().values[j:j + 10]) if j < len(idx) else []
            if len(k): x.iloc[j + k[0]] += v
        p = d.close; prev = p.ffill().shift(); y = (x / prev).fillna(0); fell = (1 - p / prev).fillna(0); x = x.where((y <= .04) | (fell >= .5 * y), 0.)
        r = np.log((p + (1 - tax) * x) / prev); a = np.exp(r.fillna(0).cumsum()).where(p.notna()); k = a / p; o = d.open.where((d.open > 0) & (d.open <= d.high * 1.0001) & (d.open >= d.low * .9999) & ((d.open / p - 1).abs() < .10), p)
        D[s] = pd.DataFrame(dict(P=p, O=o * k, A=a, V=(p * d.volume.fillna(0)).where(p.notna()), H=np.fmax(d.high, p), L=np.fmin(d.low.where(d.low > 0), p), M=(o + np.fmax(d.high, p) + np.fmin(d.low.where(d.low > 0), p) + p) / 4 * k, X=(x / prev).fillna(0)))
    Z = {k: pd.DataFrame({s: D[s][k] for s in D}).reindex(idx).astype(float) for k in ("P", "O", "A", "V", "H", "L", "M", "X")}; Z["spy"] = spy.reindex(idx); return Z


def usable(Z, minval=2e5, wait=120):
    """known at the close: 120 sessions of prices, $5 or more, $0.2m a day (middle of 60 sessions), traded on 50 of the last 60 sessions; not on an evening after a one-day move of more than 15%."""
    P = Z["P"]; V = Z["V"].fillna(0); r = np.log(Z["A"].ffill()).diff().abs(); return P.notna() & (V > 0) & (P.notna().cumsum() >= wait) & (P >= 5) & (V.rolling(60, min_periods=40).median() >= minval) & ((V > 0).astype(float).rolling(60, min_periods=40).sum() >= 50) & (r < .15)


def alike(Z, k=8, n=250):
    """each month: for every paper the k others whose five-session moves were most alike over the last n sessions (known then). Returns a list of (from, to, columns, table of neighbours, likeness)."""
    lp = np.log(Z["A"].ffill(limit=5)); q = (lp - lp.shift(5)).clip(-.3, .3).values; T, N = q.shape; mo = pd.Series(Z["P"].index.year * 12 + Z["P"].index.month); st = np.flatnonzero(mo.diff().fillna(0).values > 0); live = (Z["V"].fillna(0) > 0).astype(float).rolling(60, min_periods=40).sum().values >= 40; out = []
    for a, b in zip(st, list(st[1:]) + [T]):
        if a < 130: continue
        X = q[max(0, a - n):a]; ok = (np.isfinite(X).sum(0) >= 110) & live[a - 1]; j = np.flatnonzero(ok)
        if len(j) < k + 5: continue
        Y = np.nan_to_num(X[:, j] - np.nanmean(X[:, j], axis=0)); Y = Y / (np.sqrt((Y ** 2).sum(0)) + 1e-12); C = Y.T @ Y; np.fill_diagonal(C, -9); top = np.argsort(-C, axis=1)[:, :k]; out.append((a, b, j, j[top], np.take_along_axis(C, top, 1).mean(1)))
    return out


def others(Z, el, al, x):
    """for a table x (dates x papers): the average of the look-alikes, of the company's other papers, and the middle of all usable papers."""
    v = x.values; T, N = v.shape; nb = np.full((T, N), np.nan)
    for a, b, j, top, _ in al: nb[a:b][:, j] = np.nanmean(v[a:b][:, top], axis=2)
    co = pd.Series([company(s) for s in x.columns], x.columns); tw = pd.DataFrame(np.nan, x.index, x.columns)
    for c, m in co.groupby(co).groups.items():
        if len(m) < 2: continue
        y = x[m]; n = y.notna().sum(axis=1); su = y.sum(axis=1)
        for s in m: tw[s] = ((su - y[s].fillna(0)) / (n - y[s].notna()).replace(0, np.nan))
    md = x.where(el).median(axis=1); return pd.DataFrame(nb, x.index, x.columns), tw, pd.DataFrame(np.repeat(md.values[:, None], N, 1), x.index, x.columns)
