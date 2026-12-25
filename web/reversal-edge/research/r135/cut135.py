"""Round 135: the cut-data test. The old table (nothing after 2019 read) against the open one (to the end of 2026): the marks of the same evenings must be the same. What came later must not matter.
python3 cut135.py"""
import os, sys, json, numpy as np; os.environ["R131_OPEN"] = "1"
import lean135 as L; F = L.F; TOP = os.path.join(L.P.TOP, "r134"); ax = {k: json.load(open(f"{L.P.ROOT}/{k}/axes.json"))["cols"] for k in ("design", "open")}
for src in ("us200p", "us200", "us1000"):
    o = {}
    for k in ("design", "open"):
        F.ROOT = f"{TOP}/{k}"; d = L.load(src, "2019-06-01"); g = d["dates"][d["ti"]] <= np.datetime64("2019-12-31"); o[k] = {(str(d["dates"][t]), ax[k][s]): (a, b, c) for t, s, a, b, c in zip(d["ti"][g], d["si"][g], d["J"][g], d["R"][g], d["Q"][g])}
    a, b = o["design"], o["open"]; m = sorted(set(a) & set(b)); x = np.array([a[k] for k in m]); y = np.array([b[k] for k in m]); e = np.abs(x - y); print(f"{src:7s} {len(m)} share-evenings of June to December 2019 in both tables, {len(set(a) ^ set(b))} only in one; biggest difference of J, R, Q: {e.max(0).round(4)}, more than 0.01 apart: {(e > .01).sum(0)}; favourites the same: {np.mean((x[:, 0] >= .9) == (y[:, 0] >= .9)):.4f}")
