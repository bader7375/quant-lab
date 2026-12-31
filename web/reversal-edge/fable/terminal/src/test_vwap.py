"""The VWAP picture of the terminal (js/51-vwap.js) against the research code it was tested with (research/r151/lines151.py) and against second calculations written from the description, on the terminal's own documents.
python3 test_vwap.py <store>
  volumes    the shares traded, unpacked by the page and by this file
  lines      1 month, 3 months, 1 year and since January on every day of the chart; since the low and since the busiest day on the last day, where the starting day is chosen; the width of the band (standard deviation of the prices paid, at least half a usual daily range), the usual daily range, the plain average
  my day     a line that starts on any day, added up day by day
  holders    who holds at what price, as a pile of lots that every day's buyers thin out"""
import glob, json, os, subprocess, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); STORE = os.path.abspath(sys.argv[1]); BAD = 0; J = lambda f: json.load(open(os.path.join(STORE, f), encoding="utf-8")); sys.path.insert(0, os.path.join(HERE, "../../../research/r151"))
import lines151 as L


def say(ok, text):
    global BAD; BAD += not ok; print(f"  {'same ' if ok else 'WRONG'} {text}")


M, V = J("chart/market.json"), J("lab/vol.json"); d = np.array(M["d"]); C = {}
for f in glob.glob(os.path.join(STORE, "chart", "c*.json")): C.update(json.load(open(f, encoding="utf-8"))["stocks"])
syms = [s for s in sorted(C) if s in V["stocks"]]; num = lambda k: np.array([[np.nan if x is None else x for x in C[s][k]] for s in syms], float).T; H, Lo, Cl = num("h"), num("l"), num("c"); T, N = Cl.shape; g = lambda c: ord(c) - (35 if ord(c) < 92 else 36)
at = {x: i for i, x in enumerate(V["d"])}; vol = np.zeros((T, N))
for j, s in enumerate(syms):
    t = V["stocks"][s]["v"]; w = np.expm1((90 * np.array([g(c) for c in t[::2]]) + np.array([g(c) for c in t[1::2]])) / 8099 * 25); vol[:, j] = [w[at[x]] if x in at else 0. for x in d]
day = int(d[-90]); O = json.loads(subprocess.run(["node", os.path.join(HERE, "test_vwap.cjs"), STORE, str(day)], capture_output=True, text=True, check=True).stdout); A = lambda f: np.array([[np.nan if x is None else x for x in f(O[s])] for s in syms], float).T
money = np.where(np.isfinite(Cl), vol * np.nan_to_num(Cl), np.nan); p = dict(H=H, L=Lo, C=Cl, V=money); yr = d // 10000; R, at_, P = L.lines(p, yr, True, "m q y c l b".split()); F, _, _ = L.lines(p, yr, False, "m q y c l b".split()); last = O[syms[0]]["last"]
off = lambda a, b: float(np.nanmax(np.abs(a - b) / np.abs(b))) if np.isfinite(b).any() else 0.
say(T == len(d) and len(syms) >= 140, f"{len(syms)} shares, {T} sessions, volumes up to session {last + 1} ({d[last]})"); q = np.where(np.isfinite(P), np.nan_to_num(money) / np.where(np.isfinite(P), P, 1), 0); say(np.abs(A(lambda o: o["q"]) - q).max() <= 1e-6 * q.max(), "volumes unpacked twice")
ga = A(lambda o: o["A"]); raw = L.atr(H, Lo, Cl); say(off(ga, raw) < 1e-9 and (np.isfinite(ga) == np.isfinite(raw))[7:].all(), f"the usual daily range: largest difference {off(ga, raw):.1e}")
for k, n in dict(m=20, q=60, y=250, c=0).items():
    m, s, pl = (A(lambda o, z=z: o["L"][k][z]) for z in ("m", "s", "p")); a = n - 1 if n else int(np.flatnonzero(np.diff(yr))[0]) + 1; w = slice(a, last + 1); rm, rs = R[k]; pm = F[k][0]; e = [off(m[w], rm[w]), off(s[w], np.where(np.isfinite(rm), np.fmax(rs, .5 * raw), np.nan)[w]), off(pl[w], pm[w])]
    say(max(e) < 1e-7 and (np.isfinite(m[w]) == np.isfinite(rm[w])).all() and np.isnan(m[:a]).all() and np.isnan(m[last + 1:]).all(), f"{ {'m': '1 month', 'q': '3 months', 'y': '1 year', 'c': 'since January'}[k]}: {np.isfinite(m).sum()} values, largest difference of line, band and plain average {e[0]:.1e}, {e[1]:.1e}, {e[2]:.1e}")
for k, nm in (("l", "since the low"), ("b", "since the busiest day")):
    m, s, pl = (np.array([np.nan if O[x]["L"][k][z][last] is None else O[x]["L"][k][z][last] for x in syms], float) for z in ("m", "s", "p")); e = [off(m, R[k][0][last]), off(pl, F[k][0][last]) if k == "l" else 0]; say(max(e) < 1e-7 and (np.isfinite(m) == np.isfinite(R[k][0][last])).all(), f"{nm}: {np.isfinite(m).sum()} shares on the last day, largest difference {max(e):.1e}")
i0 = int(np.flatnonzero(d == day)[0]); worst = 0
for j, s in enumerate(syms):
    X = O[s]["L"]["d"]; sq = sm = s2 = 0.; pp = []
    for t in range(i0, last + 1):
        if q[t, j] > 0: sq += q[t, j]; sm += q[t, j] * P[t, j]; s2 += q[t, j] * P[t, j] ** 2; pp.append(P[t, j])
        if sq: m_ = sm / sq; sd = max(np.sqrt(max(0, s2 / sq - m_ * m_)), .5 * np.nan_to_num(raw[t, j])); worst = max(worst, abs(X["m"][t] / m_ - 1), abs(X["s"][t] - sd) / m_, abs(X["p"][t] / np.mean(pp) - 1))
    if X["m"][last] is not None and np.isfinite(Cl[last, j]) and sq: worst = max(worst, abs(X["z"] - (Cl[last, j] - m_) / sd), abs(X["u2"] / (m_ + 2 * sd) - 1), abs(X["za"] - (Cl[last, j] - m_) / raw[last, j]))
say(worst < 1e-6, f"a line from {day}, added up day by day: largest difference {worst:.1e}")
bad = tot = 0; wd = 0.
for j, s in enumerate(syms):
    kq = np.where(q[:, j] > 0, q[:, j], np.nan); w = np.zeros(T)
    for t in range(last + 1):
        if q[t, j] > 0: b = min(last, max(t, 249)); w[t] = min(q[t, j] / (np.nanmean(kq[max(0, b - 249):b + 1]) * 250), .5)
    wd = max(wd, np.abs(w - O[s]["w"]).max())
    for h in O[s]["H"]:
        if h["c"] is None: bad += h["sum"] != 0 or h["win"] is not None; continue          # not listed yet: nobody holds it
        lots, rest = [], 1.
        for t in range(min(h["T"], last) + 1):
            if w[t]: lots = [x * (1 - w[t]) for x in lots] + [w[t]]; rest *= 1 - w[t]
            else: lots.append(0.)
        lots = np.array(lots); ix = np.arange(len(lots)); lo_, hi_ = np.where(np.isfinite(Lo[ix, j]), Lo[ix, j], P[ix, j]), np.where(np.isfinite(H[ix, j]), H[ix, j], P[ix, j]); hi_ = np.maximum(hi_, lo_ + 1e-9); c = h["c"]; use = lots > 0; win = (lots * np.clip((c - lo_) / (hi_ - lo_), 0, 1))[use].sum() / lots.sum(); tot += 1
        bad += not (abs(win - h["win"]) < .02 and abs(rest - h["older"]) < 1e-9 and abs((lots * P[ix, j])[use].sum() / lots.sum() / h["avg"] - 1) < 1e-9 and abs(h["sum"] + h["older"] - 1) < 1e-6)
say(bad == 0 and wd < 1e-12, f"holders on {tot} days and shares: part in profit, average cost and part older than the chart as in the pile of lots ({bad} wrong)")
print("ALL THE SAME" if not BAD else f"{BAD} WRONG"); sys.exit(bool(BAD))
