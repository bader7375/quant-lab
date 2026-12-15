"""Round 95 (PREREG.md): a pick indicator - which crossed stock to buy. Features, outcomes and models come from fable/pick.py.
Usage: RE_WORK=<work folder> python3 r95.py build | design | confirm | trunc
build    events, features and swing-trade outcomes for 2002-2012 (library) and 2013-2026 (live Saudi panel); yearly walk-forward
         models for the three targets; a prediction for every event -> $RE_WORK/r95/ (nothing is judged here)
design   design-year numbers only (2006-12, 2013-19) and the target choice -> r95_design.json (printed: r95_design.out)
confirm  the confirm years (2020-26, 2023-26) once for the chosen target; the account tests and stress -> r95_confirm.json
trunc    truncation test: features and scores computed with the data cut at six dates equal the full run's -> r95_trunc.json"""
import os, sys, json, time, shutil, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in ("../../fable", "../tadawul"): sys.path.insert(0, os.path.join(HERE, _p))
import pick as PK, library as LB, swingbook as SBk, swingrule as SR
from engine import Book
MODE = sys.argv[1] if len(sys.argv) > 1 else "build"; T0 = time.time(); say = lambda *a: print(*a, flush=True)
WORK = os.environ["RE_WORK"]; OUT = os.path.join(WORK, "r95"); MDIR = os.path.join(OUT, "models"); os.makedirs(MDIR, exist_ok=True)
YEARS = list(range(2006, 2027)); ERA_D = {"2006-12": (2006, 2012), "2013-19": (2013, 2019)}; ERA_C = {"2020-26": (2020, 2026), "2023-26": (2023, 2026)}


def books():
    import saudi
    PL = LB.panel(start="2001-01-01", end="2012-12-31"); BL = Book(C=PL["C"], O=PL["O"], elig=PL["elig"], week="W-THU")
    BY, PB = saudi.load(); PY = PB.P
    return BL, PL, BY, PB, PY


def build_rows(B, P_H, P_L, P_VAL, start, src, gate=None, pct=None):
    TB = PK.tables(B, P_H, P_L, P_VAL); ev = PK.events(B, start=start); o = PK.outcomes(B, ev, TB["idx"]); ev = pd.concat([ev, o], axis=1); ev["src"] = src
    c25 = PK.first_touch(B.ZC.values, -2.5); wx = TB["MK"]["wx"]
    ev["s1"] = c25[ev.t.values, ev.j.values] & np.isin(wx[ev.t.values], (2, 3)); ev["vol"] = B.VOL[ev.t.values, ev.j.values]; ev["zz"] = B.ZC.values[ev.t.values, ev.j.values]
    ev["s2"] = (ev.s1 & gate[ev.t.values, ev.j.values]) if gate is not None else False
    ev["pct"] = pct[ev.t.values, ev.j.values] if pct is not None else np.nan
    return ev, TB


def assemble(BL, PL, BY, PY):
    evL, TBL = build_rows(BL, PL["H"], PL["L"], PL["VAL"], "2002-06-01", "L")
    evY, TBY = build_rows(BY, PY["H"], PY["L"], PY["VAL"], "2013-01-01", "Y", gate=SR.gate(BY), pct=np.nan_to_num(BY.PCT, nan=-1.0))
    ev = pd.concat([evL, evY], ignore_index=True); ev["nev"] = ev.groupby(["src", "t"]).t.transform("size").astype(float)
    since, oa, on = PK.history(ev); ev["since"] = since.reindex(ev.index).values; ev["own_avg"] = oa.reindex(ev.index).values; ev["own_n"] = on.reindex(ev.index).values
    X = pd.concat([PK.matrix(TBL, ev[ev.src == "L"]), PK.matrix(TBY, ev[ev.src == "Y"])]).reindex(ev.index)
    return ev, X, TBL, TBY


if MODE == "build":
    BL, PL, BY, PB, PY = books(); ev, X, _, _ = assemble(BL, PL, BY, PY)
    say(f"events: {len(ev)} ({(ev.src == 'L').sum()} library 2002-12, {(ev.src == 'Y').sum()} Saudi live panel 2013-26); finished trades {ev.T1.notna().sum()}; "
        f"price-only swing candidates {int(ev.s1.sum())}, paper swing candidates {int(ev.s2.sum())} [{time.time() - T0:.0f}s]")
    for tg in PK.TARGETS: ev["P_" + tg] = np.nan
    for Y in YEARS:
        cut = pd.Timestamp(f"{Y}-01-01"); tr = ev.done_date.notna() & (ev.done_date < cut); te = ev.date.dt.year == Y
        for tg in PK.TARGETS:
            m = tr & ev[tg].notna(); bst = PK.fit(X[m], ev.loc[m, tg]); ev.loc[te, "P_" + tg] = bst.predict(X[te].values)
            bst.save_model(os.path.join(MDIR, f"{tg}_{Y}.txt")); np.save(os.path.join(MDIR, f"{tg}_{Y}_q.npy"), np.quantile(bst.predict(X[m].values), np.linspace(0, 1, 101)))
        say(f"{Y}: trained on {int(m.sum())} finished events, scored {int(te.sum())}")
    ev.to_pickle(os.path.join(OUT, "events.pkl")); X.to_pickle(os.path.join(OUT, "X.pkl")); say(f"saved {OUT}/events.pkl [{time.time() - T0:.0f}s]")


def daily_pick(ev, mask, score, a, b):
    """days with two or more candidates (all finished): the score's top pick minus the most volatile candidate's result."""
    x = ev[mask & (ev.date.dt.year >= a) & (ev.date.dt.year <= b)]; diffs, same, rows = [], 0, []
    for (src, t), g in x.groupby(["src", "t"]):
        if len(g) < 2 or g.T1.isna().any(): continue
        sp = g.loc[g[score].idxmax()] if score != "random" else None; vp = g.loc[g.vol.idxmax()]
        r_s = float(g.T1.mean()) if score == "random" else float(sp.T1); diffs.append(r_s - float(vp.T1)); same += int(score != "random" and sp.name == vp.name)
    d = np.array(diffs); n = len(d)
    if not n: return dict(days=0)
    return dict(days=n, gain=float(d.mean()), better=float((d > 0).mean()), worse=float((d < 0).mean()), same_pick=float(same / n), t=float(d.mean() / (d.std(ddof=1) / np.sqrt(n))) if n > 2 and d.std() > 0 else None)


def ic_by_year(ev, score, years):
    out = {}
    for y in years:
        x = ev[(ev.date.dt.year == y) & ev.T1.notna() & ev[score].notna()]
        out[y] = float(x[score].rank().corr(x.T1.rank())) if len(x) > 20 else None
    return out


def thirds(ev, mask, score, a, b):
    x = ev[mask & (ev.date.dt.year >= a) & (ev.date.dt.year <= b) & ev.T1.notna()]
    if len(x) < 9: return None
    q = x[score].rank(pct=True); f = lambda m: dict(n=int(m.sum()), avg=float(x.T1[m].mean()), win=float((x.T1[m] > 0).mean()), dip=float(x.dip[m].mean()))
    return dict(top=f(q > 2 / 3), mid=f((q > 1 / 3) & (q <= 2 / 3)), bottom=f(q <= 1 / 3))


fmtp = lambda x: "n/a" if x is None or not np.isfinite(x) else f"{100 * x:+.2f}%"

if MODE == "design":
    ev = pd.read_pickle(os.path.join(OUT, "events.pkl")); R = dict(targets={}, baselines={}); say("design years only: 2006-12 (library walk-forward) and 2013-19")
    for nm, sc in (("deepest stretch first", "neg_z"), ("random", "random")):
        ev["neg_z"] = -ev.zz; R["baselines"][nm] = {e: daily_pick(ev, ev.s1, sc, a, b) for e, (a, b) in ERA_D.items()}
        say(f"baseline {nm:24s} " + " | ".join(f"{e}: {v.get('days')} days, gain {fmtp(v.get('gain'))} against most volatile" for e, v in R["baselines"][nm].items()))
    for tg in PK.TARGETS:
        s = "P_" + tg; dp = {e: daily_pick(ev, ev.s1, s, a, b) for e, (a, b) in ERA_D.items()}; ic = ic_by_year(ev, s, range(2006, 2020)); th = {e: thirds(ev, ev.s1, s, a, b) for e, (a, b) in ERA_D.items()}
        pooled = sum(v["gain"] * v["days"] for v in dp.values()) / max(1, sum(v["days"] for v in dp.values()))
        R["targets"][tg] = dict(daily_pick=dp, pooled=pooled, ic=ic, thirds=th, both_positive=bool(all(v.get("gain", -1) > 0 for v in dp.values())))
        say(f"\n{tg}: daily pick against most volatile: " + " | ".join(f"{e}: {v['days']} days, gain {fmtp(v['gain'])} (better on {100 * v['better']:.0f}% of days, worse {100 * v['worse']:.0f}%, same stock {100 * v['same_pick']:.0f}%, t {v['t']:.1f})" for e, v in dp.items())
            + f" | pooled {fmtp(pooled)}")
        say("    rank correlation by year: " + " ".join(f"{y} {v:+.2f}" for y, v in ic.items() if v is not None))
        for e, v in th.items():
            if v: say(f"    {e} swing candidates by score: top third {fmtp(v['top']['avg'])} ({100 * v['top']['win']:.0f}% won, dip {fmtp(v['top']['dip'])}) | middle {fmtp(v['mid']['avg'])} | bottom {fmtp(v['bottom']['avg'])} ({100 * v['bottom']['win']:.0f}% won, dip {fmtp(v['bottom']['dip'])})")
    ok = [tg for tg in PK.TARGETS if R["targets"][tg]["both_positive"]]; R["chosen"] = max(ok, key=lambda tg: R["targets"][tg]["pooled"]) if ok else None
    say(f"\nchosen target: {R['chosen']}" if R["chosen"] else "\nno target beat the most volatile pick in both design eras: no indicator; the confirm years stay closed")
    json.dump(R, open(os.path.join(HERE, "r95_design.json"), "w"), indent=1, default=float); say(f"saved r95_design.json [{time.time() - T0:.0f}s]")


def score_table(B, ev, src, col):
    S = np.full((B.T, B.N), -9e9); x = ev[(ev.src == src) & ev[col].notna()]; S[x.t.values, x.j.values] = x[col].values; return S


def perf(eq, a, b):
    x = eq.loc[a:b].dropna()
    if len(x) < 20: return None
    yrs = (x.index[-1] - x.index[0]).days / 365.25; g = (x.iloc[-1] / x.iloc[0]) ** (1 / yrs) - 1; dd = float(-(x / x.cummax() - 1).min())
    return dict(g=float(g), dd=dd, ratio=float(g / dd) if dd > 0 else None)


if MODE == "confirm":
    D = json.load(open(os.path.join(HERE, "r95_design.json"))); assert D.get("chosen"), "the design step chose no target"
    tg = D["chosen"]; s = "P_" + tg; ev = pd.read_pickle(os.path.join(OUT, "events.pkl")); R = dict(target=tg); say(f"confirm years, once, target {tg}")
    R["daily_pick"] = {f"{k} {e}": daily_pick(ev, m, s, a, b) for k, m in (("S1", ev.s1), ("S2", ev.s2)) for e, (a, b) in ERA_C.items()}
    for k, v in R["daily_pick"].items(): say(f"daily pick {k}: {v['days']} days, gain {fmtp(v.get('gain'))} (better {100 * v.get('better', 0):.0f}%, worse {100 * v.get('worse', 0):.0f}%, same {100 * v.get('same_pick', 0):.0f}%, t {v.get('t') or 0:.1f})")
    ev["pct_rank"] = ev.pct; R["ml_rank_pick"] = {e: daily_pick(ev, ev.s2, "pct_rank", a, b) for e, (a, b) in ERA_C.items()}
    say("comparison, ML rank's pick on S2: " + " | ".join(f"{e}: gain {fmtp(v.get('gain'))} over {v.get('days')} days" for e, v in R["ml_rank_pick"].items()))
    R["ic"] = ic_by_year(ev, s, range(2020, 2027)); npos = sum(1 for v in R["ic"].values() if v is not None and v > 0)
    say("rank correlation by year: " + " ".join(f"{y} {v:+.2f}" for y, v in R["ic"].items() if v is not None) + f" -> above 0 in {npos} of 7")
    R["thirds"] = {f"{k} {e}": thirds(ev, m, s, a, b) for k, m in (("S1", ev.s1), ("S2", ev.s2)) for e, (a, b) in ERA_C.items()}
    for k, v in R["thirds"].items():
        if v: say(f"{k}: top third {fmtp(v['top']['avg'])} ({100 * v['top']['win']:.0f}% won, dip {fmtp(v['top']['dip'])}) | middle {fmtp(v['mid']['avg'])} | bottom {fmtp(v['bottom']['avg'])} ({100 * v['bottom']['win']:.0f}% won, dip {fmtp(v['bottom']['dip'])})")
    BL, PL, BY, PB, PY = books(); SY = score_table(BY, ev, "Y", s); SL = score_table(BL, ev, "L", s)
    G = SR.gate(BY); PER = {"2013-19": ("2013-01-01", "2019-12-31"), "2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31"), "2013-26": ("2013-01-01", "2026-12-31")}
    RULES = {"paper swing": dict(gate=G, wplan=SR.WPLAN, slots=12, per_day=1, base=1 / 48), "price-only swing": dict(gate=None, wplan=SR.WPLAN, slots=12, per_day=1, base=1 / 48),
             "swing 3 a day": dict(gate=G, wplan={2: (-2.5, 0.0, 40, 1.0), 3: (-2.5, 0.0, 40, 1.0)}, slots=36, per_day=3, base=1 / 72)}
    R["accounts"] = {}; fmt = lambda o: f"{100 * o['g']:+.1f}% / {100 * o['dd']:.1f}%" if o else "n/a"
    for nm, kw in RULES.items():
        for order, rk in (("most volatile first", "vol"), ("best score first", SY)):
            eq, TR = SBk.simulate(BY, start="2013-01-01", cash=False, rank=rk, **kw); R["accounts"][f"{nm} | {order}"] = {e: perf(eq, a, b) for e, (a, b) in PER.items()}
            say(f"{nm:18s} {order:20s} " + " | ".join(f"{e} {fmt(v)}" for e, v in R["accounts"][f'{nm} | {order}'].items()) + f" | {len(TR)} trades")
    for order, rk in (("most volatile first", "vol"), ("best score first", SL)):
        eq, TR = SBk.simulate(BL, start="2006-01-01", cash=False, rank=rk, wplan=SR.WPLAN, slots=12, per_day=1, base=1 / 48)
        R["accounts"][f"price-only swing 2006-12 | {order}"] = perf(eq, "2006-01-01", "2012-12-31"); say(f"price-only swing 2006-12 {order:20s} {fmt(R['accounts'][f'price-only swing 2006-12 | {order}'])} | {len(TR)} trades")
    R["stress"] = {}
    for nm, kw in (("0.8% round trip", dict(side=.004)), ("one session late", dict(late=1))):
        for order, rk in (("most volatile first", "vol"), ("best score first", SY)):
            eq, _ = SBk.simulate(BY, start="2013-01-01", cash=False, rank=rk, **RULES["paper swing"], **kw); R["stress"][f"{nm} | {order}"] = {e: perf(eq, a, b) for e, (a, b) in PER.items()}
            say(f"paper swing, {nm:16s} {order:20s} " + " | ".join(f"{e} {fmt(v)}" for e, v in R["stress"][f'{nm} | {order}'].items()))
    import lightgbm as lgb
    bar = np.zeros((BY.T, BY.N), bool)                                               # quality bar: the score at or above the 30th percentile of its year's model
    for y in range(2013, 2027):
        q = np.load(os.path.join(MDIR, f"{tg}_{y}_q.npy")); x = ev[(ev.src == "Y") & (ev.date.dt.year == y) & ev[s].notna()]
        bar[x.t.values, x.j.values] = np.interp(x[s].values, q, np.linspace(0, 100, 101)) >= 30
    eq, TR = SBk.simulate(BY, start="2013-01-01", cash=False, rank=SY, gate=G & bar, wplan=SR.WPLAN, slots=12, per_day=1, base=1 / 48)
    R["quality_bar"] = {e: perf(eq, a, b) for e, (a, b) in PER.items()}; say(f"paper swing, best score first + quality bar " + " | ".join(f"{e} {fmt(v)}" for e, v in R["quality_bar"].items()) + f" | {len(TR)} trades")
    acc = R["accounts"]; ok3 = all(acc["paper swing | best score first"][e]["g"] >= acc["paper swing | most volatile first"][e]["g"] - 1e-12 and acc["paper swing | best score first"][e]["dd"] <= acc["paper swing | most volatile first"][e]["dd"] + 1e-12 for e in ("2020-26", "2023-26"))
    ok1 = all(R["daily_pick"][f"{k} 2020-26"].get("gain", -1) > 0 for k in ("S1", "S2")); ok2 = npos >= 4
    R["pass"] = dict(daily_pick=bool(ok1), ranking=bool(ok2), account=bool(ok3)); R["verdict"] = "HELPS" if (ok1 and ok2 and ok3) else ("DESCRIPTIVE" if ok2 else "NO")
    say(f"\nPASS checks: daily pick {ok1} | ranking {ok2} ({npos} of 7 years) | account {ok3} -> {R['verdict']}")
    json.dump(R, open(os.path.join(HERE, "r95_confirm.json"), "w"), indent=1, default=float); say(f"saved r95_confirm.json [{time.time() - T0:.0f}s]")

if MODE == "trunc":
    D = json.load(open(os.path.join(HERE, "r95_design.json"))); tg = D.get("chosen") or "T1"; import lightgbm as lgb
    BL, PL, BY, PB, PY = books(); evF, XF, _, _ = assemble(BL, PL, BY, PY); OUTT = []; allok = True
    ELY = pd.DataFrame(BY.EL, index=BY.dates, columns=BY.cols)
    def last_week_day(B, c):
        wk = B.dates.to_period("W-THU"); lw = pd.Series(B.dates, index=B.dates).groupby(wk).transform("max").values == B.dates.values
        return int(np.where(lw & (B.dates <= pd.Timestamp(c)))[0][-1])
    for where, c in (("library", "2007-03-31"), ("library", "2008-11-30"), ("library", "2012-06-30"), ("saudi", "2016-01-31"), ("saudi", "2020-04-30"), ("saudi", "2026-06-30")):
        if where == "library":
            k = last_week_day(BL, c); cut = BL.dates[k]; Pt = LB.panel(start="2001-01-01", end=str(cut.date())); BLt = Book(C=Pt["C"], O=Pt["O"], elig=Pt["elig"], week="W-THU")
            ev_t, X_t, _, _ = assemble(BLt, Pt, BY, PY); m_t = (ev_t.src == "L"); m_f = (evF.src == "L") & (evF.date <= cut)
        else:
            k = last_week_day(BY, c); cut = BY.dates[k]; n = k + 1
            BYt = Book(C=PB.C.iloc[:n], O=PY["O"].iloc[:n], elig=ELY.iloc[:n], week="W-THU", ms_elig=PY["elig"].iloc[:n], pm=PB.pm, pct=PB.PCT, loss=np.asarray(PB.LOSS)[:n])
            PYt = {kk: PY[kk].iloc[:n] for kk in ("H", "L", "VAL")}
            ev_t, X_t, _, _ = assemble(BL, PL, BYt, PYt); m_t = (ev_t.src == "Y"); m_f = (evF.src == "Y") & (evF.date <= cut)
        a = evF[m_f].set_index(["date", "sym", "t"]); b = ev_t[m_t].set_index(["date", "sym", "t"])
        same_rows = a.index.equals(b.index) if len(a) == len(b) else False
        XA = XF[m_f].values; XB = X_t[m_t].values
        feq = bool(same_rows and np.allclose(np.nan_to_num(XA, nan=-777.), np.nan_to_num(XB, nan=-777.), rtol=0, atol=1e-9))
        bst = lgb.Booster(model_file=os.path.join(MDIR, f"{tg}_{cut.year}.txt")); peq = bool(same_rows and np.allclose(bst.predict(XA), bst.predict(XB), rtol=0, atol=1e-12))
        ok = feq and peq; allok &= ok; OUTT.append(dict(where=where, cut=str(cut.date()), events=int(len(a)), same_events=bool(same_rows), same_features=feq, same_scores=peq, ok=bool(ok)))
        say(f"{where:8s} cut {cut.date()} | events up to the cut {len(a)} (cut run {len(b)}) same {same_rows} | features same {feq} | scores same {peq} -> {'PASS' if ok else 'FAIL'}")
        if not feq and same_rows:
            dif = ~np.isclose(np.nan_to_num(XA, nan=-777.), np.nan_to_num(XB, nan=-777.), rtol=0, atol=1e-9); cols_bad = [PK.FEATURES[i] for i in np.where(dif.any(0))[0]]; say("   features that differ:", cols_bad)
    say("truncation test:", "PASS at every cut" if allok else "FAIL (see above)")
    json.dump(dict(cuts=OUTT, all_pass=bool(allok)), open(os.path.join(HERE, "r95_trunc.json"), "w"), indent=1)
