"""Round 113, exam (PREREG.md step 2), opened once: 2020-26 for the chosen versions, then every other version, stress lines, random books, the US pot.
R113_OPEN=1 python3 exam113.py"""
import lib113 as L, numpy as np, pandas as pd, json, os, pickle, sys, time
E = [("20-26", "2020-01-01", "2026-12-23"), ("23-26", "2023-01-01", "2026-12-23"), ("13-19", "2013-01-01", "2019-12-31"), ("08-26", "2008-01-01", "2026-12-23")]
f = lambda e: "  ".join(f"{n} {100*p['g']:+5.1f}/{100*p['dd']:4.1f}" for n, p in ((n, L.perf(e, a, b)) for n, a, b in E))


def run(P, W, d, **k): return L.account(P["C"], P["X"], W, d, P["bill"], **k)
def reb(sz):
    R = pickle.load(open(os.path.join(L.BASE, "r107", "risk111.pkl"), "rb")); k = {1: "8 x 5% + 20 x 2.5%", 1.5: "8 x 7.5% + 20 x 3.75%", 2: "8 x 10% + 20 x 5%"}[sz]; e, i, _ = R[(k, .002, 0)]; return e, i


def pot(sz, book=None, inv=None, bl=None, start="2007-12-31"):
    """Rebound first; the money it does not use sits in the book (or in bills). When Rebound takes or gives back money, the book's part of it is traded at 0.2%."""
    e, i = reb(sz); e = e.loc[start:]; i = i.reindex(e.index); free = (1 - i).clip(0, 1); r = e.pct_change().fillna(0); b = bl.reindex(e.index).ffill().fillna(0).shift(1).fillna(0) if bl is not None else 0 * r; q = book.reindex(e.index).ffill().pct_change().fillna(0) if book is not None else b
    c = .002 * free.diff().abs().fillna(0) * (inv.reindex(e.index).ffill().fillna(0) if inv is not None else 0); return (1 + r + free.shift(1).fillna(1) * q - c).cumprod()


if __name__ == "__main__":
    assert L.OPEN, "set R113_OPEN=1"; t0 = time.time(); ch = json.load(open(os.path.join(L.HERE, "design113.json")))["chosen"]; print("chosen on the design years:", ch); R = L.school(); us = L.rd(L.find("VFINX")).adjclose; out = dict(chosen=ch, lines={}, passed={})
    F = L.panel(L.F_, "1991-01-01", fund=True); FS = L.panel({s: s for s in L.sect()}, "1991-01-01", fund=True); EE = L.panel(L.E_, "2008-01-01", etf=True); ES = L.etf_panel("2008-01-01"); S = {"E": (EE, L.wide, "2007-12-31"), "F": (F, L.wide, "1990-12-31"), "ES": (ES, L.sector, "2007-12-31"), "FS": (FS, L.sector, "1990-12-31")}
    lr = {k: L.learn(S[k][0], R, us, first=1991 if k in ("F", "FS") else 2007) for k in S}; print(f"models {time.time()-t0:.0f}s", flush=True); spy = L.rd(os.path.join(L.DATA, "etf", "SPY.csv")).adjclose; bi = (1 + EE["bill"].fillna(0)).cumprod(); B = {n: L.perf(bi, a, b)["g"] for n, a, b in E}; SP = {n: L.perf(spy, a, b) for n, a, b in E}
    print(f"\n{'':34s}growth a year / worst fall\n{'government bills':34s}" + "  ".join(f"{n} {100*B[n]:+5.1f}/ 0.0" for n, _, _ in E) + f"\n{'S&P 500 fund':34s}" + f(spy)); D = {}; KEEP = {}
    for k, (P, fn, st) in S.items():
        d = L.months(P["C"].index); D[k] = d = d[P["C"].index[d] >= pd.Timestamp(st) - pd.Timedelta(days=35)]; vs = ["W1", "W2", "W3", "W4", "W5", "W6", "W7", "HOLD", "HOLDRP"] if k in "EF" else ["S1", "S2", "S3", "S4", "S5", "HOLD"]; kw = dict(learned=lr[k]); kw.update(dict(weather=L.weather(P["C"], P.get("elig"))) if k in ("ES", "FS") else {})
        for v in vs: e, i, tu = run(P, fn(P, d, v, **kw), d); KEEP[(k, v)] = (e, i); out["lines"][f"{k}|{v}"] = {n: [round(L.perf(e, a, b)[z], 4) for z in ("g", "dd")] for n, a, b in E}; print(f"{ {'E':'ETFs','F':'long funds','ES':'sector ETFs','FS':'sector funds'}[k]:13s}{v:7s}{'<- chosen' if v in ch.values() else '':12s}  " + f(e) + f"   invested {100*i.loc['2020':].mean():3.0f}%, {tu:.1f}x", flush=True)
    for tag, k, lim in (("W", "E", .15), ("S", "ES", .25)):
        v = ch[tag]; P, fn, st = S[k]; d = D[k]; kw = dict(learned=lr[k]); kw.update(dict(weather=L.weather(P["C"], P.get("elig"))) if k == "ES" else {}); W = fn(P, d, v, **kw); e, i = KEEP[(k, v)]; p = {n: L.perf(e, a, b) for n, a, b in E}; print(f"\n=== {v} on the ETFs: pass lines")
        hard = run(P, W, d, side=.004)[0]; late = run(P, W, d, late=1)[0]; idle0 = run(P, W, d, idle=False)[0]; print(f"{'0.8% costs':34s}" + f(hard)); print(f"{'one day late':34s}" + f(late)); print(f"{'free money earns nothing':34s}" + f(idle0))
        Ce = P["C"]; g = np.random.default_rng(113); have = (np.isfinite(Ce.values[d]) & np.isfinite(L.ret(Ce, 252).values[d])) if k == "E" else P["elig"].values[d]; rs = []; i20 = Ce.index[d] >= "2019-12-01"; dd = d[i20]; W20 = W[i20]; H20 = have[i20]; N = W.shape[1]
        for _ in range(400):
            pm = g.permutation(N); Q = np.zeros_like(W20)
            if k == "E": Q = W20[:, pm] * H20                                    # the on/off history of one class given to another
            else:
                key = g.random(N)                                                # the holding pattern of each place given to a random fund that can be bought
                for r in range(len(dd)):
                    can = np.flatnonzero(H20[r]); n = int(round((W20[r] > 0).sum())); o_ = can[np.argsort(key[can])][:n]; Q[r, o_] = .2
                    if r % 3 == 2: key = np.where(g.random(N) < .35, g.random(N), key)
            q = L.account(Ce.iloc[dd[0]-2:], P["X"].iloc[dd[0]-2:], Q, dd - (dd[0] - 2), P["bill"].iloc[dd[0]-2:])[0].dropna(); rs.append(L.perf(q, "2020-01-01", "2026-12-23"))
        rg = np.array([x["g"] for x in rs]); rdd = np.array([x["dd"] for x in rs]); beat = float((rg < p["20-26"]["g"]).mean()); rr = float((((rg - B["20-26"]) / rdd) < (p["20-26"]["g"] - B["20-26"]) / p["20-26"]["dd"]).mean()); print(f"400 random books 2020-26: middle {100*np.median(rg):+.1f}% / {100*np.median(rdd):.1f}%, best tenth above {100*np.quantile(rg,.9):+.1f}%; beaten {100*beat:.0f}% by growth, {100*rr:.0f}% by growth above the bill per fall")
        p0 = pot(1.5, bl=EE["bill"]); p1 = pot(1.5, e, i, EE["bill"]); pn = pot(1.5); a0, a1 = L.perf(p0, *E[0][1:]), L.perf(p1, *E[0][1:]); print(f"{'US pot: Rebound x1.5, rest idle':34s}" + f(pn)); print(f"{'US pot: Rebound x1.5 + bills':34s}" + f(p0)); print(f"{'US pot: Rebound x1.5 + '+v:34s}" + f(p1))
        A = p["20-26"]; z = [A["g"] >= B["20-26"] + .02 and p["23-26"]["g"] > B["23-26"], A["dd"] <= lim, (A["g"] - B["20-26"]) / A["dd"] > (SP["20-26"]["g"] - B["20-26"]) / SP["20-26"]["dd"], L.perf(hard, *E[0][1:])["g"] > B["20-26"] and L.perf(late, *E[0][1:])["g"] > B["20-26"], beat >= .8, a1["g"] >= a0["g"] + .02 and a1["dd"] <= a0["dd"] + .03]
        for n, (ok, t) in enumerate(zip(z, ("2 points above the bill, and above it in 2023-26", f"worst fall at most {100*lim:.0f}%", "better than the S&P 500 per fall", "0.8% costs and a day late still above the bill", "beats 80% of 400 random books", "US pot 2 points better, fall not 3 points deeper")), 1): print(f"  {n}. {t:52s} {'yes' if ok else 'NO'}")
        out["passed"][v] = [bool(x) for x in z]; out["lines"].update({f"{k}|{v}|hard": f(hard), f"{k}|{v}|late": f(late), f"{k}|{v}|idle0": f(idle0), f"{k}|{v}|random": [round(float(np.median(rg)), 4), round(float(np.quantile(rg, .9)), 4), beat, rr], f"pot|{v}": f(p1), "pot|bills": f(p0), "pot|idle": f(pn)}); print("VERDICT", v, "PASS" if all(z) else "FAIL")
    pickle.dump(dict(keep=KEEP, bill=EE["bill"], spy=spy), open(os.path.join(L.BASE, "r113", "books.pkl"), "wb")); json.dump(out, open(os.path.join(L.HERE, "exam113.json"), "w"), indent=1); print(f"{time.time()-t0:.0f}s")
