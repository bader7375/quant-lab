"""Round 97 (PREREG.md): Reversal Odds - a volatility-based reversal forecast, Saudi and US 200. Uses fable/pick.py.
Usage: RE_WORK=<work folder> python3 r97.py build | design | confirm | trunc
build    events, 38 features, reversal outcomes; yearly walk-forward models (odds for 10/20/40 sessions, the likely dip) and the
         volatility-only baseline, per market -> $RE_WORK/r97/ (nothing is judged here)
design   design-era numbers only and the gate -> r97_design.json (r97_design.out)
confirm  the confirm years once; the skip-rule accounts -> r97_confirm.json (r97_confirm.out)
trunc    truncation test -> r97_trunc.json"""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE97 = os.path.dirname(os.path.abspath(__file__)); _argv = sys.argv; sys.argv = [_argv[0], "none"]
_f95 = os.path.join(HERE97, "../r95/r95.py"); _src = open(_f95).read().replace('HERE = os.path.dirname(os.path.abspath(__file__))', f'HERE = {os.path.dirname(os.path.abspath(_f95))!r}')
exec(compile(_src, "r95.py", "exec"))                                     # round 95's helpers (books, assemble, perf, ...); its run blocks do not run
sys.argv = _argv; MODE = sys.argv[1] if len(sys.argv) > 1 else "build"; T0 = time.time()
sys.path.insert(0, os.path.join(HERE97, "../r72")); import wpanel
OUT97 = os.path.join(WORK, "r97"); MD97 = os.path.join(OUT97, "models"); os.makedirs(MD97, exist_ok=True)
US_DIR = os.path.join(WORK, "edge26/data/us200"); EV_D = {"sa": {"2006-12": (2006, 2012), "2013-19": (2013, 2019)}, "us": {"2006-19": (2006, 2019)}}
EV_C = {"2020-26": (2020, 2026), "2023-26": (2023, 2026)}; FR = PK.FEATURES_R


def us_book(end=None):
    P = wpanel.panel(US_DIR, jump=np.inf)
    if end is not None: P = {k: (v.loc[:end] if isinstance(v, (pd.DataFrame, pd.Series)) else v) for k, v in P.items()}
    B = Book(C=P["C"], O=P["O"], elig=P["elig"], week="W-FRI"); return B, P


def add_vol(B, P_H, P_L, ev, X):
    V = PK.vol_tables(B, P_H, P_L); X = X.copy()
    for f in ("bbp", "bbw", "volx", "downup", "atr", "room"): X[f] = V[f][ev.t.values, ev.j.values]
    return X[FR]


def saudi_rows(BL, PL, BY, PY):
    ev, X, _, _ = assemble(BL, PL, BY, PY); parts = []
    for src, B, P in (("L", BL, PL), ("Y", BY, PY)):
        m = ev.src == src; parts.append(add_vol(B, P["H"], P["L"], ev[m], X[m]))
    X = pd.concat(parts).reindex(ev.index)
    R = pd.concat([PK.reversal_outcomes(B, ev[ev.src == src]) for src, B in (("L", BL), ("Y", BY))]).reindex(ev.index)
    return pd.concat([ev, R], axis=1), X


def us_rows(BU, PU, start="2001-01-01"):
    TB = PK.tables(BU, PU["H"], PU["L"], PU["V"] * PU["C"]); ev = PK.events(BU, start=start); o = PK.outcomes(BU, ev, TB["idx"]); ev = pd.concat([ev, o], axis=1); ev["src"] = "U"
    c25 = PK.first_touch(BU.ZC.values, -2.5); wx = TB["MK"]["wx"]; ev["s1"] = c25[ev.t.values, ev.j.values] & np.isin(wx[ev.t.values], (2, 3)); ev["vol"] = BU.VOL[ev.t.values, ev.j.values]
    ev["nev"] = ev.groupby("t").t.transform("size").astype(float); since, oa, on = PK.history(ev)
    ev["since"] = since.reindex(ev.index).values; ev["own_avg"] = oa.reindex(ev.index).values; ev["own_n"] = on.reindex(ev.index).values
    X = add_vol(BU, PU["H"], PU["L"], ev, PK.matrix(TB, ev)); R = PK.reversal_outcomes(BU, ev); return pd.concat([ev, R], axis=1), X


def walk(ev, X, mk, years):
    from sklearn.linear_model import LogisticRegression
    for c in ("P10", "P20", "P40", "PB", "PD"): ev[c] = np.nan
    q30 = {}
    for Y in years:
        cut = pd.Timestamp(f"{Y}-01-01"); tr = ev.known_date.notna() & (ev.known_date < cut) & ev.R40.notna(); te = ev.date.dt.year == Y
        if tr.sum() < 100 or te.sum() == 0: continue
        for h in PK.HORIZONS:
            b = PK.fit_odds(X[tr], ev.loc[tr, f"R{h}"]); ev.loc[te, f"P{h}"] = b.predict(X[te].values); b.save_model(os.path.join(MD97, f"{mk}_R{h}_{Y}.txt"))
            if h == 40: q30[Y] = float(np.quantile(b.predict(X[tr].values), .30))
        bd = PK.fit_dip(X[tr], ev.loc[tr, "dip40"]); ev.loc[te, "PD"] = bd.predict(X[te].values); bd.save_model(os.path.join(MD97, f"{mk}_dip_{Y}.txt"))
        Zv = X.loc[tr, ["z", "vol"]].replace([np.inf, -np.inf], np.nan); med = Zv.median().fillna(0.0); Zv = Zv.fillna(med); mu, sdv = Zv.mean(), Zv.std().replace(0, 1.0).fillna(1.0)
        lr = LogisticRegression(max_iter=1000).fit(((Zv - mu) / sdv).values, ev.loc[tr, "R40"].astype(int).values)
        Zt = X.loc[te, ["z", "vol"]].replace([np.inf, -np.inf], np.nan).fillna(med); ev.loc[te, "PB"] = lr.predict_proba(((Zt - mu) / sdv).values)[:, 1]
        say(f"{mk} {Y}: trained on {int(tr.sum())} events, scored {int(te.sum())}")
    return ev, q30


if MODE == "build":
    BL, PL, BY, PB_, PY = books(); evS, XS = saudi_rows(BL, PL, BY, PY)
    BU, PU = us_book(); evU, XU = us_rows(BU, PU)
    say(f"Saudi events {len(evS)} (reversal known {int(evS.R40.notna().sum())}, back to normal within 40 sessions {100 * evS.R40.mean():.0f}%) | "
        f"US events {len(evU)} (known {int(evU.R40.notna().sum())}, back within 40 {100 * evU.R40.mean():.0f}%) [{time.time() - T0:.0f}s]")
    evS, qS = walk(evS, XS, "sa", YEARS); evU, qU = walk(evU, XU, "us", YEARS)
    evS.to_pickle(os.path.join(OUT97, "ev_sa.pkl")); XS.to_pickle(os.path.join(OUT97, "X_sa.pkl")); evU.to_pickle(os.path.join(OUT97, "ev_us.pkl")); XU.to_pickle(os.path.join(OUT97, "X_us.pkl"))
    json.dump(dict(sa=qS, us=qU), open(os.path.join(OUT97, "q30.json"), "w")); say(f"saved [{time.time() - T0:.0f}s]")


def auc(y, p):
    from sklearn.metrics import roc_auc_score
    m = np.isfinite(p) & np.isfinite(y); return float(roc_auc_score(y[m], p[m])) if m.sum() > 20 and len(np.unique(y[m])) == 2 else None


def calib(y, p, bands=10):
    m = np.isfinite(p) & np.isfinite(y); y, p = y[m], p[m]
    if len(p) < 50: return None, []
    q = np.quantile(p, np.linspace(0, 1, bands + 1)); k = np.clip(np.searchsorted(q, p, side="right") - 1, 0, bands - 1); rows = []
    for b in range(bands):
        s = k == b
        if s.sum() >= 10: rows.append((float(p[s].mean()), float(y[s].mean()), int(s.sum())))
    return float(np.mean([abs(a - b) for a, b, _ in rows])), rows


def era_stats(ev, a, b):
    x = ev[(ev.date.dt.year >= a) & (ev.date.dt.year <= b) & ev.R40.notna() & ev.P40.notna()]; y = x.R40.values.astype(float)
    ce, rows = calib(y, x.P40.values); o = dict(events=int(len(x)), base_rate=float(y.mean()) if len(y) else None, auc=auc(y, x.P40.values), auc_base=auc(y, x.PB.values), calib=ce, bands=rows)
    for h in (10, 20):
        yh = x[f"R{h}"].values.astype(float); o[f"auc{h}"] = auc(yh, x[f"P{h}"].values); o[f"calib{h}"] = calib(yh, x[f"P{h}"].values)[0]
    d = x.dip40.values; pdp = x.PD.values; m = np.isfinite(d) & np.isfinite(pdp)
    o["dip_mae"] = float(np.mean(np.abs(d[m] - pdp[m]))) if m.sum() else None; o["dip_below"] = float(np.mean(d[m] <= pdp[m])) if m.sum() else None   # half should fall below the median forecast
    return o


fp = lambda x: "n/a" if x is None else f"{x:.3f}"

if MODE == "design":
    R = {}; ok_all = True
    for mk, eras in EV_D.items():
        ev = pd.read_pickle(os.path.join(OUT97, f"ev_{mk}.pkl")); R[mk] = {}
        for e, (a, b) in eras.items():
            o = era_stats(ev, a, b); R[mk][e] = o; ok = bool(o["auc"] is not None and o["auc_base"] is not None and o["auc"] > o["auc_base"] and o["calib"] is not None and o["calib"] <= .05); ok_all &= ok; o["ok"] = ok
            say(f"{mk} {e}: {o['events']} events, {100 * o['base_rate']:.0f}% back to normal within 40 | AUC {fp(o['auc'])} against the volatility-only forecast {fp(o['auc_base'])} | "
                f"calibration error {100 * o['calib']:.1f} points | 10 / 20 sessions AUC {fp(o['auc10'])} / {fp(o['auc20'])} | dip forecast: off by {100 * o['dip_mae']:.1f} points, "
                f"{100 * o['dip_below']:.0f}% fell below it -> {'meets the gate' if ok else 'fails the gate'}")
            say("    forecast odds -> what happened: " + ", ".join(f"{100 * p:.0f}%->{100 * y:.0f}%" for p, y, n in o["bands"]))
    R["gate"] = bool(ok_all); say(f"\ngate: {'met in every design era: the confirm years may be opened' if ok_all else 'NOT met: no indicator; the confirm years stay closed'}")
    json.dump(R, open(os.path.join(HERE97, "r97_design.json"), "w"), indent=1, default=float)

if MODE == "confirm":
    D = json.load(open(os.path.join(HERE97, "r97_design.json"))); assert D.get("gate"), "the design gate was not met"
    R = {}; q30 = json.load(open(os.path.join(OUT97, "q30.json"))); ok1 = True
    for mk in ("sa", "us"):
        ev = pd.read_pickle(os.path.join(OUT97, f"ev_{mk}.pkl")); R[mk] = {}
        for e, (a, b) in EV_C.items():
            o = era_stats(ev, a, b); R[mk][e] = o
            if e == "2020-26": ok1 &= bool(o["auc"] > o["auc_base"] and o["calib"] <= .05)
            say(f"{mk} {e}: {o['events']} events, {100 * o['base_rate']:.0f}% back within 40 | AUC {fp(o['auc'])} against {fp(o['auc_base'])} | calibration error {100 * o['calib']:.1f} points | "
                f"10 / 20 sessions AUC {fp(o['auc10'])} / {fp(o['auc20'])} | dip off by {100 * o['dip_mae']:.1f} points, {100 * o['dip_below']:.0f}% below it")
            say("    forecast odds -> what happened: " + ", ".join(f"{100 * p:.0f}%->{100 * y:.0f}%" for p, y, n in o["bands"]))
    BL, PL, BY, PB_, PY = books(); BU, PU = us_book(); G = SR.gate(BY)
    def skip_table(B, ev, mk):
        S = np.zeros((B.T, B.N), bool); src = {"sa": None, "us": "U"}[mk]
        for y in range(2006, 2027):
            x = ev[(ev.date.dt.year == y) & ev.P40.notna()]
            if mk == "sa": x = x[x.src == ("L" if B is BL else "Y")]
            S[x.t.values, x.j.values] = x.P40.values >= q30[mk][str(y)]
        return S
    evS = pd.read_pickle(os.path.join(OUT97, "ev_sa.pkl")); evU = pd.read_pickle(os.path.join(OUT97, "ev_us.pkl"))
    KY, KU = skip_table(BY, evS, "sa"), skip_table(BU, evU, "us"); PER = {"2013-19": ("2013-01-01", "2019-12-31"), "2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31")}
    fmt = lambda o: f"{100 * o['g']:+.1f}% / {100 * o['dd']:.1f}%" if o else "n/a"; R["accounts"] = {}
    for nm, B, kw, KK, per in (("Saudi paper swing", BY, dict(gate=G), KY, PER), ("Saudi price-only swing", BY, dict(), KY, PER),
                               ("US 200 swing", BU, dict(), KU, {"2006-19": ("2006-01-01", "2019-12-31"), **{k: v for k, v in PER.items() if k != "2013-19"}})):
        for lab, extra in (("as it is", None), ("skip low odds", KK)):
            g = kw.get("gate"); gg = (g & extra) if (g is not None and extra is not None) else (extra if extra is not None else g)
            eq, TR = SBk.simulate(B, start="2006-01-01" if B is BU else "2013-01-01", cash=False, gate=gg, wplan=SR.WPLAN, slots=12, per_day=1, base=1 / 48)
            R["accounts"][f"{nm} | {lab}"] = {e: perf(eq, a, b) for e, (a, b) in per.items()}
            say(f"{nm:24s} {lab:14s} " + " | ".join(f"{e} {fmt(v)}" for e, v in R["accounts"][f'{nm} | {lab}'].items()) + f" | {len(TR)} trades")
    a0, a1 = R["accounts"]["Saudi paper swing | as it is"], R["accounts"]["Saudi paper swing | skip low odds"]
    ok2 = all(a1[e]["g"] >= a0[e]["g"] - 1e-12 and a1[e]["dd"] <= a0[e]["dd"] + 1e-12 for e in ("2020-26", "2023-26"))
    R["pass"] = dict(forecast=bool(ok1), trading=bool(ok2)); R["verdict"] = "TRADING USE" if (ok1 and ok2) else ("FORECAST ONLY" if ok1 else "NO")
    say(f"\nPASS checks: forecast {ok1} | trading {ok2} -> {R['verdict']}")
    json.dump(R, open(os.path.join(HERE97, "r97_confirm.json"), "w"), indent=1, default=float)
