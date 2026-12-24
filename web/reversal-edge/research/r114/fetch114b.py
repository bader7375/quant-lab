"""Round 114 data, second look: funds with four letters (and a few others) whose daily worth has another ticker form. A form is taken only if Yahoo's name for it is the fund's own name.
python3 fetch114b.py <out folder>"""
import os, sys, json, re, shutil
from concurrent.futures import ThreadPoolExecutor
import fetch114 as F
yf = F.yf; out = sys.argv[1]; have = {f[:-4] for f in os.listdir(os.path.join(out, "price"))}; allt = [s for v in F.L.values() for s in v.split()]; four = [s for s in dict.fromkeys(allt) if len(s) == 4 and s not in have]
EXTRA = {"ADX": ["XADEX"], "FAX": ["XFAPX", "XFAEX"], "KF": ["XKFDX", "XKFFX"], "MXF": ["XMFXX"], "TY": ["XTYCX", "XTYXX"], "GRX": ["XGRSX", "XXGRX"], "CET": ["XCETS"], "JPS": ["XJPSX"], "SPE": ["XSPEX"], "DSE": ["XDSEX"], "ZF": ["XZFXX"], "GF": ["XGFNX", "XGFXX"], "EEA": ["XEEAX"], "BCX": ["XBCXT"], "FPL": ["XFPLX"], "KTF": ["XKTFX"], "ASA": ["XASAX"], "TWN": ["XTWFX"], "CH": ["XCHXX"], "CHN": ["XCHFX"], "CAF": ["XCAFX"]}
w = lambda n: {x for x in re.sub(r"[^a-z ]", " ", (n or "").lower()).split() if x not in ("fund", "inc", "trust", "the", "of", "and", "income", "ii", "iii")}
def one(s):
    d = os.path.join(out, "try"); os.makedirs(d, exist_ok=True)
    for t in EXTRA.get(s, []) + ["X" + s, "X" + s[:3] + "X", "X" + s[0] + s[2:] + "X", "X" + s[:2] + s[3:] + "X"][: 4 if len(s) == 4 else 0]:
        try: r = yf.daily(t, d)
        except Exception: r = None
        if not r or r["rows"] < 100: continue
        try: p = yf.daily(s, d)
        except Exception: p = None
        if p and len(w(p["name"]) & w(r["name"])) >= max(1, min(len(w(p["name"])), len(w(r["name"]))) - 1): shutil.copy(os.path.join(d, t + ".csv"), os.path.join(out, "worth", f"X{s}X.csv")); shutil.copy(os.path.join(d, s + ".csv"), os.path.join(out, "price", s + ".csv")); return s, t, r["first"], r["rows"], r["name"]
        if p: return s, t, "other name", p["name"], r["name"]
    return s, None
with ThreadPoolExecutor(3) as ex: R = list(ex.map(one, list(EXTRA) + four))
[print(r) for r in R if r[1]]; print("nothing for:", " ".join(r[0] for r in R if not r[1]))
