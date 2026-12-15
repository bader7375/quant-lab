"""Round 96 (PREREG.md): learn which candidate beats the others the same day. Reuses round 95's events, features and helpers.
Usage: RE_WORK=<work folder> python3 r96.py build | design | confirm | trunc
build    yearly walk-forward models for R1 (result minus the day's average) and R2 (LambdaRank by day) -> $RE_WORK/r96/
design   design-year numbers only and the method choice -> r96_design.json (r96_design.out)
confirm  the confirm years once for the chosen method -> r96_confirm.json (r96_confirm.out)
trunc    truncation test -> r96_trunc.json"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE96 = os.path.dirname(os.path.abspath(__file__)); _argv = sys.argv; sys.argv = [_argv[0], "none"]
__file__95 = os.path.join(HERE96, "../r95/r95.py"); _src = open(__file__95).read().replace('HERE = os.path.dirname(os.path.abspath(__file__))', f'HERE = {os.path.dirname(os.path.abspath(__file__95))!r}')
exec(compile(_src, "r95.py", "exec"))                                     # round 95's functions; its run blocks do not run
sys.argv = _argv; MODE = sys.argv[1] if len(sys.argv) > 1 else "build"; T0 = time.time()
OUT96 = os.path.join(WORK, "r96"); MD96 = os.path.join(OUT96, "models"); os.makedirs(MD96, exist_ok=True); METHODS = ("R1", "R2")
RANK_PARAMS = dict(objective="lambdarank", n_estimators=300, learning_rate=0.03, num_leaves=8, min_child_samples=50, colsample_bytree=0.8, reg_lambda=1.0,
                   random_state=96, deterministic=True, force_row_wise=True, n_jobs=1, verbose=-1)


def day_table(ev):
    """per event: its day key, the day's number of events, whether the whole day finished and when its last trade finished."""
    k = ev.src + ":" + ev.t.astype(str); g = ev.groupby(k)
    return k, g.T1.transform("size"), g.T1.transform(lambda s: s.notna().all()), g.done_date.transform("max")


def fit_r1(X, y):
    return PK.fit(X, y)


def fit_r2(X, y, keys):
    import lightgbm as lgb
    d = pd.DataFrame({"k": keys.values, "y": y.values}, index=X.index); d["r"] = d.groupby("k").y.rank(method="first"); d["n"] = d.groupby("k").y.transform("size")
    lab = np.floor(5 * (d.r - 1) / d.n).clip(0, 4).astype(int); order = np.argsort(keys.values, kind="stable"); Xs = X.values[order]; ls = lab.values[order]
    ks = keys.values[order]; sizes = pd.Series(ks).groupby(ks, sort=False).size().values
    m = lgb.LGBMRanker(**RANK_PARAMS); m.fit(Xs, ls, group=sizes); return m.booster_


if MODE == "build":
    ev = pd.read_pickle(os.path.join(OUT, "events.pkl")); X = pd.read_pickle(os.path.join(OUT, "X.pkl"))
    key, n_day, all_done, last_done = day_table(ev); ev["key"] = key; ev["n_day"] = n_day; ev["all_done"] = all_done; ev["last_done"] = last_done
    ev["T1dm"] = ev.T1 - ev.groupby("key").T1.transform("mean")
    for mth in METHODS: ev["P_" + mth] = np.nan
    for Y in YEARS:
        cut = pd.Timestamp(f"{Y}-01-01"); tr = (ev.n_day >= 2) & ev.all_done & (ev.last_done < cut); te = ev.date.dt.year == Y
        b1 = fit_r1(X[tr], ev.loc[tr, "T1dm"]); ev.loc[te, "P_R1"] = b1.predict(X[te].values); b1.save_model(os.path.join(MD96, f"R1_{Y}.txt"))
        b2 = fit_r2(X[tr], ev.loc[tr, "T1"], ev.loc[tr, "key"]); ev.loc[te, "P_R2"] = b2.predict(X[te].values); b2.save_model(os.path.join(MD96, f"R2_{Y}.txt"))
        say(f"{Y}: trained on {int(tr.sum())} events in {ev.loc[tr, 'key'].nunique()} days with 2+ events, scored {int(te.sum())}")
    ev.to_pickle(os.path.join(OUT96, "events.pkl")); say(f"saved {OUT96}/events.pkl [{time.time() - T0:.0f}s]")


def pooled(dp):
    n = sum(v["days"] for v in dp.values()); g = sum(v["gain"] * v["days"] for v in dp.values()) / max(1, n); return g, n


def day_diffs(ev, mask, score, a, b):
    x = ev[mask & (ev.date.dt.year >= a) & (ev.date.dt.year <= b)]; out = []
    for _, g in x.groupby(["src", "t"]):
        if len(g) < 2 or g.T1.isna().any(): continue
        out.append(float(g.loc[g[score].idxmax()].T1) - float(g.loc[g.vol.idxmax()].T1))
    return np.array(out)


if MODE == "design":
    ev = pd.read_pickle(os.path.join(OUT96, "events.pkl")); R = dict(methods={}); say("design years only: 2006-12 and 2013-19")
    for mth in METHODS:
        s = "P_" + mth; dp = {e: daily_pick(ev, ev.s1, s, a, b) for e, (a, b) in ERA_D.items()}
        d_all = np.concatenate([day_diffs(ev, ev.s1, s, a, b) for a, b in ERA_D.values()]); tval = float(d_all.mean() / (d_all.std(ddof=1) / np.sqrt(len(d_all)))) if len(d_all) > 2 else None
        g, n = pooled(dp); ok = bool(all(v.get("gain", -1) > 0 for v in dp.values()) and tval is not None and tval >= 1.0)
        th = {e: thirds(ev, ev.s1, s, a, b) for e, (a, b) in ERA_D.items()}
        R["methods"][mth] = dict(daily_pick=dp, pooled_gain=g, days=n, t=tval, qualifies=ok, thirds=th)
        say(f"\n{mth}: " + " | ".join(f"{e}: {v['days']} days, gain {fmtp(v['gain'])} (better {100 * v['better']:.0f}%, worse {100 * v['worse']:.0f}%, same stock {100 * v['same_pick']:.0f}%)" for e, v in dp.items())
            + f" | all design days {n}: gain {fmtp(g)}, t {tval:.2f} -> {'qualifies' if ok else 'does not qualify'}")
        for e, v in th.items():
            if v: say(f"    {e} swing candidates by score: top third {fmtp(v['top']['avg'])} ({100 * v['top']['win']:.0f}% won) | middle {fmtp(v['mid']['avg'])} | bottom {fmtp(v['bottom']['avg'])} ({100 * v['bottom']['win']:.0f}% won)")
    ok = [m for m in METHODS if R["methods"][m]["qualifies"]]; R["chosen"] = max(ok, key=lambda m: R["methods"][m]["pooled_gain"]) if ok else None
    say(f"\nchosen method: {R['chosen']}" if R["chosen"] else "\nno method qualified: no indicator; the confirm years stay closed")
    json.dump(R, open(os.path.join(HERE96, "r96_design.json"), "w"), indent=1, default=float); say(f"saved r96_design.json [{time.time() - T0:.0f}s]")


def within_day_ic(ev, score, years):
    out = {}
    for y in years:
        x = ev[(ev.date.dt.year == y) & ev.T1.notna() & ev[score].notna()]; cs = []
        for _, g in x.groupby(["src", "t"]):
            if len(g) >= 3 and g[score].nunique() > 1: cs.append(g[score].rank().corr(g.T1.rank()))
        out[y] = float(np.nanmean(cs)) if cs else None
    return out


if MODE == "confirm":
    D = json.load(open(os.path.join(HERE96, "r96_design.json"))); assert D.get("chosen"), "the design step chose no method"
    mth = D["chosen"]; s = "P_" + mth; ev = pd.read_pickle(os.path.join(OUT96, "events.pkl")); R = dict(method=mth); say(f"confirm years, once, method {mth}")
    R["daily_pick"] = {f"{k} {e}": daily_pick(ev, m, s, a, b) for k, m in (("S1", ev.s1), ("S2", ev.s2)) for e, (a, b) in ERA_C.items()}
    for k, v in R["daily_pick"].items(): say(f"daily pick {k}: {v.get('days')} days, gain {fmtp(v.get('gain'))} (better {100 * v.get('better', 0):.0f}%, worse {100 * v.get('worse', 0):.0f}%, same {100 * v.get('same_pick', 0):.0f}%, t {v.get('t') or 0:.1f})")
    ev["pct_rank"] = ev.pct; R["ml_rank_pick"] = {e: daily_pick(ev, ev.s2, "pct_rank", a, b) for e, (a, b) in ERA_C.items()}
    say("comparison, the ML rank's pick on S2: " + " | ".join(f"{e}: gain {fmtp(v.get('gain'))} over {v.get('days')} days" for e, v in R["ml_rank_pick"].items()))
    R["ic"] = within_day_ic(ev, s, range(2020, 2027)); npos = sum(1 for v in R["ic"].values() if v is not None and v > 0)
    say("within-day rank correlation by year: " + " ".join(f"{y} {v:+.2f}" for y, v in R["ic"].items() if v is not None) + f" -> above 0 in {npos} of 7")
    R["thirds"] = {f"{k} {e}": thirds(ev, m, s, a, b) for k, m in (("S1", ev.s1), ("S2", ev.s2)) for e, (a, b) in ERA_C.items()}
    for k, v in R["thirds"].items():
        if v: say(f"{k}: top third {fmtp(v['top']['avg'])} ({100 * v['top']['win']:.0f}% won) | middle {fmtp(v['mid']['avg'])} | bottom {fmtp(v['bottom']['avg'])} ({100 * v['bottom']['win']:.0f}% won)")
    BL, PL, BY, PB, PY = books(); SY = score_table(BY, ev, "Y", s); SL = score_table(BL, ev, "L", s); G = SR.gate(BY)
    PER = {"2013-19": ("2013-01-01", "2019-12-31"), "2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31"), "2013-26": ("2013-01-01", "2026-12-31")}
    RULES = {"paper swing": dict(gate=G, wplan=SR.WPLAN, slots=12, per_day=1, base=1 / 48), "price-only swing": dict(gate=None, wplan=SR.WPLAN, slots=12, per_day=1, base=1 / 48),
             "swing 3 a day": dict(gate=G, wplan={2: (-2.5, 0.0, 40, 1.0), 3: (-2.5, 0.0, 40, 1.0)}, slots=36, per_day=3, base=1 / 72)}
    R["accounts"] = {}; fmt = lambda o: f"{100 * o['g']:+.1f}% / {100 * o['dd']:.1f}%" if o else "n/a"
    for nm, kw in RULES.items():
        for order, rk in (("most volatile first", "vol"), ("best score first", SY)):
            eq, TR = SBk.simulate(BY, start="2013-01-01", cash=False, rank=rk, **kw); R["accounts"][f"{nm} | {order}"] = {e: perf(eq, a, b) for e, (a, b) in PER.items()}
            say(f"{nm:18s} {order:20s} " + " | ".join(f"{e} {fmt(v)}" for e, v in R["accounts"][f'{nm} | {order}'].items()) + f" | {len(TR)} trades")
    for order, rk in (("most volatile first", "vol"), ("best score first", SL)):
        eq, TR = SBk.simulate(BL, start="2006-01-01", cash=False, rank=rk, wplan=SR.WPLAN, slots=12, per_day=1, base=1 / 48)
        R["accounts"][f"price-only swing 2006-12 | {order}"] = perf(eq, "2006-01-01", "2012-12-31"); say(f"price-only swing 2006-12 {order:20s} {fmt(R['accounts'][f'price-only swing 2006-12 | {order}'])}")
    R["stress"] = {}
    for nm, kw in (("0.8% round trip", dict(side=.004)), ("one session late", dict(late=1))):
        for order, rk in (("most volatile first", "vol"), ("best score first", SY)):
            eq, _ = SBk.simulate(BY, start="2013-01-01", cash=False, rank=rk, **RULES["paper swing"], **kw); R["stress"][f"{nm} | {order}"] = {e: perf(eq, a, b) for e, (a, b) in PER.items()}
            say(f"paper swing, {nm:16s} {order:20s} " + " | ".join(f"{e} {fmt(v)}" for e, v in R["stress"][f'{nm} | {order}'].items()))
    acc = R["accounts"]; ok3 = all(acc["paper swing | best score first"][e]["g"] >= acc["paper swing | most volatile first"][e]["g"] - 1e-12 and acc["paper swing | best score first"][e]["dd"] <= acc["paper swing | most volatile first"][e]["dd"] + 1e-12 for e in ("2020-26", "2023-26"))
    ok1 = all(R["daily_pick"][f"{k} 2020-26"].get("gain", -1) > 0 for k in ("S1", "S2")); ok2 = npos >= 4
    R["pass"] = dict(daily_pick=bool(ok1), ranking=bool(ok2), account=bool(ok3)); R["verdict"] = "HELPS" if (ok1 and ok2 and ok3) else ("DESCRIPTIVE" if ok2 else "NO")
    say(f"\nPASS checks: daily pick {ok1} | ranking within the day {ok2} ({npos} of 7 years) | account {ok3} -> {R['verdict']}")
    json.dump(R, open(os.path.join(HERE96, "r96_confirm.json"), "w"), indent=1, default=float); say(f"saved r96_confirm.json [{time.time() - T0:.0f}s]")
