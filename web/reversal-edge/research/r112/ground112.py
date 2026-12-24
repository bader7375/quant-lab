"""Round 112, section 8: the ground of the map. What followed in each patch (stretch x weight x weather), Saudi.
python3 ground112.py design        2004-19 -> ground112.json      (exam: called by exam112.py once 2020-26 is open)"""
import os, sys, json, numpy as np, pandas as pd, lib112 as L, design112 as D
SB = [-99, -2.22, -1.5, -.75, 0, .75, 1.5, 99]; SN = ["at the buy line or below", "-2.2 to -1.5", "-1.5 to -0.8", "-0.8 to 0", "0 to 0.8", "0.8 to 1.5", "above 1.5"]; HN = ["light", "middle", "heavy"]; WN = ["not storm", "storm"]; F = os.path.join(L.HERE, "ground112.json")


def rows(mk, a, b, J, h=40):
    """one row per stock and week: patch, result after 0.4% costs, result above the day's average."""
    B = L.load(mk); w = D.height(B, J["build"], J["weights"], J["storm"]); ab = L.result(B, h); O = B["Of"]; T = len(O); raw = np.full(O.shape, np.nan, "float32"); raw[:T - h - 1] = O[1 + h:] / O[1:T - h] * (.998 / 1.002) - 1; out = []
    for t in L.weeks(B, a, b, h):
        g = np.flatnonzero(B["el"][t] & np.isfinite(ab[t]) & np.isfinite(B["S"][t])); out.append(pd.DataFrame(dict(t=B["dates"][t], s=np.digitize(B["S"][t][g], SB[1:-1], right=True), h=np.minimum((w[t][g] * 3).astype(int), 2), wx=int(B["ms"][t] <= L.STORM), above=ab[t][g], raw=raw[t][g])))
    return pd.concat(out)


def patches(q):
    g = q.groupby(["wx", "s", "h"]); return pd.DataFrame(dict(n=g.size(), weeks=g.t.nunique(), above=100 * g.above.mean(), raw=100 * g.raw.mean(), won=100 * g.raw.apply(lambda x: (x > 0).mean())))


def design():
    J = json.load(open(D.OUT)); a = rows("sa_old", "2004-01-01", "2012-12-31", J); b = rows("sa", "2013-01-01", "2019-12-31", J); P, A, B = patches(pd.concat([a, b])), patches(a), patches(b); o = {}
    print("past result above the market over 40 sessions, in points | the share that made money after costs | stock-weeks. Shown = 200 stock-weeks or more and the same sign in 2004-12 and 2013-19")
    for w in (0, 1):
        print(f"\n{WN[w]:28s}" + "".join(f"{x:>34s}" for x in HN))
        for s in range(7):
            r = f"{SN[s]:28s}"
            for h in range(3):
                k = (w, s, h)
                if k not in P.index: r += f"{'-':>34s}"; continue
                p = P.loc[k]; x, y = (float(q.above.get(k, np.nan)) for q in (A, B)); ok = p.n >= 200 and np.isfinite(x) and np.isfinite(y) and np.sign(x) == np.sign(y); o[f"{w}|{s}|{h}"] = dict(n=int(p.n), weeks=int(p.weeks), above=round(float(p.above), 2), raw=round(float(p.raw), 2), won=round(float(p.won), 0), first=None if np.isnan(x) else round(x, 2), second=None if np.isnan(y) else round(y, 2), show=bool(ok)); r += f"{p.above:+6.1f} ({x:+5.1f},{y:+5.1f}) {p.won:3.0f}% {int(p.n):5d}{'  ' if ok else ' x'}"
            print(r)
    print(f"\npatches shown: {sum(v['show'] for v in o.values())} of {len(o)}"); json.dump(dict(edges=SB[1:-1], names=SN, patches=o), open(F, "w"), indent=1)


def compare(periods):
    """does the ground repeat in years it was not made on?"""
    J = json.load(open(D.OUT)); G = json.load(open(F)); out = {}
    for n, a, b in periods:
        P = patches(rows("sa", a, b, J)); hit = []; w = []
        for k, v in G["patches"].items():
            i = tuple(map(int, k.split("|")))
            if v["show"] and i in P.index and P.loc[i].n >= 50: q = P.loc[i]; same = np.sign(q.above) == np.sign(v["above"]); hit.append(same); w.append((k, v["above"], round(float(q.above), 2), round(float(q.won)), int(q.n), bool(same)))
        c = np.corrcoef([x[1] for x in w], [x[2] for x in w])[0, 1] if len(w) > 2 else np.nan; out[n] = dict(patches=len(hit), same_sign=int(sum(hit)), link=round(float(c), 2), list=w); print(f"ground of 2004-19 against {n}: {sum(hit)} of {len(hit)} patches kept their sign; link between old and new patch results {c:+.2f}")
        for x in w: wx, s, h = map(int, x[0].split("|")); print(f"    {WN[wx]:10s} {SN[s]:26s} {HN[h]:7s} before {x[1]:+5.1f}  {n} {x[2]:+5.1f}  won {x[3]:3d}%  {x[4]:5d} stock-weeks {'' if x[5] else '  <- turned round'}")
    return out


if __name__ == "__main__": design()
