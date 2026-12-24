"""Round 114 for the terminal: the numbers behind the page "The discount rebound" (its own document, lab/discount; nothing here is a daily list).
R114_OPEN=1 python3 doc114.py <out.json>      after exam114.py train + judge and r115/whole115.py"""
import lib114 as L, books114 as B, numpy as np, pandas as pd, json, os, sys, gzip, pickle, time
FAB = os.path.join(L.HERE, "..", "..", "fable"); R = lambda x, n=4: None if x is None or not np.isfinite(x) else round(float(x), n)
PER = [("2005-12", "2005-01-01", "2012-12-31"), ("2013-19", "2013-01-01", "2019-12-31"), ("2020-26", "2020-01-01", "2026-12-23"), ("2023-26", "2023-01-01", "2026-12-23"), ("2005-26", "2005-01-01", "2026-12-23")]
FAMILY = [("group", "The gap of similar funds", "Are all funds of this kind cheap at the moment, or only this one?"), ("gap", "Its own gap, against its own past", "How far the price is below the worth, compared with 5 days to 3 years of its own history."), ("worth", "What the worth did", "Is the inside of the box holding its value, or losing it?"), ("price", "What the price did", "How it fell, how deep, and how far below its old high."), ("pay", "Payouts", "How much it pays out a year, and how that changed."), ("mood", "The mood of the US market", "How strongly shares and funds swing at the moment."), ("other", "Trading and calendar", "Money traded, size of the swings, and the month: funds get cheap in December and recover in January.")]


def family(k):
    """every indicator of learn114.facts in one of the seven families"""
    if k.startswith(("kind", "own_", "allgap")): return "group"
    if k.startswith("gap") or k == "halflife": return "gap"
    if k.startswith("worth") or k == "link_worth": return "worth"
    if k.startswith("price") or k in ("close_in_range", "range"): return "price"
    if k in ("payout", "since_payout"): return "pay"
    if k in ("us60", "us5", "usvol"): return "mood"
    return "other" if k in ("volp", "volratio", "volch", "shock", "shock1", "dollars", "amihud", "month") else "?"


if __name__ == "__main__":
    t0 = time.time(); out = sys.argv[1]; Z = L.panel(); el = L.usable(Z); sp_ = os.path.join(L.BASE, "r114", "score_open.pkl"); S = pickle.load(open(sp_, "rb"))["score"]; O = Z["O"]; y20 = O.shift(-21) / O.shift(-1) - 1; y20 = y20.where((y20.abs() < 1.5) & el); D = y20.stack().rename("y20").reset_index().set_axis(["date", "sym", "y20"], axis=1); D["t"] = D.date          # as in learn114.table: from the next open, 20 sessions
    # what the score is worth: the next 20 sessions of each tenth, against the average fund of the same day
    q = S["both"].stack().rename("both"); X = D[["date", "sym", "t", "y20"]].merge(q.reset_index().set_axis(["date", "sym", "both"], axis=1), on=["date", "sym"]); X = X[X.y20.notna()]; X["y"] = X.y20 - X.groupby("t").y20.transform("mean"); X["k"] = np.minimum((X.groupby("t").both.rank(pct=True) * 10 - 1e-9).astype(int), 9); dec = {n: [R(v, 5) for v in X[(X.date >= a) & (X.date <= b)].groupby(["t", "k"]).y.mean().unstack().mean()] for n, a, b in (("design", "2005-01-01", "2019-12-31"), ("exam", "2020-01-01", "2026-12-23"))}
    X["yr"] = X.date.dt.year; yr = X[X.date >= "2005-01-01"]; pos = {str(y): R(v, 5) for y, v in (yr[yr.k == 9].groupby(yr.date.dt.year).y.mean() - yr[yr.k == 0].groupby(yr.date.dt.year).y.mean()).items()}
    r = pickle.load(open(os.path.join(L.BASE, "r114", "rule_open.pkl"), "rb")); e, inv, t, nm, dt_, peer = r["e"], r["inv"], r["t"], r["names"], pd.DatetimeIndex(r["dates"]), r["peer"]; bi = (1 + r["bill"]).cumprod(); spy = Z["spy"].dropna(); A = pickle.load(open(os.path.join(L.BASE, "r107", "saudi_long109.pkl"), "rb"))["A"]; A = A if isinstance(A, pd.Series) else A[0]
    END = PER[-1][2]; e, peer, spy, bi = (q_.loc[:END] for q_ in (e, peer, spy, bi)); st = lambda s: s.loc["2004-12-31":].dropna(); we = st(e).resample("W-FRI").last().index; wk = lambda s: [int(round(1000 * v)) for v in np.log(st(s).resample("W-FRI").last().ffill().reindex(we).ffill() / st(s).iloc[0])]; week = dict(rule=wk(e), peer=wk(peer), sp=wk(spy), bill=wk(bi)); n = len(we)
    gm = Z["G"].ffill(limit=5).where(el); gm = gm[[c for c in gm if L.GROUP.get(c) in ("bond", "muni", "preferred")]].mean(axis=1).loc[:END]; gw = gm.loc["2004-12-31":].dropna(); lows = [(y, str(gm.loc[y].idxmin().date()), R(gm.loc[y].min())) for y in ("2008", "2020")]
    al = pd.Series(0, dt_).add(t.groupby(dt_[t.d1.astype(int) - 1]).size(), fill_value=0).add(t[t.xo > 0].groupby(dt_[t[t.xo > 0].xo.astype(int) - 1]).size(), fill_value=0).loc["2020":]          # orders of each evening
    P = lambda s: {m: [R(B.perf(s, a, b)["g"]), R(B.perf(s, a, b)["dd"])] for m, a, b in PER}; per = dict(rule=P(e), peer=P(peer), bill=P(bi), sp=P(spy), A=P(A))
    # the last 60 finished trades, none left out: price against worth from 45 sessions before the buy to 25 after the sale
    fin = t[t.xo > 0].sort_values(["xo", "d1", "j"]).tail(60); G = Z["G"]; names = json.load(open(os.path.join(FAB, "discount_funds.json"))); tr = []; Pr, Nv, ratio = Z["P"], Z["N"].ffill(limit=5), Z["A"] / Z["P"]
    for x in fin.iloc[::-1].itertuples():
        s = nm[int(x.j)]; a, b = int(x.d1), int(x.xo); lo, hi = a - 45, min(b + 25, len(dt_) - 1); bp = float(Z["O"][s].iloc[a] / ratio[s].iloc[a]); xp = float(Z["O"][s].iloc[b] / ratio[s].iloc[b]); g250 = G[s].iloc[a - 251:a - 1].mean(); k = lambda v: None if not np.isfinite(v) else int(round(1000 * v / bp))
        tr.append(dict(s=s, n=names.get(s, [s])[0], g=L.GROUP.get(s), b=str(dt_[a].date()), x=str(dt_[b].date()), d0=str(dt_[lo].date()), bi=a - lo, xi=b - lo, bp=R(bp, 3), xp=R(xp, 3), net=R(x.net), pay=R(x.net - (xp / bp - 1) + .004), g0=R(G[s].iloc[a - 1]), us=R(g250), g1=R(Nv[s].iloc[b - 1] and Pr[s].iloc[b - 1] / Nv[s].iloc[b - 1] - 1), p=[k(v) for v in Pr[s].iloc[lo:hi + 1]], w=[k(v) for v in Nv[s].iloc[lo:hi + 1]]))
    o = t[dt_[t.d1.astype(int)] >= "2020-01-01"]; f_ = o[o.xo > 0]; nt = f_.net
    M = json.load(gzip.open(os.path.join(FAB, "discount_2026.json.gz"), "rt")); use = {}
    for k, v in M["use"].items(): use[family(k)] = use.get(family(k), 0) + v
    assert "?" not in use, [k for k in M["use"] if family(k) == "?"]; top = sorted(M["use"].items(), key=lambda q: -q[1])[:12]
    W = json.load(open(os.path.join(L.HERE, "..", "r115", "whole115.json"))); keep = [("LIVE: Strategy A alone", "Your plan alone (now)", [100, 0, 0]), ("half A, half discount book", "Half your plan, half this", [50, 0, 50]), ("half A, quarter Rebound x1.5, quarter discount book", "Half your plan, a quarter Rebound 100, a quarter this", [50, 25, 25]), ("careful: half A + Leaders 50%, half Rebound x1.5 (bills)", "Half your plan with the Leaders, half Rebound 100", [50, 50, 0]), ("careful, US half shared with the discount book", "Half your plan with the Leaders, a quarter Rebound 100, a quarter this", [50, 25, 25])]
    last = e.loc["2020-01-01":]; dd = 1 - last / last.cummax(); lo_ = dd.idxmax(); pk = last.loc[:lo_].idxmax(); bk = last.loc[lo_:]; bk = bk[bk >= last[pk]].index[0]
    d = dict(v=1, asof=END, w0=str(we[0].date()), n=n, week=week, gap=[int(round(1000 * v)) for v in gw.resample("W-FRI").min().reindex(we).ffill()], gaps=dict(mean=R(gm.loc["2005":].mean()), now=R(gw.iloc[-1]), lows=lows, since=str(gw[gw < gw.iloc[-1]].loc[:gw.index[-1] - pd.Timedelta(days=60)].index[-1].date())), per=per, dec=dec, yrs=pos, use=[dict(k=k, t=a, s=b, v=R(use.get(k, 0), 3)) for k, a, b in FAMILY], top=[[k, R(v, 3)] for k, v in top], n_ind=len(M["use"]), rows=int(M["rows"]), trades=tr,
             feel=dict(n=len(o), year=R(len(o) / 6.98, 0), win=R((nt > 0).mean(), 3), avg=R(nt.mean(), 4), gain=R(nt[nt > 0].mean(), 4), loss=R(nt[nt <= 0].mean(), 4), worst=R(nt.min(), 4), held=R((f_.xo - f_.d1).mean(), 1), half=R((f_.xo - f_.d1).median(), 0), none=R((al == 0).mean(), 3), orders=R(al[al > 0].mean(), 1), last3=[R(q_.iloc[-1] / q_.loc[:"2026-09-30"].iloc[-1] - 1) for q_ in (e, peer)], inv=R(inv.loc["2020":].mean(), 3), funds=int((el.loc["2026"].sum(1)).median())), fall=dict(a=str(pk.date()), b=str(lo_.date()), c=str(bk.date()), dd=R(dd.max())),
             years={str(x.year): [R(v, 4) for v in y] for x, *y in zip(e.resample("YE").last().index, e.resample("YE").last().pct_change(), spy.reindex(e.index).ffill().resample("YE").last().pct_change(), peer.reindex(e.index).ffill().resample("YE").last().pct_change()) if x.year >= 2005}, acct=dict(per=["2005-08", "2009-12", "2013-19", "2020-26", "2023-26", "2005-26"], rows=[dict(t=b, mix=m, v=W[a]) for a, b, m in keep], sp=W["S&P 500 fund"]))
    json.dump(d, open(out, "w"), separators=(",", ":"), allow_nan=False, ensure_ascii=False); print(os.path.getsize(out), "bytes", f"{time.time()-t0:.0f}s"); print(json.dumps({k: d[k] for k in ("dec", "yrs", "gaps", "feel", "fall")}, indent=None)[:3500])
