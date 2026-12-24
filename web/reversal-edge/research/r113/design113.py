"""Round 113, design step (PREREG.md step 1): every version on the design years only (to 2019).  python3 design113.py"""
import lib113 as L, numpy as np, pandas as pd, json, os, pickle, time
E = [("91-12", "1991-01-01", "2012-12-31"), ("13-19", "2013-01-01", "2019-12-31")]; E2 = [("08-12", "2008-01-01", "2012-12-31"), ("13-19", "2013-01-01", "2019-12-31")]
if __name__ == "__main__":
    t0 = time.time(); assert not L.OPEN; R = L.school(); print(f"school: {len(R)} monthly rows, {R.f.nunique()} funds, {R.t.min().date()} to {R.t.max().date()}, last outcome {R.end.max().date()}  {time.time()-t0:.0f}s", flush=True); us = L.rd(L.find("VFINX")).adjclose
    F = L.panel(L.F_, "1991-01-01", fund=True); FS = L.panel({s: s for s in L.sect()}, "1991-01-01", fund=True); EE = L.panel(L.E_, "2008-01-01", etf=True); ES = L.etf_panel("2008-01-01"); print("sector ETFs usable at the start of", {y: int(ES["elig"].loc[f"{y}-01":].iloc[0].sum()) for y in (2008, 2013, 2019)}, flush=True); out = {}
    lr = {k: L.learn(P, R, us, first=1991 if k in ("F", "FS") else 2007) for k, P in (("F", F), ("FS", FS), ("E", EE), ("ES", ES))}; print(f"models {time.time()-t0:.0f}s", flush=True)
    def show(nm, P, W, d, eras, start): e, inv, tu = L.account(P["C"], P["X"], W, d, P["bill"]); e = e.loc[start:]; o = [L.perf(e, a, b) for _, a, b in eras]; return e, o, float(inv.loc[start:].mean()), tu
    bl = lambda P, eras: [L.perf((1 + P["bill"].fillna(0)).cumprod(), a, b)["g"] for _, a, b in eras]
    for tag, sets, vers, fn in (("W", (("long funds", "F", F, E, "1990-12-31"), ("ETFs", "E", EE, E2, "2007-12-31")), ["W1", "W2", "W3", "W4", "W5", "W6", "W7", "HOLD", "HOLDRP"], L.wide), ("S", (("sector funds", "FS", FS, E, "1990-12-31"), ("sector ETFs", "ES", ES, E2, "2007-12-31")), ["S1", "S2", "S3", "S4", "S5", "HOLD"], L.sector)):
        for lab, key, P, eras, start in sets:
            d = L.months(P["C"].index); d = d[P["C"].index[d] >= pd.Timestamp(start) - pd.Timedelta(days=35)]; b = bl(P, eras); print(f"\n{lab}: growth a year / worst fall (growth above the bill per fall); bills made " + ", ".join(f"{100*x:.1f}% in {e[0]}" for x, e in zip(b, eras)))
            for v in vers:
                kw = dict(learned=lr[key]); kw.update(dict(weather=L.weather(P["C"], P.get("elig"))) if tag == "S" else {}); e, o, inv, tu = show(v, P, fn(P, d, v, **kw), d, eras, start); s = [(x["g"] - y) / max(x["dd"], .01) for x, y in zip(o, b)]; out[f"{key}|{v}"] = dict(perf=[[round(x["g"], 4), round(x["dd"], 4)] for x in o], score=[round(x, 3) for x in s], invested=round(inv, 3), turnover=round(tu, 2))
                print(f"  {v:7s}" + "  ".join(f"{e_[0]} {100*x['g']:+5.1f}/{100*x['dd']:4.1f} ({z:+.2f})" for e_, x, z in zip(eras, o, s)) + f"   invested {100*inv:3.0f}%, turned over {tu:.1f}x a year", flush=True)
    sp = pd.concat([us.loc["1990-12-31":]]); print("\nS&P 500 fund  " + "  ".join(f"{n} {100*L.perf(sp, a, b)['g']:+5.1f}/{100*L.perf(sp, a, b)['dd']:4.1f}" for n, a, b in E)); ch = {}
    for tag, a, b in (("W", "F", "E"), ("S", "FS", "ES")):
        q = {v[len(a) + 1:]: min(o["score"]) for v, o in out.items() if v.startswith(a + "|") and "HOLD" not in v and min(o["score"]) > 0 and out[b + v[len(a):]]["score"][1] > 0}; ch[tag] = max(q, key=q.get) if q else None; print(tag, "smaller score over the two design periods:", {k: round(z, 2) for k, z in q.items()}, "-> chosen:", ch[tag])
    json.dump(dict(table=out, chosen=ch), open(os.path.join(L.HERE, "design113.json"), "w"), indent=1); print(f"{time.time()-t0:.0f}s")
