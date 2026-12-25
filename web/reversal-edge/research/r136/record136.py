"""Round 136, for the page: what the final version (formula A, repaired tail table) did month by month, how deep the breaks were, and what the broken promises cost on average.
Nothing is chosen here. R131_OPEN=1 python3 record136.py old|new      -> <root>/record_<old|new>.json, then: python3 record136.py join  -> record136.json"""
import os, sys, json, time, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", ".")]
import learn136 as N, second136 as S2, facts136 as F
K, LST = 99, "busy"; WIN = {"1994-2004": (1994, 2004), "2008-12": (2008, 2012), "2013-19": (2013, 2019), "2020-26": (2020, 2026), "2023-26": (2023, 2026)}


def cost(B, rows, h, x, side):
    """what the promise cost on average by the forecast: the mean of max(level - price, 0) (floor) or max(price - level, 0) (ceiling), as a share of today's price; and what it really cost."""
    D = B.D; per = D.dates.to_period("Q"); first = {q: int(np.argmax(per == q)) for q in per.unique()}; qr = per[D.ti[rows]]; out = np.full(len(rows), np.nan); lk = np.log(1 - x if side == "d" else 1 + x); a, b, w = S2.near(h)
    for q in qr.unique():
        i = np.flatnonzero(qr == q); g = rows[i]; s = B.sig[h][g]; p = B.p[h][g]; T = {u: B.table(u, first[q], K, LST) for u in {a, b}}; vol = np.exp(s) * np.sqrt(h); f = lambda z: S2.below(T[a], z, p, s) * (1 - w) + (w * S2.below(T[b], z, p, s) if w else 0.); z0 = lk / vol; o = np.zeros(len(g)); E = -15. if side == "d" else 15.; n = 240; e = np.linspace(0, 1, n + 1); pv = None
        for k in range(n + 1):                                                                          # the area under the chances from the level outwards (dense near the level)
            z = z0 + (E - z0) * e[k] ** 2; v = (f(z) if side == "d" else 1 - f(z)) * np.exp(z * vol); o += 0 if pv is None else np.abs(z - zp) * vol * (v + pv) / 2; pv, zp = v, z
        out[i] = o
    r = D.z[f"R{h}"][rows].astype("float64"); return out, np.where(np.isfinite(r), np.maximum((1 - x) - (1 + r), 0) if side == "d" else np.maximum((1 + r) - (1 + x), 0), np.nan)


def restored(kind):
    f = f"{N.ROOT if kind == 'new' else S2.OLD}/book.pkl"
    if kind == "old": D = N.Data(S2.OLD); D.err = D.err.reshape(-1, 3); D.first = {y: int(np.searchsorted(D.dates.values, np.datetime64(f"{y}-01-01"))) for y in range(1985, 2006)}; yrs = range(1988, 2005)
    else: D = N.Data(); D.first[2027] = len(D.dates); yrs = range(2007, 2028)
    if not os.path.exists(f): B = S2.Book(D, yrs); pickle.dump(dict(b=B.b, cal=B.cal, sig=B.sig, p=B.p), open(f, "wb")); return B
    B = object.__new__(S2.Book); q = pickle.load(open(f, "rb")); B.D = D; B.b, B.cal, B.sig, B.p = q["b"], q["cal"], q["sig"], q["p"]; B.ev = np.unique(D.ti); B.row = np.searchsorted(B.ev, D.ti); B.H = {}; return B


def run(kind):
    t0 = time.time(); B = restored(kind); D = B.D; print(f"{kind}: formula ready, {time.time()-t0:.0f} s", flush=True); win = {k: v for k, v in WIN.items() if (k == "1994-2004") == (kind == "old")}; yrs = range(min(a for a, b in win.values()), max(b for a, b in win.values()) + 1); rows = np.flatnonzero(D.busy & np.isin(D.year, yrs)); O = dict(months={}, years={}, depth={}, cost={}, touch={})
    C, Q, Y = S2.promises(B, rows, (21,), (.05, .10, .15, .20), K, LST); mon = np.array([str(x)[:7] for x in D.dates.values[D.ti[rows]].astype("datetime64[D]")]); yr = D.year[rows]
    for s in "du":
        c = C.index((21, .10, s)); f = pd.DataFrame(dict(t=D.ti[rows], m=mon, q=Q[:, c], y=Y[:, c])).dropna(); f["k"] = f.groupby("t").q.rank(method="first"); a = f[f.k <= 20].groupby("m").agg(y=("y", "mean"), q=("q", "mean")); b = f.groupby("m").y.mean(); O["months"][s] = {m: [round(100 * float(a.y[m]), 1), round(100 * float(a.q[m]), 1), round(100 * float(b[m]), 1)] for m in a.index}
    print(f"months, {time.time()-t0:.0f} s", flush=True)
    for h, x in ((21, .05), (21, .10), (21, .15), (42, .10), (42, .20), (10, .10)):
        for s in "du":
            q, y = cost(B, rows, h, x, s); r = D.z[f"R{h}"][rows].astype("float64"); lo = D.z[f"{'lo' if s == 'd' else 'hi'}{h}"][rows].astype("float64"); brk = (r < -x) if s == "d" else (r > x); tch = (lo < -x) if s == "d" else (lo > x); o = {}
            for w, (a, b) in win.items():
                g = (yr >= a) & (yr <= b) & np.isfinite(y) & np.isfinite(q); o[w] = dict(n=int(g.sum()), fair=round(100 * float(q[g].mean()), 3), came=round(100 * float(y[g].mean()), 3), broke=round(100 * float(brk[g].mean()), 1), touched=round(100 * float(tch[g].mean()), 1), deeper=round(100 * float(y[g & brk].mean()), 1))
                k = pd.Series(q[g]).rank(pct=True).values; o[w]["by"] = [[round(100 * float(q[g][(k > u) & (k <= v)].mean()), 3), round(100 * float(y[g][(k > u) & (k <= v)].mean()), 3)] for u, v in ((0, .25), (.25, .5), (.5, .75), (.75, 1))]
            O["cost"][f"{h}|{int(100*x)}|{s}"] = o; print(f"  {h} sessions, {'floor' if s == 'd' else 'ceiling'} {100*x:.0f}%: " + "; ".join(f"{w}: by the forecast {v['fair']:.2f}, came {v['came']:.2f} (of 100 paid for the share), broke {v['broke']}, touched {v['touched']}, {v['deeper']} deep" for w, v in o.items()) + f" | {time.time()-t0:.0f} s", flush=True)
    json.dump(O, open(f"{N.ROOT}/record_{kind}.json", "w"), indent=0)


def join():
    a, b = (json.load(open(f"{N.ROOT}/record_{k}.json")) for k in ("old", "new")); O = dict(months={s: a["months"][s] | b["months"][s] for s in "du"}, cost={k: a["cost"][k] | b["cost"][k] for k in a["cost"]}); json.dump(O, open(os.path.join(HERE, "record136.json"), "w"), indent=0)
    for s, nm in (("d", "floors"), ("u", "ceilings")):
        m = pd.DataFrame(O["months"][s], index=["safe", "promised", "all"]).T; print(nm, len(m), "months; none of the 20 safest broke in", int((m.safe == 0).sum()), "; more than 10 of 100 in", int((m.safe > 10).sum()), "; worst:", ", ".join(f"{k} {v:.0f} (all {m['all'][k]:.0f})" for k, v in m.safe.sort_values(ascending=False).head(10).items()))
        for w, (x, y) in WIN.items(): g = [k for k in m.index if x <= int(k[:4]) <= y]; print("   ", w, "safe %.1f promised %.1f all %.1f" % tuple(m.loc[g].mean()))


if __name__ == "__main__": join() if sys.argv[1] == "join" else run(sys.argv[1])
