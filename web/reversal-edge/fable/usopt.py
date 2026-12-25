"""The standing part of the third class on the Stocks page, "US options" (document lab/usopt): the frozen forecast of round 136 and the days on which each share reported.
The page works out the chances itself, every evening, from the prices it gets anyway (terminal/src/js/49-usopt.js). It needs from here:
  b      the straight-line formula (23 weights for 5, 10, 21 and 42 sessions), taught on all evenings whose results were known on the day of the seal
  T      the tail table: how often a share ended that many expected swings lower or higher (2 without/with a report x 4 levels of wildness), as whole numbers per 100,000
  G, m   how far reports came from the expected day; what two report days are worth in normal days
  off    the middle of the page's shares minus the middle of the research list, for the five swings (measured over the last 75 evenings)
  sh     per share: money traded a day against the list, and its reports: sessions before the last known evening, date, worth
  shown  what the page prints for a promise: the lowest figure that came true for such promises in any window (RESULTS.md of round 136)
Nothing private and no prices are in it. The file itself is not kept in the repository.
Usage: RE_WORK=<work> R131_OPEN=1 python3 usopt.py <us/latest.json of the page> <out.json>"""
import os, sys, json, pickle, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, "..", "research"); [sys.path.insert(0, os.path.join(RES, p)) for p in ("r131", "r132", "r133", "r136")]
import facts136 as F, learn136 as N, second136 as S2
SEAL = "2026-12-25"; LAST = 2027      # the formula that would be taught in January 2027: every evening whose 42 sessions were over
WINDOWS = (("fresh", "1994-2004"), ("fresh", "2000-04"), ("design", "2013-19"), ("design", "2017-19"), ("seen", "2020-26"), ("seen", "2023-26"))


def shown():
    """promise -> the lowest figure that came true, for floors (d) and ceilings (u). Points of the six groups; the page draws straight lines between them."""
    J = json.load(open(os.path.join(RES, "r136", "second136.json"))); O = {}
    for s in "du":
        P = [[r for r in J[a][f"line 1, {w}|{s}"]] for a, w in WINDOWS]; pts = [[0, 0]]
        for k in range(6): q = float(np.mean([w[k][3] for w in P])); t = min(w[k][4] - w[k][3] for w in P); pts.append([round(q, 1), round(min(q + t, q), 1)])
        O[s] = pts + [[100, round(pts[-1][1] + .3, 1)]]
    return O


def trim(row):
    """the counts below each bin edge without the leading zeros and the closing ones: [first edge, values per 100,000 ...]"""
    v = np.round(1e5 * row).astype(int); a = int(np.argmax(v > 0)) - 1; b = int(np.argmax(v >= 100000)); return [a] + v[a:b + 1].tolist()


def days(d, M, rep, back=760):
    """the reports of each share: sessions before the last evening, date, worth (the two days against the quiet swing before them, as in facts136.build)"""
    o, h, l, c = (np.asarray(M[x], "float64") for x in "ohlc"); lc = np.log(F.ffill(c, 10)); v, *_ = F.dayvar(o, h, l, c, lc); ok = np.isfinite(v); v0 = np.where(ok, v, 0.); flag = np.zeros_like(ok); n = len(d); O = {}
    for j, ks in rep.items(): flag[ks, j] = True; flag[np.minimum(ks + 1, n - 1), j] = True
    CQ, NQ = F.cum(np.where(flag, 0., v0)), F.cum((ok & ~flag).astype("float32")); q63 = np.sqrt(np.where(F.back(NQ, 63) >= 30, F.back(CQ, 63) / np.maximum(F.back(NQ, 63), 1), np.nan))
    for j, ks in rep.items():
        r = []
        for x in ks[ks >= n - back]: b = q63[x - 1, j] if x else np.nan; w = min((v0[x, j] + v0[x + 1, j]) / b ** 2, F.FIFTY) if x + 1 < n and np.isfinite(b) and b > 0 else None; r += [int(x - (n - 1)), int(d[x].strftime("%Y%m%d")), None if w is None else round(float(w), 3)]
        if r: O[j] = r
    return O


def make(latest, out):
    t0 = time.time(); q = pickle.load(open(f"{N.ROOT}/book.pkl", "rb")); D = N.Data(); D.first[LAST] = len(D.dates); B = object.__new__(S2.Book); B.D = D; B.b, B.cal, B.sig, B.p = q["b"], q["cal"], q["sig"], q["p"]; B.ev = np.unique(D.ti); B.row = np.searchsorted(B.ev, D.ti); B.H = {}
    G, m = B.cal[LAST]; K, L = json.load(open(os.path.join(RES, "r136", "choose136.json")))["pick"].split("|"); T = {h: B.table(h, len(D.dates), int(K), L) for h in N.HZ}
    U = json.load(open(latest)); syms = [r["sym"] for r in U["scan"]]; dates, cols, M, big, a = F.tables(); ci = {s: j for j, s in enumerate(cols)}; page = [s for s in syms if s in ci]; js = np.array([ci[s] for s in page]); TT = len(dates); g0 = TT - 800; d = dates[g0:]; mm = {k: np.asarray(M[k][g0:])[:, js] for k in M}
    el, med = F.eligible(np.asarray(M["c"][g0:]), np.asarray(M["v"][g0:]), np.asarray(M["val"][g0:]), big[g0:], d); ev = np.unique(D.ti)[-75:]; rep = F.reports(d, page, ext=np.r_[F.calendar(dates)[g0:]])
    O, XP, *_ = F.build(d, page, mm, ev - g0, rep, None, outcomes=False, step_list=(np.isfinite(mm["c"]), np.where(np.isfinite(med[:, js]), med[:, js], 1e6)))
    R = {(int(t), int(s)): i for i, (t, s) in enumerate(zip(D.ti, D.z["si"]))}; ix = np.array([R.get((int(t + g0), int(js[c])), -1) for t, c in zip(O["ti"], O["si"])]); k = ix >= 0; off = [round(float((XP[f"m{w}"][k] - D.col(f"m{w}")[ix[k]]).mean()), 4) for w in F.WIN]
    # money traded a day against the middle of the research list, on the last evening of the table
    last = D.ti.max(); g = D.ti == last; money = dict(zip(D.z["si"][g].tolist(), D.col("money")[g].tolist())); mid = float(np.median(np.log(med[last - g0][np.isin(np.arange(len(cols)), D.z["si"][g & D.busy])])))
    r = days(d, mm, rep[0]); sh = {s: {"m": round(float(money.get(int(js[j]), np.log(max(np.nan_to_num(med[-1, js[j]]), 1.)) - mid)), 3)} | ({"r": r[j]} if j in r else {}) for j, s in enumerate(page)}
    doc = dict(v=1, seal=SEAL, asof=str(d[-1])[:10], taught=str(D.dates[D.first[LAST] - N.GAP])[:10], b={str(h): [round(float(x), 6) for x in B.b[LAST, h]] for h in N.HZ}, m=round(m, 4), G=[round(float(x), 5) for x in G], T={str(h): [trim(T[h][i, j]) for i in range(2) for j in range(4)] for h in N.HZ}, off=off, mid=round(mid, 4), sh=sh, shown=shown())
    json.dump(doc, open(out, "w"), separators=(",", ":"), allow_nan=False); print(os.path.getsize(out), "bytes;", len(sh), "shares,", sum("r" in x for x in sh.values()), "with days of results; list offset", off, "; shown", doc["shown"], f"| {time.time()-t0:.0f} s"); return doc


if __name__ == "__main__": make(*sys.argv[1:3])
