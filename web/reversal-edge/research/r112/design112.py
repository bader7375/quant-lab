"""Round 112, sections 4 and 5 of PREREG.md, design years only (2004-19 Saudi, 1990-2019 US): which of the 16 things hold, how often nonsense would, and which build of the height wins.
python3 design112.py things | nonsense | builds"""
import sys, json, os, numpy as np, pandas as pd, lib112 as L
SW = [("04-08", "sa_old", "2004-01-01", "2008-12-31"), ("09-12", "sa_old", "2009-01-01", "2012-12-31"), ("13-16", "sa", "2013-01-01", "2016-12-31"), ("17-19", "sa", "2017-01-01", "2019-12-31")]
UW = [("90-99", "us", "1990-01-01", "1999-12-31"), ("00-03", "us", "2000-01-01", "2003-12-31"), ("04-12", "us", "2004-01-01", "2012-12-31"), ("13-19", "us", "2013-01-01", "2019-12-31")]
SS = [("04-12", "sa_old", "2004-01-01", "2012-12-31"), ("13-19", "sa", "2013-01-01", "2019-12-31")]; US = [("90-03", "us", "1990-01-01", "2003-12-31"), ("04-19", "us", "2004-01-01", "2019-12-31")]
OUT = os.path.join(L.HERE, "design112.json"); M = {}


def mk(n):
    if n not in M: M[n] = L.load(n); M[n]["X"] = {h: L.result(M[n], h) for h in (20, 40)}
    return M[n]


def one(score_of, wins, weather, h=40):
    """score_of(market) -> table of places. -> per window (link, spread, t of link, weeks) and all weeks together."""
    o = {}; al = []
    for n, m, a, b in wins:
        B = mk(m); s = score_of(B)
        if s is None: continue
        q = L.judge(s, B["X"][h], B["el"], L.weeks(B, a, b, h, weather)); q = q[np.isfinite(q[:, 1])] if len(q) else q
        if len(q) < 8: continue
        o[n] = (q[:, 1].mean(), 100 * q[:, 2].mean(), L.nw(q[:, 1]), len(q)); al.append(q)
    if not al: return o, None
    a = np.vstack(al); return o, (a[:, 1].mean(), 100 * a[:, 2].mean(), L.nw(a[:, 1]), len(a))


def fact(k, money):
    def g(B):
        if k not in B["F"]: return None
        return np.where(np.isfinite(B["F"][k]), B["P"][k], np.nan)          # judged only on stocks for which it is known
    return g


def weight_of(sa, sall, us, uall, k):
    """the gate of section 4."""
    s = [v[0] > 0 for v in sa.values()]; okS = len(s) >= 2 and (all(s) if len(s) == 2 else sum(s) >= len(s) - 1) and sall is not None and sall[2] >= 1.0
    if k == "model": return 2 if okS else 0
    u = [v[0] > 0 for v in us.values()]; okU = len(u) > 0 and sum(u) >= max(1, len(u) - 1) and uall[0] > 0
    return (2 if okU else 1) if okS else 0


def cells(o, wins): return " ".join(f"{100*o[n][0]:+5.1f}/{o[n][1]:+5.2f}" if n in o else "      -    " for n, *_ in wins)


def things():
    R = {}; hd = lambda w: " ".join(f"{n:>11s}" for n, *_ in w)
    for h in (40, 20):
        for wx, (s_, u_) in (("not storm", (SW, UW)), ("storm", (SS, US))):
            print(f"\n== {wx}, {h} sessions: rank link x 100 / heavy third minus light third in points\n{'':13s} SAUDI {hd(s_)} |   all   t  | US {hd(u_)} |   all   t")
            for k in L.FACTS:
                g = fact(k, 0); a, A = one(g, s_, wx, h); u, U = one(g, u_, wx, h) if k != "model" else ({}, None); w = weight_of(a, A, u, U, k) if h == 40 and wx == "not storm" and k != "deep" else None; R[f"{k}|{wx}|{h}"] = dict(sa={n: list(map(float, v)) for n, v in a.items()}, sall=None if A is None else list(map(float, A)), us={n: list(map(float, v)) for n, v in u.items()}, uall=None if U is None else list(map(float, U)), weight=w)
                f = lambda z: f"{100*z[0]:+5.1f} {z[2]:+5.1f}" if z is not None else "     -     "
                print(f"{k:13s}       {cells(a, s_)} | {f(A)} |    {cells(u, u_)} | {f(U)}" + ("" if w is None else f"   -> weight {w}"))
    W = {k: R[f"{k}|not storm|40"]["weight"] for k in L.FACTS if k != "deep"}; ST = {}
    for k, w in W.items():
        v = [x[0] for x in R[f"{k}|storm|40"]["sa"].values()]; ST[k] = (w if len(v) and all(x > 0 for x in v) else 0) if k != "steadyprice" else (w if all(x > 0 for x in v) else -max(w, 1) if all(x < 0 for x in v) else 0)
    print("\nweights, not storm:", {k: w for k, w in W.items() if w}, "\nweights, storm:    ", {k: w for k, w in ST.items() if w}); json.dump(dict(R=R, weights=W, storm=ST), open(OUT, "w"), indent=1)


def nonsense(n=200, seed=112):
    """made-up scores that drift as slowly as real ones: half like prices (a week's memory of 0.86), half like dividends (0.995)."""
    rng = np.random.default_rng(seed); w = []; res = {}
    for name, m, a, b in SW + UW:
        B = mk(m); ii = L.weeks(B, a, b, 40, "not storm"); N = len(B["cols"]); X = B["X"][40]; S = rng.standard_normal((n, N)); rho = np.where(np.arange(n) < n // 2, .86, .995)[:, None]; acc = []
        for t in ii:
            S = rho * S + np.sqrt(1 - rho ** 2) * rng.standard_normal((n, N)); g = B["el"][t] & np.isfinite(X[t])
            if g.sum() < 15: continue
            r = S[:, g].argsort(1).argsort(1).astype(float); r -= r.mean(1, keepdims=True); x = pd.Series(X[t][g]).rank().values; x -= x.mean(); acc.append((r @ x) / np.sqrt((r ** 2).sum(1) * (x ** 2).sum()))
        res[name + m[:2]] = np.array(acc)
    sa = [res[n_ + "sa"] for n_, *_ in SW]; us = [res[n_ + "us"] for n_, *_ in UW]; ps = pu = 0
    for i in range(n):
        s = sum(x[:, i].mean() > 0 for x in sa) >= 3 and L.nw(np.concatenate([x[:, i] for x in sa])) >= 1; u = sum(x[:, i].mean() > 0 for x in us) >= 3 and np.concatenate([x[:, i] for x in us]).mean() > 0; ps += s; pu += s and u
    print(f"of {n} made-up scores {ps} pass in Saudi ({100*ps/n:.0f}%), {pu} pass in both markets ({100*pu/n:.0f}%); so among 15 things about {15*ps/n:.1f} would pass Saudi and {15*pu/n:.1f} both by luck alone"); J = json.load(open(OUT)); J["nonsense"] = dict(n=n, saudi=ps / n, both=pu / n); json.dump(J, open(OUT, "w"), indent=1)


def groups(P, W, el, skip=()):
    """a group's score = the average place of its members, counted by their weights (a negative weight turns the thing round)."""
    o = {}
    for g, ks in L.GROUP.items():
        z = [(abs(W[k]), P[k] if W[k] > 0 else 1 - P[k]) for k in ks if W.get(k) and k in P and k not in skip]
        if z: o[g] = sum(w * p for w, p in z) / sum(w for w, _ in z)
    return o


def height(B, build, W, ST):
    """the stock's weight, 0 to 1, at every close."""
    st = np.nan_to_num(B["ms"], nan=9.) <= L.STORM; P = B["P"]; out = []; lead = "model" if "model" in P else "mom"
    for w in (W, ST):
        if build == "B0": out.append(P[lead]); continue
        if build == "B1": g = groups(P, w, B["el"]); out.append(sum(g.values()) / len(g) if g else P[lead])
        else: g = groups(P, w, B["el"], skip=(lead,)); out.append(.5 * P[lead] + .5 * sum(g.values()) / len(g) if g else P[lead])
    return L.place(np.where(st[:, None], out[1], out[0]), B["el"])


def builds():
    J = json.load(open(OUT)); W, ST = J["weights"], J["storm"]; o = {}
    print(f"height of the map: rank link x 100 / heavy third minus light third (40 sessions), design years\n{'':6s} not storm: SAUDI {' '.join(f'{n:>11s}' for n, *_ in SW)} |   all   t  | US {' '.join(f'{n:>11s}' for n, *_ in UW)} |   all   t  || storm: Saudi {' '.join(f'{n:>11s}' for n, *_ in SS)} US {' '.join(f'{n:>11s}' for n, *_ in US)}")
    for b in ("B0", "B1", "B2"):
        g = lambda B, b=b: height(B, b, W, ST); a, A = one(g, SW, "not storm"); u, U = one(g, UW, "not storm"); s, _ = one(g, SS, "storm"); v, _ = one(g, US, "storm"); o[b] = dict(sa=a, sall=A, us=u, uall=U)
        print(f"{b:6s}                  {cells(a, SW)} | {100*A[0]:+5.1f} {A[2]:+5.1f} |    {cells(u, UW)} | {100*U[0]:+5.1f} {U[2]:+5.1f} ||              {cells(s, SS)}    {cells(v, US)}")
    best = max(o, key=lambda b: o[b]["sall"][2]); print("the build with the highest Saudi t:", best); J["build"] = best; J["builds"] = {b: dict(saudi_t=float(v["sall"][2]), saudi_link=float(v["sall"][0]), us_t=float(v["uall"][2]), us_link=float(v["uall"][0])) for b, v in o.items()}; json.dump(J, open(OUT, "w"), indent=1)


if __name__ == "__main__":
    for a in sys.argv[1:]: dict(things=things, nonsense=nonsense, builds=builds)[a]()
