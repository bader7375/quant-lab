"""Round 112, made AFTER the exam (information for the screen, nothing here was a registered test): the ground under the map's real height (the stock model's own score),
the sizes of the facts that held, and what they say when they are added up. R112_OPEN=1 python3 after112.py ground | scale"""
import sys, json, os, numpy as np, pandas as pd, lib112 as L, design112 as D
assert L.OPEN, "needs R112_OPEN=1"
SB = [-2.22, -1.5, -.75, 0, .75, 1.5]; SN = ["at the buy line or below", "-2.2 to -1.5", "-1.5 to -0.8", "-0.8 to 0", "0 to 0.8", "0.8 to 1.5", "above 1.5"]; HN = ["0-33", "33-67", "67-100"]; WN = ["not storm", "storm"]
PER = [("04-12", "sa_old", "2004-01-01", "2012-12-31"), ("13-19", "sa", "2013-01-01", "2019-12-31"), ("20-26", "sa", "2020-01-01", "2026-12-31")]; EXTRA = ("23-26", "sa", "2023-01-01", "2026-12-31")
HELD = ["model", "high", "family", "raised", "steadyprice", "pays"]


def score(B):
    """the number the map draws: the ranker's own percentile (the library's prediction is turned into one, as r106's library_book does)."""
    m = B["F"]["model"]; return m if B["name"] == "sa" else pd.DataFrame(np.where(B["el"], m, np.nan)).rank(axis=1, pct=True).values


def rows(mk, a, b, h=40):
    B = L.load(mk); s = score(B); ab = L.result(B, h); O = B["Of"]; T = len(O); raw = np.full(O.shape, np.nan, "float32"); raw[:T - h - 1] = O[1 + h:] / O[1:T - h] * (.998 / 1.002) - 1; o = []
    for t in L.weeks(B, a, b, h):
        g = np.flatnonzero(B["el"][t] & np.isfinite(ab[t]) & np.isfinite(B["S"][t]) & np.isfinite(s[t])); o.append(pd.DataFrame(dict(t=B["dates"][t], s=np.digitize(B["S"][t][g], SB, right=True), h=np.clip((s[t][g] * 3).astype(int), 0, 2), wx=int(B["ms"][t] <= L.STORM), above=ab[t][g], raw=raw[t][g])))
    return pd.concat(o)


def patches(q): g = q.groupby(["wx", "s", "h"]); return pd.DataFrame(dict(n=g.size(), above=100 * g.above.mean(), raw=100 * g.raw.mean(), won=100 * g.raw.apply(lambda x: (x > 0).mean()), worst=100 * g.raw.quantile(.1)))


def ground():
    R = {n: rows(m, a, b) for n, m, a, b in PER + [EXTRA]}; P = {n: patches(q) for n, q in R.items()}; ALL = patches(pd.concat([R[n] for n, *_ in PER])); mk = pd.concat([R[n] for n, *_ in PER]).groupby("wx"); o = {}; base = {WN[w]: dict(won=round(100 * float((g.raw > 0).mean())), raw=round(100 * float(g.raw.mean()), 1)) for w, g in mk}
    print("result above the market over 40 sessions, all years (2004-12, 2013-19, 2020-26) | share that made money after costs | stock-weeks. * = the same sign in all three periods, each with 50 stock-weeks or more"); print("an average stock on an average week:", base)
    for w in (0, 1):
        print(f"\n{WN[w]:28s}" + "".join(f"{'model ' + x:>42s}" for x in HN))
        for s in range(7):
            r = f"{SN[s]:28s}"
            for h in range(3):
                k = (w, s, h); v = [float(P[n].above.get(k, np.nan)) if k in P[n].index and P[n].n[k] >= 50 else np.nan for n, *_ in PER]; a = ALL.loc[k] if k in ALL.index else None
                if a is None: r += f"{'-':>42s}"; continue
                same = np.isfinite(v).all() and len({np.sign(x) for x in v}) == 1; late = P["23-26"].above.get(k, np.nan); o[f"{w}|{s}|{h}"] = dict(n=int(a.n), above=round(float(a.above), 1), won=int(round(a.won)), raw=round(float(a.raw), 1), worst=round(float(a.worst), 0), by=[None if np.isnan(x) else round(x, 1) for x in v], late=None if np.isnan(late) else round(float(late), 1), same=bool(same)); r += f"{a.above:+5.1f} ({v[0]:+5.1f},{v[1]:+5.1f},{v[2]:+5.1f}) {a.won:3.0f}% {int(a.n):5d}{' *' if same else '  '}"
            print(r)
    val = lambda n, k: float(P[n].above[k]) if k in P[n].index and P[n].n[k] >= 50 else np.nan; K = [k for k in ALL.index if np.sign(val("04-12", k)) == np.sign(val("13-19", k)) != 0]; dr = {}
    for w, nm in ((None, "all"), (0, "not storm"), (1, "storm")):
        q = [k for k in K if w is None or k[0] == w]; dr[nm] = dict(agreed=len(q), **{t: [int(sum(np.sign(val(n, k)) == np.sign(val("13-19", k)) for k in q)), int(sum(np.isfinite(val(n, k)) for k in q))] for t, n in (("kept", "20-26"), ("late", "23-26"))}); print(f"drawn at the end of 2019 (2004-12 and 2013-19 agree), {nm}: {len(q)} patches; right again in 2020-26: {dr[nm]['kept'][0]} of {dr[nm]['kept'][1]}; in 2023-26: {dr[nm]['late'][0]} of {dr[nm]['late'][1]}")
    print(f"\npatches with the same sign in all three periods: {sum(v['same'] for v in o.values())} of {len(o)}"); json.dump(dict(edges=SB, names=SN, base=base, drawn2019=dr, patches=o), open(os.path.join(L.HERE, "ground112_model.json"), "w"), indent=1)


def scale():
    E = json.load(open(os.path.join(L.HERE, "exam112.json")))["tables"]; W = {k: E[f"sa|{k}"]["calm"]["20-26"]["spread"] for k in HELD}; tot = sum(W.values()); print("sizes, taken from 2020-26 (not storm, heavy third minus light third in points):", {k: round(v, 2) for k, v in W.items()}); O = {}
    P0 = [("04-08", "sa_old", "2004-01-01", "2008-12-31"), ("09-12", "sa_old", "2009-01-01", "2012-12-31"), ("13-16", "sa", "2013-01-01", "2016-12-31"), ("17-19", "sa", "2017-01-01", "2019-12-31"), ("20-26", "sa", "2020-01-01", "2026-12-31"), ("23-26", "sa", "2023-01-01", "2026-12-31")]
    for nm in ("the stock model alone", "the scale: six facts that held, by size"):
        r = f"  {nm:42s}"
        for n, m, a, b in P0:
            B = L.load(m); s = B["P"]["model"] if nm.startswith("the stock") else sum(w * (B["P"][k] if k in B["P"] else .5) for k, w in W.items()) / tot; q = L.judge(s, L.result(B, 40), B["el"], L.weeks(B, a, b, 40, "not storm")); q = q[np.isfinite(q[:, 1])]; O[f"{nm}|{n}"] = (100 * q[:, 1].mean(), 100 * q[:, 2].mean()); r += f" | {n} {100*q[:, 1].mean():+5.1f}/{100*q[:, 2].mean():+5.2f} t{L.nw(q[:, 1]):+4.1f}"
        print(r)
    json.dump(dict(sizes=W, check={k: list(map(float, v)) for k, v in O.items()}), open(os.path.join(L.HERE, "scale112.json"), "w"), indent=1)


def storms(B, a, b):
    """how many separate storms: runs of storm closes, joined when less than 20 sessions lie between them."""
    d = B["dates"]; i = np.flatnonzero((np.nan_to_num(B["ms"], nan=9.) <= L.STORM) & (d >= a) & (d <= b)); return 0 if not len(i) else int(1 + (np.diff(i) >= 20).sum())


def ground_us():
    """the US has no stock model: the ground is the stretch alone, by weather, the 200 most traded shares."""
    B = L.load("us"); ab = L.result(B, 40); O = B["Of"]; T = len(O); raw = np.full(O.shape, np.nan, "float32"); raw[:T - 41] = O[41:] / O[1:T - 40] * (.998 / 1.002) - 1; PU = [("90-03", "1990-01-01", "2003-12-31"), ("04-19", "2004-01-01", "2019-12-31"), ("20-26", "2020-01-01", "2026-12-31")]; R = {}
    for n, a, b in PU:
        o = []
        for t in L.weeks(B, a, b, 40): g = np.flatnonzero(B["el"][t] & np.isfinite(ab[t]) & np.isfinite(B["S"][t])); o.append(pd.DataFrame(dict(s=np.digitize(B["S"][t][g], SB, right=True), wx=int(B["ms"][t] <= L.STORM), above=ab[t][g], raw=raw[t][g])))
        R[n] = pd.concat(o)
    o = []
    for t in L.weeks(B, "2023-01-01", "2026-12-31", 40): g = np.flatnonzero(B["el"][t] & np.isfinite(ab[t]) & np.isfinite(B["S"][t])); o.append(pd.DataFrame(dict(s=np.digitize(B["S"][t][g], SB, right=True), wx=int(B["ms"][t] <= L.STORM), above=ab[t][g])))
    Y = pd.concat(o); late = lambda w, s: (lambda x: round(100 * float(x.mean()), 1) if len(x) >= 50 else None)(Y.above[(Y.wx == w) & (Y.s == s)]); A = pd.concat(R.values()); o = {}; base = {WN[w]: dict(won=round(100 * float((g.raw > 0).mean())), raw=round(100 * float(g.raw.mean()), 1)) for w, g in A.groupby("wx")}; print("US, an average stock on an average week:", base)
    for w in (0, 1):
        for s in range(7):
            q = A[(A.wx == w) & (A.s == s)]; v = [100 * float(x.above[(x.wx == w) & (x.s == s)].mean()) if ((x.wx == w) & (x.s == s)).sum() >= 50 else np.nan for x in R.values()]; same = np.isfinite(v).all() and len({np.sign(x) for x in v}) == 1
            if len(q): o[f"{w}|{s}"] = dict(n=len(q), above=round(100 * float(q.above.mean()), 1), won=round(100 * float((q.raw > 0).mean())), raw=round(100 * float(q.raw.mean()), 1), by=[None if np.isnan(x) else round(x, 1) for x in v], late=late(w, s), same=bool(same)); print(f"  {WN[w]:10s}{SN[s]:26s}{o[f'{w}|{s}']['above']:+5.1f} ({', '.join(f'{x:+.1f}' for x in v)}) won {o[f'{w}|{s}']['won']}%  {len(q)} stock-weeks{' *' if same else ''} | since 2023 {late(w, s)}")
    print("separate storms, US:", {n: storms(B, a, b) for n, a, b in PU}, "| Saudi:", {n: storms(L.load(m), a, b) for n, m, a, b in PER}); json.dump(dict(edges=SB, names=SN, base=base, patches=o, storms=dict(us=sum(storms(B, a, b) for _, a, b in PU), sa=sum(storms(L.load(m), a, b) for _, m, a, b in PER), us23=storms(B, "2023-01-01", "2026-12-31"), sa23=storms(L.load("sa"), "2023-01-01", "2026-12-31"))), open(os.path.join(L.HERE, "ground112_us.json"), "w"), indent=1)


if __name__ == "__main__": dict(ground=ground, scale=scale, ground_us=ground_us)[sys.argv[1]]()
