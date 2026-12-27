"""Round 144 on the page: writes the document lab/usiv (what option prices expect, per share) and the numbers for the sentence "when the market fell hard".
R131_OPEN=1 R144_OPEN=1 python3 page144.py iv <out.json> <us/latest.json of the page> <evening>        the option swing of every share on the page with quotes, the level, the joined chance table, what may be shown
R131_OPEN=1 R144_OPEN=1 python3 page144.py storm                                                        floors and ceilings when the average share fell or rose hard, 1994-2004 and 2007-26 -> storm144.json
R131_OPEN=1 R144_OPEN=1 python3 page144.py numbers                                                      js/497-usornumbers.js of the page
R131_OPEN=1 R144_OPEN=1 python3 page144.py check <store> <empty folder>                                  the page's program against the research code
No prices are written, only swings. Source of the quotes: DoltHub, post-no-preference/options (CC BY-SA 4.0)."""
import os, sys, json, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import learn144 as L4
from learn144 import N, S2, J, F, HZ, OUT
AGE = 1; CUT = [(80, 90), (90, 95), (95, 98), (98, 100)]


def shown():
    """the page's table: from what the formula promised to the lowest figure that came true (round 136)."""
    return json.load(open(os.path.join(F.P.TOP, "usopt", "usopt.json")))["shown"]


def low(q, tab): x = np.array(tab, float); return np.interp(100 * q, x[:, 0], x[:, 1])


def iv(out, scan, evening):
    import exam144 as X4
    D, opt, base = X4.data(); B = L4.Joined(D, base, opt); per = D.dates.to_period("Q"); first = {q: int(np.argmax(per == q)) for q in per.unique()}; Q = pd.Period(evening, "Q"); t0 = first[Q] if Q in first else len(D.dates); T = {}
    for h in HZ:
        t = B.table(h, t0, 99, "busy"); T[h] = []
        for r in np.round(t.reshape(-1, t.shape[-1]) * 1e5).astype(int): a = int(np.argmax(r > 0)); b = int(np.argmax(r >= 1e5)); T[h].append([a] + r[a:b + 1].tolist())
    nxt = len(D.dates) + 5; lev = {str(Q): [round(float(B.level[h][str(Q)]), 4) for h in F.TIMES]}; g = {h: np.isfinite(B.x[h]) & np.isfinite(B.A[h]) & (D.ti <= nxt - N.GAP) for h in F.TIMES}; lev[str(Q + 1)] = [round(-L4.SHARE * float(np.mean((B.x[h] - B.A[h])[g[h]])), 4) for h in F.TIMES]
    u = json.load(open(scan)); u = u.get("data", u); sym = [r["sym"] for r in u["scan"]]; dates = D.dates.union(pd.DatetimeIndex([evening])); dates = dates.union(pd.DatetimeIndex([dates[-1] + pd.Timedelta(days=1)])); e = int(np.flatnonzero(dates == pd.Timestamp(evening))[0]); ses, X, G = L4.charged(dates, sym, [int(evening[:4])]); k = int(np.argmax(ses == e)); assert ses[k] == e; sh = {}      # the day added at the end catches quotes later than the last session: they must not mix into the evening
    gm = np.nanmedian(G[max(0, k - 19):k + 1], 0)
    for j, s in enumerate(sym):
        if np.isfinite(X[k, j]).all(): sh[s] = dict(o=[int(round(1000 * v)) for v in X[k, j].tolist()], g=None if not np.isfinite(gm[j]) else round(100 * float(gm[j]), 1))
    json.dump(dict(v=1, asof=evening, source="DoltHub, post-no-preference/options, CC BY-SA 4.0", times=list(F.TIMES), share=L4.SHARE, level=lev, T=T, sh=sh), open(out, "w"), separators=(",", ":")); print(len(sh), "of", len(sym), "shares with option prices;", os.path.getsize(out), "bytes; level", lev)


def storm():
    """what the page would have said (never more than came true) and what held, by how far the average share had moved on the last day."""
    tab = shown(); O = {}; rowsets = []
    D = N.Data(); B = L4.formula(D, range(2007, D.year.max() + 1)); rowsets.append((D, B, np.flatnonzero(D.busy & (D.year >= 2009)), "busy")); Do = N.Data(S2.OLD); q = pickle.load(open(f"{S2.OLD}/book.pkl", "rb")); Bo = S2.Book.__new__(S2.Book); Bo.__dict__ = dict({k: v for k, v in q.items() if k not in ("D", "H")}, D=Do, H={}); Bo.ev = np.unique(Do.ti); Bo.row = np.searchsorted(Bo.ev, Do.ti); rowsets.append((Do, Bo, np.flatnonzero(Do.busy & (Do.year >= 1994) & (Do.year <= 2004)), "busy")); A = []
    for D, B, rows, lst in rowsets:
        C, P, Y = S2.promises(B, rows, HZ, F.XS, 99, lst)
        for c, (h, x, s) in enumerate(C):
            r = D.z[f"R{h}"][rows].astype(float); m = pd.Series(r).groupby(D.ti[rows]).transform("mean").values; v = low(1 - P[:, c], tab[s]); k = np.isfinite(Y[:, c]) & np.isfinite(v) & (v >= 80); A.append(pd.DataFrame(dict(h=h, s=s, v=v[k], held=1 - Y[k, c], m=m[k], t=D.dates.values[D.ti[rows][k]])))
    A = pd.concat(A); print(len(A), "promises, years", sorted(set(pd.DatetimeIndex(A.t.unique()).year)))
    for s in "du":
        z = A[A.s == s]; m = z.m if s == "d" else -z.m
        for nm, lo, hi in (("hard", -9, -.10), ("fell", -.10, -.05), ("else", -.05, 9)):
            for h in HZ:
                w = z[(z.h == h) & (m > lo) & (m <= hi)]; O[f"{s}|{nm}|{h}"] = [int(w.t.nunique())] + [[round(float(q.v.mean()), 1), round(100 * float(q.held.mean()), 1), len(q)] if len(q := w[(w.v >= a) & (w.v < b)]) >= 100 else None for a, b in CUT]; print(s, nm, h, O[f"{s}|{nm}|{h}"])
    json.dump(O, open(os.path.join(HERE, "storm144.json"), "w"), indent=1)


def numbers():
    """js/497-usornumbers.js: what the page says about the better forecast, about hard falls and about the crash buttons, from the result files alone."""
    R = lambda f: json.load(open(os.path.join(HERE, "..", f))); e = R("r144/exam144.json")["joined"]; st = json.load(open(os.path.join(HERE, "storm144.json"))); c = R("r145/crash145.json"); O = {}
    O["join"] = {w: [[h] + e["2 size"][w][str(h)][:2] for h in HZ] for w in ("2020-26", "2023-26")}; y = e["1 years"]; O["years"] = [sum(v[0] > 0 for v in y.values()), len(y)]
    O["safe"] = {w: e["3 safest"][w] for w in e["3 safest"]}; O["trap"] = [e["5 traps"]["cases"], e["5 traps"]["d"], e["5 traps"]["u"]]
    O["storm"] = {s: {k: {str(h): [st[f"{s}|{k}|{h}"][0], [None if q is None else q[:2] for q in st[f"{s}|{k}|{h}"][1:]]] for h in HZ} for k in ("hard", "fell", "else")} for s in "du"}
    O["crash"] = [[k[8:], v["n"], v["said"], v["came"], v["like"]] for k, v in c.items() if k.startswith("2000-19|")]; v = json.load(open(os.path.join(F.P.TOP, "r136", "cboe", "_SP500TR.json"))); x = pd.Series([a[1] for a in v], pd.to_datetime([a[0] for a in v])); r = (x / x.shift(21) - 1).sort_values(); out = []
    for d, q in r.items():
        if q > -.15: break
        if all(abs((d - g).days) > 200 for g, _ in out): out.append((d, q))
    O["falls"] = [[f"{d:%Y-%m}", round(100 * float(q))] for d, q in out[:6]]
    f = os.path.join(HERE, "../../fable/terminal/src/js/497-usornumbers.js"); open(f, "w").write("/* ---------- written by research/r144/page144.py (numbers) from the result files of rounds 144 and 145: do not edit by hand. falls = the deepest falls of the S&P 500 within 21 sessions since 1988, payouts included (Cboe) ---------- */\nconst OR = " + json.dumps(O, separators=(",", ":")) + ";\n"); print(os.path.getsize(f), "bytes"); print({k: O[k] for k in ("join", "years", "trap", "falls", "safe")})


def check(store, tmp):
    """the page's own program (js/49-usopt.js, run by test_usopt.cjs) against the research code: the joined swing and the chances of the last evening the research has, with the option prices of the session before."""
    import subprocess, exam144 as X4
    D, opt, base = X4.data(); B = L4.Joined(D, base, opt); m = json.load(open(store + "/uschart/market.json")); days = [f"{str(d)[:4]}-{str(d)[4:6]}-{str(d)[6:]}" for d in m["d"]]; cols = [str(c) for c in D.z["cols"]]; good = True
    evs = [t for t in np.unique(D.ti[B.new]) if str(D.dates[t])[:10] in days][-3:]
    for e in evs:
        day = str(D.dates[e])[:10]; before = str(D.dates[e - 1])[:10]; f = f"{tmp}/iv_{before}.json"; iv(f, store + "/us/latest.json", before); q = f"{tmp}/q.json"; json.dump(dict(t=[days.index(day)], h=[5, 10, 21, 42], x=[.05, .10, .20], iv=f), open(q, "w")); r = subprocess.run(["node", os.path.join(HERE, "../../fable/terminal/src/test_usopt.cjs"), store, q], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-1500:]
        P = {p["sym"]: p for p in json.loads(r.stdout)["eve"][0]}; rows = np.flatnonzero((D.ti == e) & B.new); sy = [cols[j] for j in D.z["si"][rows]]; k = [i for i, s in enumerate(sy) if s in P and P[s]["h"]["21"]["o"] is not None]; rows = rows[k]; sy = [sy[i] for i in k]; print(day, len(rows), "shares with option prices of", before)
        for h in HZ:
            page = np.array([P[s]["h"][str(h)]["s"] for s in sy]); d = np.abs(page - B.sig[h][rows]); dA = np.abs(np.array([P[s]["h"][str(h)]["A"] for s in sy]) - B.A[h][rows]); do = np.abs(np.array([P[s]["h"][str(h)]["o"] for s in sy]) - B.x[h][rows]); C, Q, _ = S2.promises(B, rows, (h,), (.05, .10, .20), 99, "busy"); qq = np.column_stack([[1 - P[s]["h"][str(h)][c[2]][[.05, .10, .20].index(c[1])] for s in sy] for c in C]); dq = np.abs(qq - Q); ok = np.quantile(d, .95) < .02 and np.quantile(dq, .95) < .01 and do.max() < .002; good &= bool(ok); print(f"  {h:2d} sessions: swing (ln) differs by {np.median(d):.4f} in the middle, {np.quantile(d, .95):.4f} for 95 of 100, {d.max():.3f} at most (formula alone {np.median(dA):.4f}, option prices {do.max():.4f}); chances by {np.median(dq):.4f}, {np.quantile(dq, .95):.4f}, {dq.max():.3f}  {'ok' if ok else 'WRONG'}")
    print("THE PAGE SAYS THE SAME" if good else "DIFFERS"); sys.exit(not good)


if __name__ == "__main__": dict(iv=iv, storm=storm, check=check, numbers=numbers)[sys.argv[1]](*sys.argv[2:])
