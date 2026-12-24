"""Round 111, step 2: which of Yahoo's US-listed shares are new, one class per company, and their whole price histories (Yahoo, into <root>/stocks/us_more; the old files stay as they are).
python3 fetch111.py pick | fetch"""
import os, sys, json, re, time
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__))
for p in ("../r107", "../edge26"): sys.path.insert(0, os.path.join(H, p))
import yf
ROOT = os.path.join(os.path.dirname(os.environ["RE_WORK"]), "r107"); DIR = os.path.join(ROOT, "stocks", "us_more"); Z = json.load(open(os.path.join(ROOT, "list111.json"))); PICK = os.path.join(ROOT, "pick111.json")
MINE = {f[:-4] for f in os.listdir(os.path.join(ROOT, "stocks", "us"))}; SECOND = set("GOOG FOX NWS UA PBR-A".split())
key = lambda n: re.sub(r"[^a-z0-9]", "", re.sub(r"\b(class [a-z]|series [a-z]|inc|corp|corporation|company|co|ltd|limited|plc|holdings?|group|the|n\.?v|s\.?a|ag|se|adr|american depositary shares?)\b", "", n.lower()))


def money(z): return (z["px"] or 0) * (z["vol"] or 0)


def pick():
    out = {}; why = dict(paper=0, second=0); by = {}
    for s, z in Z.items():
        if s in MINE: by.setdefault(key(z["name"]), []).append((9e18, s))
    for s, z in sorted(Z.items(), key=lambda q: -money(q[1])):
        if s in MINE: continue
        n = z["name"].lower()
        if re.search(r"-(P|W|U|R|WT|WS|UN|RI)[A-Z]?$", s) or (len(s) == 5 and s[-1] in "WRUPONMLZ" and s[:4] in Z) or re.search(r"\bwarrants?\b|\bpreferred\b|\bunits?\b(?!ed)|\brights?\b|\bnotes?\b|\bdebentures?\b|% ", n): why["paper"] += 1; continue
        k = key(z["name"])
        if s in SECOND or (k and k in by): why["second"] += 1; continue
        by.setdefault(k, []).append((money(z), s)); out[s] = dict(name=z["name"], sector=z["sector"])
    json.dump(out, open(PICK, "w")); print(len(out), "new shares;", why["paper"], "preferred shares, warrants, units, rights, notes left out;", why["second"], "second classes left out"); big = sorted(out, key=lambda s: -money(Z[s]))[:60]; print("the most traded new ones:", " ".join(big))


def fetch(threads=8):
    os.makedirs(DIR, exist_ok=True); L = [s for s in json.load(open(PICK)) if not os.path.exists(os.path.join(DIR, s + ".csv"))]; t0 = time.time(); done = [0]; bad = {}

    def one(s):
        try:
            if yf.daily(s, DIR) is None: bad[s] = "no data"
        except Exception as e: bad[s] = str(e)[:80]
        done[0] += 1
        if done[0] % 250 == 0: print(f"{done[0]} of {len(L)} after {time.time()-t0:.0f} s, {len(bad)} without data", flush=True)
    with ThreadPoolExecutor(threads) as ex: list(ex.map(one, L))
    print(f"finished: {len(L)} asked, {len(bad)} without data, {time.time()-t0:.0f} s; files {len(os.listdir(DIR))}"); json.dump(bad, open(os.path.join(ROOT, "bad111.json"), "w"))


if __name__ == "__main__": (pick if sys.argv[1] == "pick" else fetch)()
