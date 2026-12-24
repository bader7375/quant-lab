"""Round 118: a brake for the income books. Information, not proof (2020-26 is already opened).   R114_OPEN=1 R117_OPEN=1 python3 brake118.py"""
import os, sys, pickle, json, numpy as np, pandas as pd, time, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, x)) for x in ("../r117", "../r114")]
import lib114 as L, books114 as B, explore114c as C3, explore114d as D4, lib117 as L7, books117 as B7, exam117 as X7
P = [("05-08", "2005-01-01", "2008-12-31"), ("09-12", "2009-01-01", "2012-12-31"), ("13-19", "2013-01-01", "2019-12-31"), ("20-26", "2020-01-01", "2026-12-23"), ("23-26", "2023-01-01", "2026-12-23"), ("09-26", "2009-01-01", "2026-12-23"), ("05-26", "2005-01-01", "2026-12-23")]
f = lambda e, E=P: "  ".join(f"{n} {100*p['g']:+5.1f}/{100*p['dd']:4.1f}" for n, p in ((n, B.perf(e, a, b)) for n, a, b in E))


def meas(k, n=60):                                            # the storm measure of a group, from its average daily move
    s = k.rolling(60, min_periods=40).std(); return (k.rolling(n, min_periods=int(.8 * n)).sum() / (s.shift(n) * np.sqrt(n))).fillna(-9).values


if __name__ == "__main__":
    assert L.OPEN and L7.OPEN; t0 = time.time(); W = B.World(score=pickle.load(open(os.path.join(L.BASE, "r114", "score_open.pkl"), "rb"))["score"]); T, N = W.el.shape; bl = np.broadcast_to(np.isin(W.grp, ["bond", "muni", "preferred"])[None, :], (T, N)); rs = C3.bill(W.dates); rt = rs.values; bi = (1 + rs).cumprod()
    r = np.log(W.C.ffill()).diff().where(W.el.shift(1).fillna(False) & bl); k = np.log1p((np.exp(r) - 1).mean(axis=1).fillna(0)); w60 = meas(k); assert np.allclose(w60, C3.weather(W, bl)); print("bills" + " " * 53 + f(bi))
    def run(form, line=-.59, w=.025, meter=None, rate=rt, WW=W, **g): m = (w60 if meter is None else meter) > line; kw = {} if form == "none" else dict(regime=m, leave=form == "out"); return WW.go([WW.engine("both", mask=bl, w=w, **kw)], rate=rate, **g)
    R = {}; print("\n1. forms of the discount book (growth a year / worst fall)")
    for form, line in (("none", 0), ("no buys", -.59), ("no buys", -1.18), ("out", -.59), ("out", -1.18)):
        for w in (.025, .0375, .05): e, i, t = run(form, line, w); R[(form, line, w)] = (e, i.iloc[:, 0]); print(f"{form + ('' if form == 'none' else f' below {line}'):22s}{100*w:5.2f}% places, {len(t)/21.98:4.0f} trades a year, in {100*i.iloc[:, 0].loc['2009':].mean():2.0f}%   {f(e)}")
    print("\n2. chosen each January by past years only"); forms = [("none", 0), ("no buys", -.59), ("no buys", -1.18), ("out", -.59), ("out", -1.18)]; wf = pd.Series(0., W.dates); inv = pd.Series(0., W.dates); ch = {}; bare = {}
    for y in range(2009, 2027):
        q = {v: B.perf(R[(*v, .025)][0], "2005-01-01", f"{y-1}-12-31") for v in forms}; v = max(q, key=lambda x: q[x]["g"] / max(q[x]["dd"], .01)); w = max([w for w in (.025, .0375, .05) if B.perf(R[(*v, w)][0], "2005-01-01", f"{y-1}-12-31")["dd"] <= .12] or [.025]); ch[y] = (*v, w); e, i = R[ch[y]]; wf.loc[str(y)] = e.pct_change().fillna(0).loc[str(y)]; inv.loc[str(y)] = i.loc[str(y)]
    we = (1 + wf.loc["2008-12-31":]).cumprod(); print("choices: " + "  ".join(f"{y}: {c[0]}{'' if c[0] == 'none' else ' ' + str(c[1])}, {100*c[2]:.2f}%" for y, c in ch.items())); EP = [p for p in P if p[0] not in ("05-08", "05-26")]; print(f"{'the book that follows the choice':58s}{f(we, EP)}"); print(f"{'the plain form, 2.5%':58s}{f(R[('none', 0, .025)][0], EP)}")
    # the same book without bills, for the pot
    def nobill(c): e, i, _ = run(c[0], c[1], c[2], rate=None); return e, i.iloc[:, 0]
    po = pickle.load(open(os.path.join(L.BASE, "r107", "risk111.pkl"), "rb"))[("8 x 7.5% + 20 x 3.75%", .002, 0)][:2]; print("\n4. the pot: Rebound 100 x1.5 first"); base = D4.pot(*po, bl=rs); print(f"{'rest in bills':58s}{f(base)}"); PT = {}
    for nm, c in (("plain form 2.5%", ("none", 0, .025)), ("out below -0.59, 2.5%", ("out", -.59, .025)), ("out below -0.59, 3.75%", ("out", -.59, .0375)), ("out below -0.59, 5%", ("out", -.59, .05)), ("out below -1.18, 5%", ("out", -1.18, .05)), ("no buys below -0.59, 5%", ("no buys", -.59, .05))): PT[nm] = D4.pot(*po, *R[c], rs); print(f"{nm:58s}{f(PT[nm])}")
    pw = D4.pot(*po, we.reindex(W.dates).ffill().fillna(1.), inv, rs, start="2008-12-31"); print(f"{'the book that follows the choice':58s}{f(pw, EP)}")
    last = ch[2026]; print(f"\n5. stress of the form chosen last: {last}"); S5 = {}
    for nm, g in (("as it is", {}), ("0.8% costs", dict(side=.004)), ("a day late", dict(late=1)), ("both", dict(side=.004, late=1))): S5[nm] = run(*last[:2], last[2], **g)[0]; print(f"{nm:58s}{f(S5[nm])}")
    WT = B.World(tax=.3, score=W.score); print(f"{'30% of payouts lost to tax':58s}{f(run(*last[:2], last[2], WW=WT)[0])}")
    for ln in (-.3, -.9, -1.5): print(f"{'brake line ' + str(ln):58s}{f(run('out' if last[0] == 'none' else last[0], ln, last[2])[0])}")
    for n in (40, 90): print(f"{'measure over ' + str(n) + ' sessions':58s}{f(run('out' if last[0] == 'none' else last[0], -.59, last[2], meter=meas(k, n))[0])}")
    print("\n3. the twins book with its own brake, 2.5% places"); V = B7.World(score=pickle.load(open(os.path.join(L7.DATA, "score_open.pkl"), "rb"))["score"]); r7 = np.log(V.C.ffill()).diff().where(V.el.shift(1).fillna(False)); k7 = np.log1p((np.exp(r7) - 1).mean(axis=1).fillna(0)); m7 = meas(k7); lp = np.log(V.C.ffill()); hi = (lp - lp.rolling(250, min_periods=100).max()).values
    for nm, mk in (("all papers", None), ("only near their high", np.broadcast_to(hi > -.15, V.el.shape))):
        for form, line in (("none", 0), ("no buys", -.59), ("out", -.59), ("out", -1.18)):
            g = V.engine("both", mask=mk); m = m7 > line
            if form != "none": g["regime"] = m; g["exit"] = g["exit"] | (~m[:, None] if form == "out" else False)
            e = V.go([g])[0]; print(f"{nm + ', ' + form + ('' if form == 'none' else f' below {line}'):58s}{f(e, [('16-19', '2016-01-01', '2019-12-31')] + P[3:5])}")
    br = [y for y in range(2010, 2021) if ch[y][0] != "none"]; q = lambda e, n: B.perf(e, *[(a, b) for m, a, b in P if m == n][0]); pl = R[("none", 0, .025)][0]; four = ("09-12", "13-19", "20-26", "23-26"); ch5 = lambda **g: (1 + sum((run(*ch[y][:2], ch[y][2], **g)[0].pct_change().fillna(0).where(W.dates.year == y, 0.) for y in range(2009, 2027))).loc["2008-12-31":]).cumprod(); c8, cl = ch5(side=.004), ch5(late=1); print(f"\n{'the choice, 0.8% costs':58s}{f(c8, EP)}\n{'the choice, a day late':58s}{f(cl, EP)}")
    z = [(f"1 a braked form picked in at least 9 of 11 Januaries 2010-2020 (got {len(br)})", len(br) >= 9), ("2 worst fall 2020-26 at most 12%, growth 3 points above bills in all four periods", q(we, "20-26")["dd"] <= .12 and all(q(we, n)["g"] >= q(bi, n)["g"] + .03 for n in four)), ("3 growth per point of fall 2009-26 above the plain form's", q(we, "09-26")["g"] / q(we, "09-26")["dd"] > q(pl, "09-26")["g"] / q(pl, "09-26")["dd"]), ("4 pot 2020-26: 1.5 points more, at most 3 points deeper", q(pw, "20-26")["g"] - q(base, "20-26")["g"] >= .015 and q(pw, "20-26")["dd"] - q(base, "20-26")["dd"] <= .03), ("5 above bills in all four periods with 0.8% costs, and a day late", all(q(x, n)["g"] > q(bi, n)["g"] for x in (c8, cl) for n in four))]
    print("\nLines"); [print(("HOLDS " if ok else "FAILS ") + nm) for nm, ok in z]; pickle.dump(dict(we=we, inv=inv, ch=ch, R=R, pot=pw, base=base), open(os.path.join(L.BASE, "r114", "brake118.pkl"), "wb")); print(f"{time.time()-t0:.0f}s")
