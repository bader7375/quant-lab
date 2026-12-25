"""Round 135, part C: the frozen rebound rule (rounds 107 to 111) on the map's kind of list, before its zone may be painted there.
The busy list: every evening the 200 shares with the highest money traded x square root of their daily swing, out of the 1,000 most traded.
R131_OPEN=1 python3 partc135.py          -> partc135.json, the four lines C1 to C4 of PREREG.md and what the page shows
R131_OPEN=1 python3 partc135.py check    the same rule, one evening at a time with the frozen code of round 107 (rebound107.evening), on 60 evenings: same shares in the zone?"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r107", "../r134", "../r131")]
import facts134 as F
from facts131 import eligible, ffill
P = F.P; CALM, LEAD, DIP, DEEP, HOLD = -.59, .8, -1.5, -2.22, 20; FIRST = "2005-01-01"
ERAS = [("2005-12", "2005-01-01", "2012-12-31"), ("2013-19", "2013-01-01", "2019-12-31"), ("2020-26", "2020-01-01", "2026-12-31"), ("2023-26", "2023-01-01", "2026-12-31"), ("2005-26", "2005-01-01", "2026-12-31")]


def tables():
    """prices since 2003 as tables: closes, opens to trade at, daily moves, swing, z3, S, the middle money of 60 sessions, which shares may be bought, money rank."""
    dates, cols, M = P.load(); M = {k: np.asarray(v) for k, v in M.items()}; big = np.load(f"{P.DIR}/big.npy"); el, med = eligible(M["c"], M["v"], M["val"], big, dates); f = int(np.searchsorted(dates.values, np.datetime64("2003-01-01"))); rk = pd.DataFrame(np.where(el[f:], med[f:], np.nan)).rank(axis=1, ascending=False, method="first").values
    c = ffill(np.asarray(M["c"][f - 5:], "float32"), 60)[5:]; o = np.asarray(M["o"][f:], "float32"); of = pd.DataFrame(np.where(np.isfinite(o) & (o > 0), o, c)).bfill(limit=3).values.astype("float64"); lc = np.log(ffill(np.asarray(M["c"][f:], "float64"))); med = np.asarray(med[f:], "float64"); del M, el, big, o, c
    r = np.clip(np.diff(lc, axis=0, prepend=np.full((1, lc.shape[1]), np.nan)), -.25, .25); sd = F.std60(r); z = lambda k: F.rolls(r, k, max(1, int(.8 * k))) / (F.lag(sd, k) * np.sqrt(k)); z3 = z(3); S = (z(10) + z(20) + z(60)) / 3; up = lc - F.lag(lc, 120); return dict(dates=dates[f:], cols=cols, lc=lc, r=r, of=of, sd=sd, z3=z3, S=S, up=up, med=med, rk=rk)


def member(D, name):
    """the list of every evening (sessions x shares)"""
    rk = D["rk"]
    if name == "busy": q = np.where(rk <= 1000, np.log(np.where(D["med"] > 0, D["med"], np.nan)) + .5 * np.log(np.where(D["sd"] > 0, D["sd"], np.nan)), np.nan); return pd.DataFrame(q).rank(axis=1, ascending=False, method="first").values <= 200
    return rk <= int(name)


def zone(D, el):
    """the frozen rule on one list. -> in the zone (sessions x shares), the weather of the list, the strength place"""
    n = np.maximum((el & np.isfinite(D["r"])).sum(1), 1); m = np.where(el & np.isfinite(D["r"]), D["r"], 0.).sum(1) / n; w = F.rolls(m[:, None], 60, 48)[:, 0] / (F.lag(F.std60(m[:, None])[:, 0], 60) * np.sqrt(60)); up = pd.DataFrame(np.where(el, D["up"], np.nan)).rank(axis=1, pct=True).values
    with np.errstate(invalid="ignore"): calm = w > CALM; Z = np.where(calm[:, None], (up >= LEAD) & (D["z3"] <= DIP), D["S"] <= DEEP) & el & np.isfinite(w)[:, None]
    return Z, w, up


def trades(D, el, Z, w, late=0, again=False):
    """every buy (a share already held is not bought again, unless again=True: then every evening in the zone counts). y = before costs, x = the average share of the list over the same days."""
    of, T = D["of"], len(D["dates"]); f = int(np.searchsorted(D["dates"].values, np.datetime64(FIRST))); t, j = np.nonzero(Z); g = t >= f; t, j = t[g], j[g]; a, b = F.bounce(of, D["z3"], (t + late).astype("int64"), j.astype("int64"), HOLD); g = (a >= 0) & (b >= 0); t, j, a, b = t[g], j[g], a[g], b[g]
    dr = of[1:] / of[:-1] - 1; ok = el[:-1] & np.isfinite(dr) & (np.abs(dr) < 2); A = np.cumprod(1 + np.r_[0., np.where(ok, dr, 0.).sum(1) / np.maximum(ok.sum(1), 1)])
    if not again:
        o = np.lexsort((t, j)); keep = []; js, free = -1, 0
        for k in o:
            if j[k] != js: js, free = j[k], 0
            if t[k] >= free: keep.append(k); free = b[k]
        k = np.array(keep); t, j, a, b = t[k], j[k], a[k], b[k]
    e = np.zeros(Z.shape, "int16")                                                        # which evening in a row
    for q in range(1, T): e[q] = np.where(Z[q], e[q - 1] + 1, 0)
    e[0] = Z[0]; q = pd.DataFrame(dict(t=t, j=j, day=D["dates"].values[t], y=np.minimum(of[b, j] / of[a, j] - 1, 2.), x=A[b] / A[a] - 1, held=b - a, calm=w[t] > CALM, nth=e[t, j])); return q.sort_values(["t", "j"], ignore_index=True)


net = lambda y, side=.002: (1 + y) * (1 - side) / (1 + side) - 1


def clus(v, day):
    m = pd.Series(v).groupby(day.values.astype("datetime64[M]")).agg(["sum", "count"]); a = v.mean(); return float(a / (((m["sum"] - a * m["count"]) ** 2).sum() ** .5 / len(v)))


def numbers(q, side=.002):
    n = net(q.y, side); d = n - q.x; yrs = max((q.day.max() - q.day.min()).days / 365.25, .5) if len(q) else 1
    return dict(n=int(len(q)), a_year=round(len(q) / yrs), won=round(100 * float((n > 0).mean())), mean=round(100 * float(n.mean()), 2), average=round(100 * float(q.x.mean()), 2), better=round(100 * float(d.mean()), 2), t=round(clus(d.values, q.day), 1), worst_tenth=round(100 * float(np.percentile(n, 10)), 1), lost10=round(100 * float((n <= -.10).mean())), held=round(float(q.held.mean()), 1))


def main():
    assert P.OPEN; t0 = time.time(); D = tables(); print(f"tables {time.time()-t0:.0f} s", flush=True); O = {}; cut = lambda q, e: q[(q.day >= e[1]) & (q.day <= e[2])]; say = lambda v: f"{v['n']:6d} buys ({v['a_year']} a year), {v['won']}% won, mean {v['mean']:+.2f}% after costs, average share {v['average']:+.2f}%, better by {v['better']:+.2f} (t {v['t']:+.1f}), worst tenth {v['worst_tenth']:+.1f}%, lost 10% or more: {v['lost10']}%, held {v['held']} sessions"
    for nm in ("busy", "200", "1000"):
        el = member(D, nm); Z, w, up = zone(D, el); q = trades(D, el, Z, w); O[nm] = {e[0]: numbers(cut(q, e)) for e in ERAS}; print(f"\n== list {nm}: {el[-1].sum()} shares tonight, weather {w[-1]:+.2f}")
        for e in ERAS: print(f"  {e[0]}  " + say(O[nm][e[0]]))
        for half, g in (("calm", q.calm), ("other", ~q.calm)):
            O[nm][half] = {e[0]: numbers(cut(q[g], e)) for e in ERAS}
            for e in ERAS: print(f"  {half:5s} {e[0]}  " + say(O[nm][half][e[0]]))
        if nm != "busy": continue
        l = trades(D, el, Z, w, late=1); O["late"] = {e[0]: numbers(cut(l, e)) for e in ERAS}; O["cost08"] = {e[0]: numbers(cut(q, e), .004) for e in ERAS}; print("  bought one open later, 2005-26  " + say(O["late"]["2005-26"])); print("  costs 0.8%, 2005-26  " + say(O["cost08"]["2005-26"]))
        f = int(np.searchsorted(D["dates"].values, np.datetime64(FIRST))); cnt = Z[f:].sum(1); c = w[f:] > CALM; dd = D["dates"].values[f:]; O["evenings"] = {}
        for e in ERAS: g = (dd >= np.datetime64(e[1])) & (dd <= np.datetime64(e[2])); O["evenings"][e[0]] = dict(calm_share=round(100 * float(c[g].mean())), none_calm=round(100 * float((cnt[g & c] == 0).mean())), none_other=round(100 * float((cnt[g & ~c] == 0).mean())), mean_calm=round(float(cnt[g & c].mean()), 1), mean_other=round(float(cnt[g & ~c].mean()), 1)); print("  evenings", e[0], O["evenings"][e[0]])
        z = trades(D, el, Z, w, again=True); O["nth"] = {}
        for lab, g in (("1", z.nth == 1), ("2", z.nth == 2), ("3 to 5", (z.nth >= 3) & (z.nth <= 5)), ("6 or later", z.nth >= 6)): O["nth"][lab] = numbers(z[g]); print(f"  evening in the zone {lab:10s} " + say(O["nth"][lab]))
        for lab, g in (("strongest or deepest 3 of the evening", None),): r = q.copy(); r["o"] = np.where(r.calm, -up[r.t, r.j], D["S"][r.t, r.j]); g = r.groupby("t").o.rank(method="first") <= 3; O["first3"] = {e[0]: numbers(cut(q[g], e)) for e in ERAS}; [print(f"  {lab}, {e[0]}  " + say(O["first3"][e[0]])) for e in ERAS]
    E4 = [e[0] for e in ERAS[:4]]; good = lambda v: v["mean"] > 0 and v["better"] > 0; L = {"C1 busy list: above 0 after costs and better than the average share in all four windows": all(good(O["busy"][e]) for e in E4), "C2 the same on 1-200 and 1-1,000 in 2020-26 and 2023-26": all(good(O[n][e]) for n in ("200", "1000") for e in E4[2:]), "C3 busy list 2005-26: above 0 at 0.8% costs and one open later": O["cost08"]["2005-26"]["mean"] > 0 and O["late"]["2005-26"]["mean"] > 0, "C4 busy list 2005-26: both halves better than the average share": all(O["busy"][h]["2005-26"]["better"] > 0 for h in ("calm", "other"))}
    print(); [print(f"  {'HOLDS' if v else 'FAILS'}  {k}") for k, v in L.items()]; print("  =>", "the zone may be painted on the map's list" if all(L.values()) else "only shares of Rebound 100's own list can be favourites", f"| {time.time()-t0:.0f} s"); O["lines"] = {k: bool(v) for k, v in L.items()}; json.dump(O, open(os.path.join(HERE, "partc135.json"), "w"), indent=0)


def check(n=60):
    """the frozen evening of round 107 gets the same closes and the same list, one evening at a time, and must find the same shares."""
    import rebound107 as RB
    D = tables(); el = member(D, "busy"); Z, w, up = zone(D, el); T = len(D["dates"]); cl = pd.DataFrame(np.exp(D["lc"])); rng = np.random.default_rng(135); bad = seen = 0; worst = 0.
    for t in sorted(rng.choice(np.arange(800, T), n, replace=False)):
        j = np.flatnonzero(el[t - 120:t + 1].any(0)); e = RB.evening(cl.iloc[:t + 1, j], cl.iloc[:t + 1, j], 9., el=el[t - 120:t + 1][:, j]); calm = e["weather"] > CALM; a = e["el"] & ((e["up"] >= LEAD) & (e["z3"] <= DIP) if calm else e["S"] <= DEEP); bad += int((a != Z[t, j]).sum()); seen += int(a.sum()); worst = max(worst, abs(e["weather"] - w[t]))
    print(f"{n} evenings, {seen} shares in the zone with the frozen code, {bad} differences, weather at most {worst:.4f} apart"); sys.exit(int(bad > 0))


if __name__ == "__main__": check() if sys.argv[1:] == ["check"] else main()
