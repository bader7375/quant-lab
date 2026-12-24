"""Checks for the discount rebound's daily path (no network, no work folder, about 15 seconds): python3 test_discount.py
Made-up funds, the stored models. What must never happen: an earlier evening rewritten, a list from an evening whose worths are not in, money lost or made by a distribution, a fund that disappears and breaks the list."""
import os, sys, json, copy, tempfile, numpy as np, pandas as pd
T = tempfile.mkdtemp(); os.environ["RE_WORK"] = os.path.join(T, "work"); H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); n = 0
import discount as Q
L = Q.L


def ok(c, what):
    global n; n += 1
    if not c: raise SystemExit(f"FAILED: {what}")


def write(folder, F, end=None, worth_end=None, skip=()):
    """the made-up world as Yahoo would give it on that day: every payout so far has lowered all adjusted prices before it."""
    Q.here(folder); C = os.path.join(folder, "r114", "cef")
    for f in (os.path.join(C, "price"), os.path.join(C, "worth"), os.path.join(folder, "r113", "funds", "etf"), os.path.join(folder, "r113", "funds", "rates")): os.makedirs(f, exist_ok=True); [os.remove(os.path.join(f, x)) for x in os.listdir(f)]
    def put(path, c, o=None, x=None, adj=None):
        x = HLV[x].reindex(c.index) if x else pd.DataFrame(dict(h=1., l=1., v=0.), c.index); o = c if o is None else o; d = pd.DataFrame(dict(open=o, high=np.maximum(c, o) * x.h, low=np.minimum(c, o) * x.l, close=c, adjclose=c if adj is None else adj, volume=x.v)); d.index.name = "date"; d.to_csv(path)
    for s, (p, w, o, y) in F.items():
        if s in skip: continue
        k = (1 - y.loc[:end])[::-1].cumprod()[::-1].shift(-1).fillna(1); put(os.path.join(C, "price", s + ".csv"), p.loc[:end], o.loc[:end], s, p.loc[:end] * k); put(os.path.join(C, "worth", f"X{s}X.csv"), w.loc[:worth_end or end])
    put(os.path.join(folder, "r113", "funds", "etf", "SPY.csv"), SPY.loc[:end]); put(os.path.join(folder, "r113", "funds", "rates", "IRX.csv"), SPY.loc[:end] * 0 + 4.)


rng = np.random.default_rng(5); ix = pd.bdate_range("2023-01-02", "2026-06-30"); K = len(ix); syms = [s for s, v in Q.funds().items() if v[1] in ("bond", "muni", "preferred")][:46] + [s for s, v in Q.funds().items() if v[1] == "equity"][:14]; m = rng.normal(0, .002, K); SPY = pd.Series(400 * np.exp(np.cumsum(m * 2 + rng.normal(0, .006, K))), ix); F = {}; HLV = {s: pd.DataFrame(dict(h=1 + rng.exponential(.003, K), l=1 - rng.exponential(.003, K), v=np.round(rng.lognormal(12.5, .6, K))), ix) for s in syms}
for s in syms:
    w = 10 * np.exp(np.cumsum(m * .8 + rng.normal(0, .0015, K))); g = np.zeros(K)
    for t in range(1, K): g[t] = .97 * g[t - 1] + rng.normal(0, .006)
    y = np.zeros(K); dom = rng.integers(2, 20); rate = rng.uniform(.003, .009); [y.__setitem__(np.flatnonzero((ix.year == a_) & (ix.month == b_))[min(dom, sum((ix.year == a_) & (ix.month == b_)) - 1)], rate) for a_, b_ in sorted(set(zip(ix.year, ix.month)))]          # pays once a month, each fund on its own day
    w = w * np.cumprod(1 - y); p = w * (.93 + g); o = np.r_[p[0], p[:-1] * (1 - y[1:])] * np.exp(rng.normal(0, .001, K)); F[s] = tuple(pd.Series(x, ix) for x in (p, w, o, y))
D = [str(d.date()) for d in ix]; a, b = D.index("2026-04-01"), len(D) - 1; X = os.path.join(T, "x")

write(X, F); whole = Q.run(L.panel(), None, D[a], "t"); ok(len(whole["said"]) == b - a + 1 and whole["asof"] == D[b] and whole["next"] == "2026-07-01", "every evening has a line, and the next session is named"); print(whole["count"], "trades,", len(whole["pos"]), "held"); ok(whole["count"] > 5 and len(whole["pos"]) <= Q.SLOTS and all(len(x["buy"]) <= Q.PER_DAY for x in whole["said"]), "trades happen, inside the limits"); ok(all(x["kind"] != "equity" for x in whole["buys"] + whole["pos"]) and whole["funds"] >= 55, "share funds are scored but never bought"); ok(whole["scores"][0]["score"] == 1 and all(x["score"] >= Q.BUY for x in whole["buys"]), "the best score is 1, and only the best twentieth is bought")

# following it in steps gives the same words, the same trades and the same money; one evening is late, one is a holiday
doc = None
for k, e in enumerate([D[a], D[a + 1], D[a + 2], D[a + 9], D[a + 10], D[a + 30], D[b]]):
    write(X, F, e); new = Q.run(L.panel(), copy.deepcopy(doc), D[a], "t"); ok(doc is None or (new["said"][:len(doc["said"])] == doc["said"] and new["eq"][:len(doc["eq"])] == doc["eq"]), "an earlier evening is never rewritten"); doc = new
strip = lambda z: json.dumps([z["said"], z["trades"], [x["sym"] for x in z["pos"]], z["buys"]]); ok(strip(doc) == strip(whole), "in steps: the same words, trades and orders as in one go"); ok(abs(doc["eq"][-1][1] / whole["eq"][-1][1] - 1) < 2e-5, "in steps: the same money"); ok(Q.run(L.panel(), copy.deepcopy(doc), None, "t") == doc, "a second run on the same day changes nothing")

# the worths of the last evening are not in: that evening is not judged, and the document says so
write(X, F, D[b], D[b - 1]); z = Q.run(L.panel(), None, D[a], "t"); ok(z["asof"] == D[b - 1] and z["late"] == D[b] and z["said"] == whole["said"][:-1], "no list from an evening whose worths are not there"); z2 = Q.run(L.panel(), copy.deepcopy(z), None, "t"); ok(z2 == z, "still not there: nothing new"); write(X, F); z3 = Q.run(L.panel(), copy.deepcopy(z), None, "u"); ok(z3["asof"] == D[b] and z3["said"][-1]["at"] == "u" and z3["said"][-2]["at"] == "t" and z3["late"] is None, "it is added when they come, with the time it was said")

# payouts on held funds between two runs lower Yahoo's old prices: the steps above met several, and the money stayed the same
paid = [(p_, d_) for x in whole["said"] for p_ in x["buy"] for d_ in F[p_][3][F[p_][3] > 0].index if x["d"] < str(d_.date())]; ok(len(paid) > 5, "the test world has payouts on bought funds")

# a held fund disappears from Yahoo: it keeps its last price, says so, and is booked out after ten sessions
write(X, F, D[b - 15]); e1 = Q.run(L.panel(), None, D[a], "t"); s = next(p_[0] for p_ in e1["state"]["pos"] if p_[0] not in e1["state"]["sells"]); write(X, F, D[b - 11], skip=(s,)); e2 = Q.run(L.panel(), copy.deepcopy(e1), None, "t"); g = [x for x in e2["pos"] if x["sym"] == s]; ok(g and g[0].get("gone") == 1 and np.isfinite(e2["eq"][-1][1]) and "No price for " + s in Q.words(e2), "a fund that is gone keeps its last price, and it is said"); write(X, F, skip=(s,)); e3 = Q.run(L.panel(), copy.deepcopy(e2), None, "t"); ok(s not in [x["sym"] for x in e3["pos"]] and any(x["sym"] == s for x in e3["trades"]), "after ten sessions it is booked out")

# the models: plain lists give what the learning package gives
try: import lightgbm as lgb
except ImportError: lgb = None
if lgb:
    A = rng.normal(size=(3000, 6)); A[rng.random(A.shape) < .1] = np.nan; y = np.nan_to_num(A[:, 0]) - (np.nan_to_num(A[:, 1]) > .3) + rng.normal(0, .1, 3000); m_ = lgb.train(dict(objective="regression", num_leaves=15, verbose=-1, num_threads=1), lgb.Dataset(A, y), 40); ok(np.allclose(Q.predict(json.loads(json.dumps(Q.pack(m_))), A[:500]), m_.predict(A[:500]), atol=1e-9), "the stored trees score like the learning package")
ok(Q.FIRST is None, "not switched on: no first evening is set"); ok(json.dumps(whole, allow_nan=False), "the document holds plain numbers"); print(f"{n} checks passed" + ("" if lgb else " (the learning package is not installed: the tree check was skipped)"))
