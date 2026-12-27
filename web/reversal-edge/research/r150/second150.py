"""Round 150, a second calculation written apart: nothing is shared with index150.py, back147.py or free149.py. It reads the price snapshot and list150.csv by itself and compares with exam150.json.
R150_OPEN=1 python3 second150.py            -> second150.json (also the cut-data test: with prices cut at four days every earlier trade must stay the same)"""
import os, json, csv, pickle, math, statistics as st, numpy as np, pandas as pd
assert os.environ.get("R150_OPEN") == "1"; HERE = os.path.dirname(os.path.abspath(__file__)); S = pickle.load(open(os.environ["RE_WORK"].rstrip("/") + "/r100_snapshot.pkl", "rb"))
rows = [r for r in csv.DictReader(open(os.path.join(HERE, "list150.csv"), encoding="utf-8"))]


def world(last=None):
    c = S["PC"].astype(float); c = c.where(c > 0); c = c.loc[:last] if last else c; o = S["O"].reindex(index=c.index, columns=c.columns).astype(float); o = o.where((o > 0) & c.notna()); v = S["VAL"].reindex(index=c.index, columns=c.columns).astype(float); usual = v.rolling(60, min_periods=20).median()
    ok = S["elig"].reindex(index=c.index, columns=c.columns).fillna(False).astype(bool) & (usual >= 3e6) & c.notna(); return dict(c=c, o=o, v=v.fillna(0), usual=usual, ok=ok, f=c.ffill(), hole=c.notna().sum(axis=1) < .6 * c.ffill(limit=5).notna().sum(axis=1), day=[str(d.date()) for d in c.index], who={str(k).split("~")[0].split(".")[0]: k for k in reversed(c.columns)})


def one(w, code, at, buy, sell_close, late=0):
    """-> (result before costs, average share) of one share: bought at the open of session `buy`, sold at the close of session `at` or at its open; None when it cannot be bought"""
    k = w["who"].get(code)
    if k is None: return None
    b = buy + late; o, c, f = w["o"][k], w["c"][k], w["f"][k]
    if b < 1 or at >= len(w["day"]) or pd.isna(o.iloc[b]) or w["v"][k].iloc[b] <= 0 or o.iloc[b] >= f.iloc[b - 1] * 1.094: return None
    table, z = (w["c"] if sell_close else w["o"]), at
    for _ in range(10):
        x = table[k].iloc[z]
        if not pd.isna(x) and x > f.iloc[z - 1] * .906: break
        if z + 1 >= len(w["day"]): break
        z += 1; table = w["o"]
    path = f.iloc[b - 1:z + 1].values
    if any(abs(math.log(q / p)) > .25 for p, q in zip(path[:-1], path[1:]) if p > 0 and q > 0): return None
    end = table[k].iloc[z]; end = f.iloc[z] if pd.isna(end) else end; A, B = w["o"].iloc[b], table.iloc[z]; g = w["ok"].iloc[b - 1] & A.notna() & B.notna(); m = (B[g] / A[g] - 1); m = m[m.abs() < .6].mean(); return end / o.iloc[b] - 1, float(m)


def result(T, cost=.004):
    """T = list of (session, raw, average share): one number a day"""
    D = {}; [D.setdefault(x, []).append((r, m)) for x, r, m in T]; n = lambda r: (1 + r) * (1 - cost / 2) / (1 + cost / 2) - 1; a = [sum(n(r) for r, _ in v) / len(v) for v in D.values()]; b = [sum(r - m for r, m in v) / len(v) for v in D.values()]; t = lambda x: st.mean(x) / (st.stdev(x) / math.sqrt(len(x))) if len(x) > 2 else None
    return dict(trades=len(T), days=len(D), net=round(100 * st.mean(a), 2), t=round(t(a), 1), over=round(100 * st.mean(b), 2), t_over=round(t(b), 1), won=round(100 * sum(n(r) > 0 for _, r, _ in T) / len(T))) if len(T) > 3 else dict(trades=len(T))


def rule(w, late=0, first=-5, last=0, sell_close=True, keep=lambda r: r["complete"] == "yes" and r["action"] in ("add", "up") and r["segment"] in ("standard", "small", "large", "mid")):
    T, seen = [], set(); at = {d: i for i, d in enumerate(w["day"])}
    for r in rows:
        if not keep(r) or r["index_day"] not in at: continue
        x = at[r["index_day"]]; b = x + first + late
        if (x, r["code"]) in seen or x + last >= len(w["day"]) or (r["notice"] and r["notice"] >= w["day"][max(b, 0)]): continue
        seen.add((x, r["code"]))
        if w["hole"].iloc[x] and r["code"] in w["who"] and pd.isna(w["c"][w["who"][r["code"]]].iloc[x]): continue      # a hole in the price file on the index day
        q = one(w, r["code"], x + last, x + first, sell_close, late)
        if q: T.append((w["day"][x], *q))
    return T


w = world(); T = rule(w); L = rule(w, late=1); since = lambda T, d="2023-01-01": [x for x in T if x[0] >= d]; O = {"rule 2020-26": result(T), "rule since 2023": result(since(T)), "0.8% 2020-26": result(T, .008), "0.8% since 2023": result(since(T), .008), "one session late": result(L), "one session late, since 2023": result(since(L)), "without 2024": result([x for x in T if x[0][:4] != "2024"])}
O["sold at the next open"] = result(rule(w, last=1, sell_close=False)); O["the five sessions after"] = result(rule(w, first=1, last=6, sell_close=False)); O["deleted, the five sessions after"] = result(rule(w, first=1, last=6, sell_close=False, keep=lambda r: r["action"] == "delete" and r["segment"] in ("standard", "small", "large", "mid")))
B = []; at = {d: i for i, d in enumerate(w["day"])}
for d in sorted({r["index_day"] for r in csv.DictReader(open(os.path.join(HERE, "indexdays150.csv"), encoding="utf-8")) if r["index_day"] in at}):      # part B: every index day of both families
    x = at[d]
    if x + 6 >= len(w["day"]): continue
    p, q = w["f"].iloc[x - 1], w["c"].iloc[x]; r = (q / p - 1).where((np.log(q / p)).abs() <= .25); g = w["ok"].iloc[x - 1] & r.notna(); avg = r[g].mean()
    for k in w["c"].columns[(w["ok"].iloc[x] & (w["v"].iloc[x] >= 3 * w["usual"].iloc[x - 1]) & (r <= avg - .015)).values]: y = one(w, str(k).split("~")[0].split(".")[0], x + 6, x + 1, False); B += [(d, *y)] if y else []
O["part B 2020-26"] = result(B); O["part B since 2023"] = result(since(B)); same = {}
for cut in ("2021-09-30", "2023-02-15", "2024-12-31", "2026-06-15"): v = world(cut); a, b = rule(v), [x for x in T if x[0] <= v["day"][-1]]; same[cut] = len(a) == len(b) and all(abs(p[1] - q[1]) < 1e-12 and abs(p[2] - q[2]) < 1e-12 for p, q in zip(a, b)); print("cut at", cut, len(a), "trades, the same:", same[cut])
O["cut-data test"] = same; X = json.load(open(os.path.join(HERE, "exam150.json"))); f = lambda x: {k: x[k] for k in ("trades", "days", "net", "t", "over", "t_over", "won") if k in x}
for a, b in (("rule 2020-26", X["exam"]["rule"]), ("rule since 2023", X["exam"]["rule since"]), ("0.8% 2020-26", X["beside"]["0.8% costs"][0]), ("one session late", X["beside"]["bought one session late"][0]), ("without 2024", X["exam"]["without 2024"][0]), ("sold at the next open", X["beside"]["sold at the next open after it"][0]), ("the five sessions after", X["beside"]["the five sessions after"][0]), ("part B 2020-26", X["part B"]["rule"]), ("part B since 2023", X["part B"]["rule since"])): print(f"{a:26s} here {O[a]}\n{'':26s} exam {f(b)}  {'SAME' if O[a] == {k: v for k, v in f(b).items() if k in O[a]} else 'DIFFERENT'}")
json.dump(O, open(os.path.join(HERE, "second150.json"), "w"), indent=1)
