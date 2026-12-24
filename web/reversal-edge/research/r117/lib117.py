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
