"""Round 150: before the index funds must buy. MSCI and FTSE tell weeks ahead which Saudi shares join their lists; on the index day the funds buy them at the closing price.
Rule (fixed by analyst 4 before any list existed): buy at the open five sessions before the index day, sell in the closing auction of the index day.
The list: list150.csv (family, review, notice, index_day, segment, action, code, name, source, complete), made by search without looking at a price (lists150.py).
python3 index150.py rehearse                               days and names drawn by chance on 2013-19: how often would the lines let them pass? -> rehearsal150.json
python3 index150.py days                                   traded money only, no price move: does the index day have the jump? -> days150.json
R147_OPEN=1 R150_OPEN=1 python3 index150.py exam           2020-26 once, only after PREREG.md is pushed -> exam150.json"""
import os, sys, json, io, contextlib, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, "..", d)) for d in ("r147", "r149")]
from back147 import P, lim
from free149 import tt, net
B4 = 5


def events(p, L, families=("MSCI", "FTSE"), actions=("add", "up"), segments=("standard", "small", "large", "mid"), complete=True):
    """-> rows of the list as (share column, index of the index day, row); shares that are not in our price file are counted apart"""
    col = {}; [col.setdefault(c.split("~")[0].split(".")[0], j) for j, c in enumerate(p.cols)]; out, miss = [], []
    for r in L.itertuples():
        if r.family not in families or r.action not in actions or r.segment not in segments or (complete and not r.complete): continue
        x = int(np.searchsorted(p.dates.values, np.datetime64(r.index_day)))
        if x >= len(p.dates) or str(p.dates[x].date()) != r.index_day: miss.append((r.review, r.code, "no session on " + r.index_day)); continue
        if str(r.code) not in col: miss.append((r.review, r.code, r.name)); continue
        out.append((col[str(r.code)], x, r))
    seen = set(); keep = []
    for j, x, r in sorted(out, key=lambda q: (q[1], q[0])):                                              # both families on one day: one trade
        if (j, x) not in seen: seen.add((j, x)); keep.append((j, x, r))
    return keep, miss


def holes(p):
    """sessions for which our price file has prices for fewer than 60 of 100 shares that had one in the five sessions before: a hole in the file, not a halt of the market"""
    if not hasattr(p, "hole"): h = np.isfinite(p.C); p.hole = h.sum(1) < .6 * pd.DataFrame(h).rolling(6, min_periods=1).max().values.sum(1)
    return p.hole


def trades(p, E, first=-B4, last=0, sell="close", cost=.004, late=0, liquid=False, start=None):
    """one row a share and index day. The average share: all easily traded shares from the same open to the same close (or open)."""
    T = len(p.dates); L = []; H = holes(p); why = dict(edge=0, hole=0, notice=0, no_open=0, locked=0, broken=0, too_small=0)
    for j, x, r in E:
        n0 = getattr(r, "notice", None); i0 = x + first + late if start is None else int(np.searchsorted(p.dates.values, np.datetime64(n0), side="right")); k = x + last + (1 if sell == "open" else 0)
        if i0 < 1 or k >= T or i0 > k: why["edge"] += 1; continue
        if H[x] and not np.isfinite(p.C[x, j]): why["hole"] += 1; continue                                # no closing price on the index day because the file has a hole: not judged
        if isinstance(n0, str) and n0 and np.datetime64(n0) >= p.dates.values[i0]: why["notice"] += 1; continue
        if liquid and not p.el[i0 - 1, j]: why["too_small"] += 1; continue
        o0 = p.O[i0, j]
        if not np.isfinite(o0) or p.V[i0, j] <= 0: why["no_open"] += 1; continue
        if o0 >= p.F[i0 - 1, j] * (1 + lim(p.dates[i0]) * .94): why["locked"] += 1; continue
        A = p.C if sell == "close" else p.O; q, z = A, k
        while z < min(k + 10, T - 1) and (not np.isfinite(q[z, j]) or q[z, j] <= p.F[z - 1, j] * (1 - lim(p.dates[z]) * .94)): z += 1; q = p.O      # no price, or locked at the lower limit: the first later open
        s = np.abs(np.diff(np.log(p.F[i0 - 1:z + 1, j])))
        if np.nanmax(s) > .25: why["broken"] += 1; continue
        o1 = q[z, j] if np.isfinite(q[z, j]) else p.F[z, j]; raw = o1 / o0 - 1; e = p.el[i0 - 1] & np.isfinite(p.O[i0]) & np.isfinite(q[z]); m = q[z][e] / p.O[i0][e] - 1; m = float(np.mean(m[np.abs(m) < .6]))
        L.append(dict(day=p.dates[x], x=x, buy=i0, out=z, at_close=q is A and sell == "close", j=j, s=p.cols[j].split("~")[0].split(".")[0], fam=getattr(r, "family", ""), seg=getattr(r, "segment", ""), act=getattr(r, "action", ""), raw=raw, net=net(raw, cost), over=raw - m, on=net(raw, cost) - m, avg=m, small=not p.el[i0 - 1, j]))
    return pd.DataFrame(L), why


def say(d, lab, why=None):
    if len(d) < 3: print(f"{lab:46s} only {len(d)} trades"); return dict(trades=len(d))
    D = d.groupby("x")[["net", "over", "on"]].mean()
    o = dict(trades=len(d), days=len(D), net=round(100 * D.net.mean(), 2), t=round(tt(D.net), 1), over=round(100 * D.over.mean(), 2), t_over=round(tt(D.over), 1), on=round(100 * D.on.mean(), 2), t_on=round(tt(D.on), 1), trade=round(100 * d.net.mean(), 2), middle=round(100 * d.net.median(), 2), won=round(100 * float((d.net > 0).mean())), days_won=round(100 * float((D.net > 0).mean())), worst=round(100 * d.net.min(), 1), best=round(100 * d.net.max(), 1))
    print(f"{lab:46s}", o, "" if why is None else {k: v for k, v in why.items() if v}); return o


def account(p, d, a, b, part=.10, most=10, side=.002):
    """10% of the account for each share, at most ten at once, the most traded first; bought at the open, sold at the close (or the later open); idle money earns nothing"""
    i0, i1 = np.searchsorted(p.dates.values, np.datetime64(a)), min(np.searchsorted(p.dates.values, np.datetime64(b), side="right"), len(p.dates)) - 1; q = d[(d.buy >= i0) & (d.out <= i1)]; buy, eq, cash, pos = {}, [], 1., {}
    for n, r in enumerate(q.itertuples()): buy.setdefault(r.buy, []).append((-p.med[r.buy - 1, r.j] if np.isfinite(p.med[r.buy - 1, r.j]) else 0., n, r.j, r.raw, r.out, r.at_close))
    for t in range(i0, i1 + 1):
        for n in [n for n, v in pos.items() if v[2] == t and not v[5]]: u, j, _, px, raw, _ = pos.pop(n); cash += u * px * (1 + raw) * (1 - side)
        base = eq[-1] if eq else 1.
        for _, n, j, raw, e, c in sorted(buy.get(t, [])):
            m = min(base * part, cash)
            if len(pos) < most and m > 1e-6: px = p.O[t, j]; pos[n] = (m / (px * (1 + side)), j, e, px, raw, c); cash -= m
        for n in [n for n, v in pos.items() if v[2] == t and v[5]]: u, j, _, px, raw, _ = pos.pop(n); cash += u * px * (1 + raw) * (1 - side)
        eq.append(cash + sum(v[0] * p.F[t, v[1]] for v in pos.values()))
    e = np.r_[1., eq]; y = (p.dates[i1] - p.dates[i0]).days / 365.25; return round(100 * (e[-1] ** (1 / y) - 1), 2), round(100 * float((1 - e / np.maximum.accumulate(e)).max()), 1)


def luck(p, d, E, a, b, sets=2000, first=-B4, last=0, sell="close", far=10, seed=150):
    """the same groups of shares, each group moved together to another day of the same years: the share of such sets that did worse, in points over the average share"""
    T = len(p.dates); i0, i1 = np.searchsorted(p.dates.values, np.datetime64(a)), min(np.searchsorted(p.dates.values, np.datetime64(b), side="right"), T) - 1; hi = last + (1 if sell == "open" else 0); t = np.arange(max(i0, 1 - first), min(i1, T - 1 - hi)); A = np.where(np.isfinite(p.C), p.C, np.nan) if sell == "close" else p.O
    R = A[t + hi] / p.O[t + first] - 1; up = np.array([lim(x) for x in p.dates[t + first]]); ok = np.isfinite(R) & (p.V[t + first] > 0) & (p.O[t + first] < p.F[t + first - 1] * (1 + .94 * up[:, None])); st = np.abs(np.diff(np.log(p.F), axis=0, prepend=np.nan)); big = pd.DataFrame(np.nan_to_num(st) > .25).rolling(hi - first + 1, min_periods=1).max().values.astype(bool); ok &= ~big[t + hi]
    e = p.el[t + first - 1] & np.isfinite(R) & (np.abs(R) < .6); m = np.where(e, R, 0).sum(1) / np.maximum(e.sum(1), 1); X = np.where(ok, R - m[:, None], np.nan); idx = np.unique([x for _, x, _ in E]); free = np.all([np.abs(t - x) >= far for x in idx], axis=0); rng = np.random.default_rng(seed); G = []
    for _, g in d.groupby("x"):
        v = X[:, g.j.values]; n = np.isfinite(v).sum(1); v = np.nanmean(np.where(np.isfinite(v), v, np.nan), 1); v = v[free & (n >= max(1, len(g) / 2))]
        if len(v) >= 50: G.append(v[rng.integers(0, len(v), sets)])
    z = np.mean(G, 0); real = d.groupby("x").over.mean().mean(); return round(100 * float((z < real).mean()), 1), round(100 * float(z.mean()), 2), round(100 * float(np.quantile(z, .975)), 2)


def lines(p, E, A, B, tag, need=(80, 30), rule={}, t1=2.5, skip="2024"):
    """A = (from, to) of the whole window, B = of the recent one -> every line of the plan"""
    inB = lambda d: d[(d.day >= B[0]) & (d.day <= B[1])]; avg = lambda x, k="net": float(x.groupby("x")[k].mean().mean()) if len(x) else -1.; T_ = lambda x, k: tt(x.groupby("x")[k].mean()); O = {"list": len(E)}; print(f"=== {tag}: {len(E)} added shares in the list"); d, w = trades(p, E, **rule); d = d[(d.day >= A[0]) & (d.day <= A[1])]; c8 = trades(p, E, cost=.008, **rule)[0]; la = trades(p, E, late=1, **rule)[0]
    O["rule"] = say(d, "THE RULE, 0.4%", w); O["rule since"] = say(inB(d), "  the recent window"); O["years"] = {int(y): [len(g), g.x.nunique(), round(100 * g.groupby("x").net.mean().mean(), 2), round(100 * g.groupby("x").over.mean().mean(), 2)] for y, g in d.groupby(d.day.dt.year)}; print("   by year (trades, days, after costs, over the average share):", O["years"]); L = {}
    L["0 enough"] = len(d) >= need[0] and d.x.nunique() >= need[1]; L["1 earns after costs"] = bool(avg(d) > 0 and T_(d, "net") >= t1 and avg(inB(d)) > 0 and avg(c8) > 0 and avg(inB(c8)) > 0)
    L["2 beats the average share"] = bool(T_(d, "over") >= 2 and avg(inB(d), "over") > 0 and avg(d, "on") > 0 and avg(inB(d), "on") > 0); k = {x: rule[x] for x in ("first", "last", "sell") if x in rule}; O["luck"] = luck(p, d, E, *A, **k); O["luck since"] = luck(p, inB(d), E, *B, **k); L["3 better than luck"] = O["luck"][0] > 97.5 and O["luck since"][0] >= 80
    L["4 one session late"] = bool(avg(la) > 0 and avg(inB(la)) > 0); q = d.sort_values("net"); day = d.groupby("x").net.sum(); O["biggest day's part of the profit"] = round(100 * float(day.max() / day.sum())) if day.sum() > 0 else None; L["5 not a few lucky ones"] = bool(avg(q.iloc[:-3]) > 0 and day.sum() > 0 and day.max() <= .25 * day.sum())
    O["account"], O["account since"] = account(p, d, *A), account(p, d, *B); O["account 0.8%"] = account(p, d, *A, side=.004), account(p, d, *B, side=.004); L["6 the account"] = O["account"][0] > 0 and O["account since"][0] > 0 and O["account"][1] <= 10
    if skip: z = d[d.day.dt.year != int(skip)]; O["without " + skip] = say(z, "without " + skip), say(inB(z), "   since 2023"); L["7 without " + skip] = bool(min(avg(z), avg(z, "over"), avg(inB(z)), avg(inB(z), "over")) > 0)
    print("   luck (better than so many of 100 sets, their average, their 97.5):", O["luck"], O["luck since"], "| account, growth a year / worst fall:", O["account"], O["account since"], "at 0.8%", O["account 0.8%"], "| biggest day", O["biggest day's part of the profit"], "% of the profit"); O["lines"] = L; O["all"] = all(L.values()); print("   LINES", L, "->", "ALL HOLD" if O["all"] else "FAILS"); return O, d


def dumped(p, X, money=3., weak=.015):
    """part B: on the evening of each index day the easily traded shares with three times their usual money that closed 1.5 points weaker than the average share"""
    E = []
    for x in sorted(set(X)):
        for j in np.flatnonzero(p.el[x] & (p.V[x] >= money * p.med[x - 1]) & (np.expm1(p.r[x]) <= p.pct[x] - weak)): E.append((int(j), int(x), type("R", (), dict(family="", segment="", action="dumped", notice=""))()))
    return E


def beside(p, L, E, A, B):
    O = {}; inB = lambda d: d[(d.day >= B[0]) & (d.day <= B[1])]; two = lambda d, lab, w=None: (say(d, lab, w), say(inB(d), "   since 2023"))
    for lab, kw in (("0.8% costs", dict(cost=.008)), ("bought one session late", dict(late=1)), ("bought 3 sessions before", dict(first=-3)), ("bought 7 sessions before", dict(first=-7)), ("bought 10 sessions before", dict(first=-10)), ("bought at the first open after the notice", dict(start="notice")), ("sold at the open of the index day", dict(last=-1, sell="open")), ("sold at the next open after it", dict(sell="open")), ("the five sessions after", dict(first=1, last=5, sell="open")), ("easily traded shares only", dict(liquid=True))): d, w = trades(p, E, **kw); O[lab] = two(d, lab, w)
    d = trades(p, E)[0]
    for lab, k in (("MSCI", d.fam == "MSCI"), ("FTSE", d.fam == "FTSE"), ("standard, large or mid", d.seg.isin(["standard", "large", "mid"])), ("small cap", d.seg == "small"), ("new names", d.act == "add"), ("moved up", d.act == "up"), ("the average share rose meanwhile", d.avg > 0), ("the average share fell meanwhile", d.avg <= 0)): O[lab] = two(d[k], lab)
    for lab, act in (("early entries", ("early",)), ("moved down", ("down",)), ("deleted, before the index day", ("delete",))): e, _ = events(p, L, actions=act, complete=False); O[lab] = two(trades(p, e)[0], lab) if e else None
    e, _ = events(p, L, actions=("delete",), complete=False); O["deleted, the five sessions after"] = two(trades(p, e, first=1, last=5, sell="open")[0], "deleted, the five sessions after") if e else None; e, _ = events(p, L, complete=False); O["all reviews, complete or not"] = two(trades(p, e)[0], "all reviews, complete or not"); return O


if __name__ == "__main__":
    what = sys.argv[1]; O = {}
    if what == "rehearse":
        assert os.environ.get("R150_OPEN") != "1" and os.environ.get("R147_OPEN") != "1"; p = P("live"); assert p.dates[-1].year == 2019; A, B = ("2013-08-15", "2019-12-31"), ("2017-01-01", "2019-12-31"); rng = np.random.default_rng(150); n = nb = 0; i0 = int(np.searchsorted(p.dates.values, np.datetime64(A[0]))); Rw = type("R", (), dict(family="MSCI", segment="small", action="add", notice=""))
        for k in range(40):
            X = np.sort(rng.choice(np.arange(i0 + 70, len(p.dates) - 12), 45, replace=False)); E = [(int(j), int(x), Rw()) for x in X for j in rng.choice(np.flatnonzero(p.el[x - 10]), int(rng.integers(1, 6)), replace=False)]
            with contextlib.redirect_stdout(io.StringIO()): n += lines(p, E, A, B, "chance", skip="2016")[0]["all"]; nb += lines(p, dumped(p, X), A, B, "chance", need=(20, 15), rule=dict(first=1, last=5, sell="open"), skip=None)[0]["all"]
        O = {"passes by chance, of 40": int(n), "part B passes by chance, of 40": int(nb)}; print(O); json.dump(O, open(os.path.join(HERE, "rehearsal150.json"), "w"), indent=1)
    if what in ("days", "exam"):
        L = pd.read_csv(os.path.join(HERE, "list150.csv"), dtype=str, keep_default_na=False); L["complete"] = L.complete == "yes"
    if what == "days":                                                             # traded money only
        assert os.environ.get("R147_OPEN") == "1"; p = P("live"); E, miss = events(p, L, complete=False, actions=("add", "up", "early", "down", "delete")); V = p.V / np.where(p.med > 0, p.med, np.nan); O = {}
        for x in sorted({x for _, x, _ in E}): js = [j for j, y, r in E if y == x]; f = lambda t: round(float(np.nanmedian(V[t, js])), 1) if t < len(p.dates) else None; O[str(p.dates[x].date())] = dict(shares=len(js), two_before=f(x - 2), day_before=f(x - 1), index_day=f(x), day_after=f(x + 1))
        for k, v in O.items(): print(k, v, "" if v["index_day"] == max(z for z in (v["two_before"], v["day_before"], v["index_day"], v["day_after"]) if z is not None) else "<-- another day is busier")
        print("not in our price file:", miss); json.dump(dict(days=O, missing=miss), open(os.path.join(HERE, "days150.json"), "w"), indent=1, default=str)
    if what == "exam":
        assert os.environ.get("R150_OPEN") == "1" and os.environ.get("R147_OPEN") == "1"; p = P("live"); e = str(p.dates[-1].date()); A, B = ("2020-01-01", e), ("2023-01-01", e); E, miss = events(p, L); O["missing in our price file"] = miss; O["exam"], d = lines(p, E, A, B, "2020-26 with 2023-26"); O["beside"] = beside(p, L, E, A, B)
        at = {str(d.date()): i for i, d in enumerate(p.dates)}; X = [at[v] for v in sorted(set(pd.read_csv(os.path.join(HERE, "indexdays150.csv"), dtype=str).index_day)) if v in at and at[v] + 6 < len(p.dates)]; O["index days"] = len(X)            # every index day of both families since 2020 that our price file has; O["part B"], b = lines(p, dumped(p, X), A, B, "part B: what the funds dumped", rule=dict(first=1, last=5, sell="open"), skip=None); d.drop(columns=["raw"]).round(5).to_csv(os.path.join(os.environ["RE_WORK"], "..", "r150", "trades150.csv"), index=False); json.dump(O, open(os.path.join(HERE, "exam150.json"), "w"), indent=1, default=str)
