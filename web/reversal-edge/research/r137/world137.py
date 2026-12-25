"""Round 137, part B, step 2: the shares of every round evening, the companies that are gone since then included, and the frozen forecast of round 136 for them.
python3 world137.py extra      -> extra.pkl: option symbols that are not in my price list under the same company (renamed, bought, gone broke), with their prices from the source's own table
R131_OPEN=1 python3 world137.py facts   -> facts.pkl: the facts of the 1,000 most traded shares on every round evening, my list and the extra companies together"""
import os, sys, json, pickle, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", "../r136", "../r107", "../r108", ".")]
import chain137 as Q
OUT = Q.OUT; FROM = "2016-06-01"


def splits():
    """symbol -> [(day, new shares for one old)]."""
    d = pd.read_csv(f"{Q.STO}/split.csv", dtype={"act_symbol": str}, keep_default_na=False); return {s: [(pd.Timestamp(a), float(t) / float(f)) for a, t, f in zip(g.ex_date, g.to_factor, g.for_factor) if float(f) > 0 and float(t) > 0] for s, g in d.groupby("act_symbol")}


def rounds():
    """the evenings: the last one of the week with quotes, every second week from the first week of the data on. -> [(stamp, session, next stamps)]"""
    J = json.load(open(f"{OUT}/days.json")); S = sorted(J); day = {s: pd.Timestamp(J[s]["day"]) for s in S}; mon = lambda d: d - pd.Timedelta(days=d.weekday()); W = {}
    for s in S: W.setdefault(mon(day[s]), []).append(s)
    w0 = min(W); R = []
    for w in sorted(W):
        if ((w - w0).days // 7) % 2: continue
        s = max(W[w], key=lambda x: (day[x], x)); later = [x for x in S if day[x] > day[s]]; seen = []; nxt = []
        for x in later:
            if day[x] not in seen: seen.append(day[x]); nxt.append(x)
            if len(nxt) == 6: break
        R.append((s, str(day[s])[:10], [(x, str(day[x])[:10]) for x in nxt]))
    return R


def adjusted(R, syms, S):
    """the source's raw prices in today's shares, dividends put back in (as in my own list): dict of tables."""
    dv = pd.read_csv(f"{Q.STO}/dividend.csv", dtype={"act_symbol": str}, keep_default_na=False, parse_dates=["ex_date"]); dv = {s: g for s, g in dv[dv.act_symbol.isin(set(syms))].groupby("act_symbol")}; idx = R["close"].index; F = pd.DataFrame(1., idx, syms); K = pd.DataFrame(1., idx, syms)
    for s in syms:
        c = R["close"][s]
        for d, f in S.get(s, []): F.loc[F.index < d, s] /= f
        g = dv.get(s)
        if g is not None:
            pc = c.ffill().shift(1)
            for d, a in zip(g.ex_date, g.amount.astype(float)):
                i = idx.searchsorted(d)
                if i < len(idx) and np.isfinite(pc.iloc[i]) and 0 < a < .5 * pc.iloc[i]: K.iloc[:i, K.columns.get_loc(s)] *= 1 - a / pc.iloc[i]
    return F, K


def first_life(c):
    """the last day before the first break of more than 30 sessions: after such a break the symbol belongs to somebody else (mostly a new fund)."""
    p = np.flatnonzero(c.notna().values); g = np.flatnonzero(np.diff(p) > 30); return (c.index[p[g[0]]], True) if len(g) else (c.index[p[-1]], False)


def extra():
    """year by year: which company of my list is behind an option symbol? Judged by the daily moves, not by the name: names are given to other companies later. None: not in my list."""
    t0 = time.time(); import panel131 as P; dates, cols, M = P.load("c"); a = int(np.searchsorted(dates.values, np.datetime64("2018-06-01"))); d = dates[a:]; c = pd.DataFrame(np.asarray(M["c"][a:]), d, list(cols)); R = Q.raw(); S = splits(); C = R["close"]
    syms = sorted(set().union(*[set(pd.read_csv(f"{Q.DOLT}/{s}.csv.gz", header=None, usecols=[1], dtype=str, keep_default_na=False)[1].unique()) for s in Q.stamps()[::12]]) & set(C.columns)); F, K = adjusted(R, syms, S); A = (C[syms] * F * K).reindex(d); print(len(syms), "option symbols with prices", f"{time.time()-t0:.0f} s", flush=True)
    X0, Y0 = (np.log(z.astype("float64")).diff().clip(-.08, .08).values for z in (A, c)); col = {s: j for j, s in enumerate(cols)}; O = {s: {} for s in syms}; yr = d.year.values
    for y in range(2018, int(yr.max()) + 1):
        w = yr == y; X, Y = X0[w], Y0[w]; mx, my = np.isfinite(X).astype("float64"), np.isfinite(Y).astype("float64"); X_, Y_ = np.nan_to_num(X), np.nan_to_num(Y); n = mx.T @ my; sx, sy = X_.T @ my, mx.T @ Y_; xx, yy = (X_ * X_).T @ my, mx.T @ (Y_ * Y_); r = (X_.T @ Y_ - sx * sy / np.maximum(n, 1)) / np.sqrt(np.maximum((xx - sx ** 2 / np.maximum(n, 1)) * (yy - sy ** 2 / np.maximum(n, 1)), 1e-12)); r[n < 30] = -1
        def equal(i, j): g = np.isfinite(X[:, i]) & np.isfinite(Y[:, j]); return float((np.abs(X[g, i] - Y[g, j]) < .004).mean()) if g.sum() >= 30 else 0.      # the share of days on which both moved the same: a split or spin-off that one source missed costs one day only
        for i, s in enumerate(syms):
            if mx[:, i].sum() < 30: continue
            same = col.get(s)
            if same is not None and (equal(i, same) > .85 or r[i, same] > .9): O[s][y] = s; continue
            top = np.argsort(-r[i])[:3]; b = max((equal(i, int(j)), int(j)) for j in top); O[s][y] = cols[b[1]] if b[0] > .9 else cols[int(top[0])] if r[i, top[0]] > .97 else None      # above .97: a second share class of the same company
    json.dump(O, open(f"{OUT}/match.json", "w"), indent=0); ren = {s: sorted({v for v in o.values() if v not in (None, s)}) for s, o in O.items()}; ren = {s: v for s, v in ren.items() if v}; new = [s for s, o in O.items() if None in o.values()]; both = {s: "".join("n" if o[y] is None else "=" for y in sorted(o)) for s, o in O.items() if None in o.values() and any(o.values())}
    print(len(ren), "renamed:", str(ren)[:900]); print(len(new), "not in my list in at least one year; of these, in it in another year:", both); print(f"{time.time()-t0:.0f} s")


def etfs():
    """name, fund or not, and state (bankrupt or normal) of the symbols that are not in my list, asked from the source's table symbol: 100 symbols a question, four questions at a time."""
    import urllib.parse, urllib.request
    from concurrent.futures import ThreadPoolExecutor
    f = f"{OUT}/kind.json"; K = json.load(open(f)) if os.path.exists(f) else {}; O = json.load(open(f"{OUT}/match.json")); L = [s for s, o in O.items() if None in o.values() and s not in K]
    def ask(p):
        q = "select act_symbol, security_name, is_etf, financial_status, last_seen from symbol where act_symbol in (" + ",".join("'" + s.replace("'", "") + "'" for s in p) + ")"
        for k in range(5):
            try:
                d = json.load(urllib.request.urlopen(urllib.request.Request("https://www.dolthub.com/api/v1alpha1/post-no-preference/stocks/master?" + urllib.parse.urlencode({"q": q}), headers={"User-Agent": "research-script/1.0"}), timeout=120)); assert d["query_execution_status"] == "Success", d["query_execution_message"]; return d["rows"]
            except Exception as e: print("  again", repr(e)[:120], flush=True); time.sleep(5)
        raise SystemExit("no answer for " + p[0])
    with ThreadPoolExecutor(4) as ex: A = list(ex.map(ask, [L[i:i + 100] for i in range(0, len(L), 100)]))
    for r in [x for a in A for x in a]: K[r["act_symbol"]] = [r["security_name"], r["is_etf"], r["financial_status"], r["last_seen"]]
    for s in L: K.setdefault(s, ["", "?", None, None])
    json.dump(K, open(f, "w"), indent=0); return K


def facts(last=None):
    """last: every table ends on this evening and only this evening is worked out (the cut-data test); nothing is written then."""
    import facts136 as F
    t0 = time.time(); dates, cols, M, big, _ = F.tables(); a = int(np.searchsorted(dates.values, np.datetime64(FROM))); b_ = len(dates) if last is None else dates.get_loc(pd.Timestamp(last)) + 1; ext = F.calendar(dates)[a:]; dates = dates[a:b_]; M = {k: M[k][a:b_] for k in M}; big = big[a:b_]; O = json.load(open(f"{OUT}/match.json")); kind = json.load(open(f"{OUT}/kind.json")); R = Q.raw(); S = splits()
    new = [s for s, o in O.items() if None in o.values()]; life = {s: first_life(R["close"][s]) for s in new}; new = [s for s in new if not (str(kind[s][1]) == "1" and not life[s][1])]      # a fund that never was anything else is left out
    if last is not None: R = {k: v.loc[:last].copy() for k, v in R.items()}
    for k in ("open", "high", "low", "close", "volume"):
        for s in new: R[k].loc[R[k].index > life[s][0], s] = np.nan
    Fs, K = adjusted(R, new, S)
    f = lambda k: (R[k][new] * Fs * K).reindex(dates).values.astype("float32"); c, o, h, l = (f(k) for k in ("close", "open", "high", "low")); v = R["volume"][new].reindex(dates).values.astype("float32"); val = (R["volume"][new] * R["close"][new]).reindex(dates).values.astype("float32")
    from strict107 import jumps
    b = np.zeros(c.shape, bool)
    for j in range(len(new)):
        x = pd.Series(c[:, j], dates).dropna(); x = x[x > 0]
        if len(x) > 1: b[dates.get_indexer(x.index), j] = jumps(x, clean=True)[1].values
    for j, s in enumerate(new):                                             # only the years in which the symbol is not a company of my list
        g = np.isin(dates.year.values, [int(y) for y, v in O[s].items() if v])
        for A in (c, o, h, l, v, val): A[g, j] = np.nan
    c = np.where(c > 0, c, np.nan).astype("float32"); bad = ~(o > 0) | (np.abs(o / c - 1) >= .6); o = np.where(bad, np.nan, o); oc = np.where(bad, c, o); h = np.fmax(h, np.fmax(oc, c)); l = np.fmin(np.where(l > 0, l, np.nan), np.fmin(oc, c)); E = dict(o=o, h=h, l=l, c=c, v=v, val=val); names = list(cols) + ["+" + s for s in new]; M2 = {k: np.concatenate([M[k], E[k].astype("float32")], 1) for k in M}; big2 = np.concatenate([big, b], 1); print(len(new), "extra companies added to", len(cols), f"| {time.time()-t0:.0f} s", flush=True)
    pos = {str(d)[:10]: i for i, d in enumerate(dates)}; ev = np.array(sorted({pos[r[1]] for r in rounds() if r[1] in pos})) if last is None else np.array([len(dates) - 1]); rep = F.reports(dates, names, ext=ext); O_, X, *_ = F.build(dates, names, M2, ev, rep, big2, outcomes=False); e = np.array([n[0] == "+" for n in names])[O_["si"]]; pr = R["close"].reindex(dates); X["price"][e] = np.log(np.maximum([pr[names[j][1:]].values[t] for t, j in zip(O_["ti"][e], O_["si"][e])], .1))
    if last is not None: return dict(dates=dates, names=names, X=np.column_stack([X[k] for k in X]).astype("float32"), cols=list(X), ti=O_["ti"], si=O_["si"], busy=O_["busy"])
    pickle.dump(dict(dates=dates, names=names, X=np.column_stack([X[k] for k in X]).astype("float32"), cols=list(X), ti=O_["ti"], si=O_["si"], busy=O_["busy"], new=new), open(f"{OUT}/facts.pkl", "wb")); k = O_["busy"] <= 200; print(len(ev), "evenings;", int(k.sum()), "cases on the busy lists;", f"{100 * e[k].mean():.1f} of 100 are companies that are not in my list today; report days known for {100 * float(np.mean(X['known'][k])):.0f} of 100 | {time.time()-t0:.0f} s")
    y = dates.year.values[O_["ti"]]; print({int(q): round(100 * float(e[k & (y == q)].mean()), 1) for q in np.unique(y)}); c = pd.Series([names[j] for j in O_["si"][k & e]]).value_counts(); print("the most frequent of them:", c.head(70).to_dict())


def same():
    """my list alone must give the facts of round 136 again (the evenings both have)."""
    import facts136 as F
    dates, cols, M, big, _ = F.tables(); a = int(np.searchsorted(dates.values, np.datetime64(FROM))); z = np.load(f"{F.ROOT}/rows.npz"); ev = np.unique(z["ti"]); ev = ev[ev >= a + 700][::60]; d = dates[a:]; O, X, *_ = F.build(d, cols, {k: M[k][a:] for k in M}, ev - a, F.reports(d, cols), big[a:], outcomes=False); g = np.isin(z["ti"], ev); assert (z["ti"][g] - a == O["ti"]).all() and (z["si"][g] == O["si"]).all(); names = [str(x) for x in z["names"]]; print("evenings", len(ev), "rows", int(g.sum()), "busy rank the same:", bool((z["busy"][g] == O["busy"]).all())); print({k: float(np.nanmax(np.abs(z["X"][g][:, names.index(k)] - X[k]))) for k in X})


if __name__ == "__main__": dict(extra=extra, facts=facts, same=same)[sys.argv[1]]()
