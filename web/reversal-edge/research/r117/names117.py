"""Round 117, step 0b (data only): the name and kind of each symbol found, and how many papers could be traded in each year. Nothing about results."""
import os, sys, json, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../edge26")); import yf
BASE = os.path.join(os.path.dirname(os.environ["RE_WORK"].rstrip("/")), "r117"); RAW = os.path.join(BASE, "raw"); NM = os.path.join(BASE, "names.json")
def one(s): 
    try: m = yf.chart(s, "range=1d&interval=1d")["chart"]["result"][0]["meta"]; return s, dict(n=m.get("longName") or m.get("shortName") or "", t=m.get("instrumentType"), x=m.get("exchangeName"), cur=m.get("currency"))
    except Exception as e: return s, dict(n="", t="?", x=str(e)[:40])
if __name__ == "__main__":
    F = sorted(f[:-4] for f in os.listdir(RAW)); N = json.load(open(NM)) if os.path.exists(NM) else {}
    with ThreadPoolExecutor(6) as ex: N.update(dict(ex.map(one, [s for s in F if s not in N])))
    json.dump(N, open(NM, "w"), indent=0); print(len(F), "files;", pd.Series([N[s]["t"] for s in F]).value_counts().to_dict()); R = []
    for s in F:
        d = pd.read_csv(os.path.join(RAW, s + ".csv"), index_col=0, parse_dates=True); v = (d.close * d.volume)
        for y, g in d.groupby(d.index.year): R.append((s, y, len(g), g.close.median(), v[g.index].median()))
    R = pd.DataFrame(R, columns=["s", "y", "n", "px", "usd"]); ok = R[(R.n >= 200) & (R.usd >= 2e5) & (R.px >= 5)]; o5 = ok[ok.usd >= 5e5]; print("papers with 200 days and $0.2m / $0.5m a day, by year:", " ".join(f"{y}:{(ok.y == y).sum()}/{(o5.y == y).sum()}" for y in range(2004, 2027))); print("middle price by year:", " ".join(f"{y}:{ok[ok.y == y].px.median():.1f}" for y in range(2008, 2027)))
    R.to_pickle(os.path.join(BASE, "count.pkl")); print("\n".join(f"{s:7s} {N[s]['n'][:70]}" for s in F[::9]))
