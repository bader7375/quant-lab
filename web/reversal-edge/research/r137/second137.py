"""Round 137: a second, separately written calculation of the exam's main numbers, straight from the downloaded quotes and the other source's closes. A check; nothing is chosen from it.
R131_OPEN=1 python3 second137.py      (needs the downloaded files and cases.pkl of partb137.py)"""
import os, sys, json, pickle, gzip, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import partb137 as B, chain137 as Q

d = pickle.load(open(f"{B.OUT}/cases.pkl", "rb"))["d"]
raw = Q.raw()["close"]
exam = json.load(open(os.path.join(HERE, "partb137.json")))
for side in ("puts", "calls"):
    put = side == "puts"
    m = d[(d.set == "main") & (d.yr >= 2020) & (d.put == put)]
    rows = [g.sort_values(["ratio", "name"], ascending=[False, True]).head(20) for _, g in m[m.ok & (m.ratio >= 1)].groupby("day")]
    mine = pd.concat(rows); theirs = B.pick(m)
    print(side, "| picked by the second way:", len(mine), "by the program:", len(theirs), "the same rows:", set(mine.index) == set(theirs.index))
    s = mine[mine.b1.notna()].copy()
    # what the promise cost, from the OTHER source's closes (raw, as traded): last close up to the end date
    far = []; other = []
    for i, c in s.iterrows():
        n = c["sym"]; col = raw[n].dropna() if n in raw else pd.Series(dtype=float)
        col = col[col.index <= pd.Timestamp(c.exp1)]
        e = float(col.iloc[-1]) if len(col) and (pd.Timestamp(c.exp1) - col.index[-1]).days <= 5 else np.nan
        p = max(c.k1 - e, 0) if put else max(e - c.k1, 0)
        other.append(p if np.isfinite(e) else np.nan)
    s["pay_other"] = other
    base = s.k1 if put else s.S
    s["r1"] = (s.b1 - .0065 - s.pay1) / base
    s["r2"] = (s.b1 - .0065 - s.pay_other) / base
    gap = (s.pay_other - s.pay1).abs() / base
    print("   closes of the other source: known for", int(s.pay_other.notna().sum()), "of", len(s), "| differs by more than 1% of the money in", int((gap > .01).sum()))
    print(s[gap > .01][["day", "name", "S", "k1", "exp1", "pay1", "pay_other"]].head(25).to_string())
    days = sorted(m.day.unique()); f = lambda k: 100 * (s.groupby("day")[k].sum() / 20).reindex(days).fillna(0)
    fine = s.assign(r2=s.r2.where(gap <= .01, s.r1)); g = 100 * (fine.groupby("day").r2.sum() / 20).reindex(days).fillna(0)
    print("   mean of a round 2020-26: the program", exam[side]["1"]["2020-26"], "| second way", round(f("r1").mean(), 3), "| with the other source's closes (the odd ones taken from mine)", round(g.mean(), 3), "| 2023-26", exam[side]["1"]["2023-26"], round(f("r1")[[x for x in days if x >= "2023"]].mean(), 3))
# bids read again from the raw files, line by line, without the program's reader
m = d[(d.set == "main") & (d.yr >= 2020) & d.put]; p = B.pick(m); p = p[p.b1.notna()]; rng = np.random.default_rng(11); J = json.load(open(f"{B.OUT}/days.json")); stamp = {}
for st, v in J.items(): stamp.setdefault(v["day"], []).append(st)
ok = bad = 0
for i in rng.choice(p.index, 12, replace=False):
    c = p.loc[i]; hit = []
    for st in stamp[c.d1]:
        with gzip.open(f"{Q.DOLT}/{st}.csv.gz", "rt") as f:
            for line in f:
                q = line.rstrip("\n").split(",")
                if q[1] == c["sym"] and q[2] == c.exp1 and abs(float(q[3]) - c.k1) < 1e-6 and q[4][:1].upper() == "P": hit.append(float(q[5]))
    good = any(abs(h - c.b1) < 1e-6 for h in hit); ok += good; bad += not good
    if not good: print("   not the same bid:", c.day, c["name"], c.d1, c.k1, c.exp1, c.b1, hit)
print("bids read again from the raw files:", ok, "the same,", bad, "different")
