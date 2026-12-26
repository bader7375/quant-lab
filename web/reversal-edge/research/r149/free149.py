"""Round 149: the free-share crowd. A company calls the meeting that will hand out free shares (new shares for nothing; the price is cut by the same part the next day).
Rule (fixed by analyst 4 before this program existed): buy at the open five sessions before the meeting, sell at the open of the meeting day.
Dates: Yahoo's list of splits (fetch149.py). The listed day is the first session with the cut price, so the meeting day is the session before it. Free shares = 1.01 to 3 new shares for one old one (5 and more are cuts of the face value, below 1 are cuts of capital).
python3 free149.py practice <splits.json>                 meetings up to 2019 only, nothing later is loaded -> practice149.json
python3 free149.py rehearse <splits.json>                 the exam's lines on 2013-19 (second window 2017-19), and on dates drawn by chance
R147_OPEN=1 R149_OPEN=1 python3 free149.py exam <splits.json>      2020-26 once, only after PREREG.md is pushed -> exam149.json"""
import os, sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "r147"))
from back147 import P, lim
LOW, HIGH = 1.01, 3.
tt = lambda x: float(np.mean(x) / (np.std(x, ddof=1) / np.sqrt(len(x)))) if len(x) > 2 else np.nan
net = lambda r, c: (1 + r) * (1 - c / 2) / (1 + c / 2) - 1


def meetings(p, splits, a, b):
    """-> (share column, index of the first session with the cut price, ratio), in order of days"""
    col = {}; [col.setdefault(c.split("~")[0].split(".")[0], j) for j, c in enumerate(p.cols)]; out = []
    for s, v in splits.items():
        if s not in col: continue
        for day, r in v:
            if a <= day <= b and LOW < r <= HIGH:
                x = int(np.searchsorted(p.dates.values, np.datetime64(day)))
                if x < len(p.dates) and (p.dates[x] - pd.Timestamp(day)).days <= 6: out.append((col[s], x, r))
    return sorted(out, key=lambda q: (q[1], q[0]))


def trades(p, M, first=-6, last=-1, cost=.004, late=0, liquid=False, lock=True):
    """one row a meeting. first / last: sessions from the first cut-price session. The average share = all easily traded shares over the same two opens."""
    L = []; why = dict(no_open=0, locked=0, broken=0, too_small=0, edge=0)
    for j, x, ratio in M:
        i0, i1 = x + first + late, x + last
        if i0 < 1 or i1 >= len(p.dates): why["edge"] += 1; continue
        if liquid and not p.el[i0 - 1, j]: why["too_small"] += 1; continue
        o0 = p.O[i0, j]
        if not np.isfinite(o0) or p.V[i0, j] <= 0: why["no_open"] += 1; continue
        if lock and o0 >= p.F[i0 - 1, j] * (1 + lim(p.dates[i0]) * .94): why["locked"] += 1; continue
        k = i1
        while k < min(i1 + 10, len(p.dates) - 1) and (not np.isfinite(p.O[k, j]) or p.O[k, j] <= p.F[k - 1, j] * (1 - lim(p.dates[k]) * .94)): k += 1      # no price or locked at the lower limit: the first later open
        step = np.abs(np.diff(np.log(p.F[i0 - 1:k + 1, j])))
        if np.nanmax(step) > .25: why["broken"] += 1; continue
        o1 = p.O[k, j] if np.isfinite(p.O[k, j]) else p.F[k, j]; r = o1 / o0 - 1; e = p.el[i0 - 1] & np.isfinite(p.O[i0]) & np.isfinite(p.O[k]); m = p.O[k][e] / p.O[i0][e] - 1; m = float(np.mean(m[np.abs(m) < .6]))
        L.append(dict(day=p.dates[i0], out=p.dates[k], s=p.cols[j], j=j, x=x, ratio=ratio, raw=r, net=net(r, cost), over=r - m, on=net(r, cost) - m, small=not p.el[i0 - 1, j]))
    return pd.DataFrame(L), why


def say(d, lab, why=None):
    D = d.groupby("day")[["net", "over", "on"]].mean(); m = D.groupby([D.index.year, D.index.month]).mean()
    o = dict(meetings=len(d), days=len(D), net=round(100 * D.net.mean(), 2), t=round(tt(D.net), 1), over=round(100 * D.over.mean(), 2), t_over=round(tt(D.over), 1), on=round(100 * D.on.mean(), 2), t_on=round(tt(D.on), 1), t_month=round(tt(m.net), 1), middle=round(100 * d.net.median(), 2), won=round(100 * float((d.net > 0).mean())), worst=round(100 * d.net.min(), 1), best=round(100 * d.net.max(), 1))
    print(f"{lab:44s}", o, "" if why is None else {k: v for k, v in why.items() if v}); return o


def table(p, S, a, b, tag):
    M = meetings(p, S, a, b); O = {}; print(f"--- {tag}: {len(M)} meetings in the list"); d, w = trades(p, M); O["rule"] = say(d, "THE RULE, 0.4%", w)
    O["years"] = {int(y): [len(g), round(100 * g.net.mean(), 2), round(100 * g.over.mean(), 2)] for y, g in d.groupby(d.day.dt.year)}; print("   by year (trades, after costs, over the average share):", O["years"])
    for lab, kw in (("0.8% costs", dict(cost=.008)), ("easily traded shares only", dict(liquid=True)), ("bought one session late", dict(late=1)), ("bought 10 sessions before", dict(first=-11)), ("bought 7 sessions before", dict(first=-8)), ("bought 3 sessions before", dict(first=-4)), ("held over the meeting night", dict(last=0)), ("the five sessions after", dict(first=0, last=5))): O[lab] = say(trades(p, M, **kw)[0], lab)
    q = d.sort_values("net"); O["without its three best"] = say(q.iloc[:-3], "without its three best"); b_ = d.ratio >= 1.25; O["gift of a quarter or more"] = say(d[b_], "gift of a quarter or more"); O["smaller gifts"] = say(d[~b_], "smaller gifts") if (~b_).sum() > 3 else None
    O["other times"] = {k: (lambda z: [round(100 * z.groupby("day").over.mean().mean(), 2), round(tt(z.groupby("day").over.mean()), 1)])(trades(p, M, first=-6 + k, last=-1 + k)[0]) for k in (-60, -50, -40, -30, -25, -20, -15, -10, -5, 5, 10, 15, 20, 30, 40, 60)}; print("   the same shares at other times (sessions away: over the average share, t):", O["other times"]); return O, d


# ---------- the exam's lines
def account(p, d, a, b, part=.10, most=10, side=.002):
    """a place of 10% of the account for every meeting, at most ten at once, never borrowed; what is not used earns nothing"""
    i0, i1 = np.searchsorted(p.dates.values, np.datetime64(a)), min(np.searchsorted(p.dates.values, np.datetime64(b), side="right"), len(p.dates)) - 1; q = d[(d.day >= p.dates[i0]) & (d.out <= p.dates[i1])]; ix = {t: k for k, t in enumerate(p.dates)}; buy, sell, eq, cash, pos = {}, {}, [], 1., {}
    for n, r in enumerate(q.itertuples()): buy.setdefault(ix[r.day], []).append((n, r.j, r.raw, ix[r.out]))
    for t in range(i0, i1 + 1):
        for n in [n for n, v in pos.items() if v[2] == t]: u, j, _, px, raw = pos.pop(n); cash += u * px * (1 + raw) * (1 - side)
        base = eq[-1] if eq else 1.
        for n, j, raw, e in buy.get(t, []):
            m = min(base * part, cash)
            if len(pos) < most and m > 1e-6: px = p.O[t, j]; pos[n] = (m / (px * (1 + side)), j, e, px, raw); cash -= m
        eq.append(cash + sum(u * p.F[t, j] for u, j, _, _, _ in pos.values()))
    e = np.r_[1., eq]; y = (p.dates[i1] - p.dates[i0]).days / 365.25; return round(100 * (e[-1] ** (1 / y) - 1), 2), round(100 * float((1 - e / np.maximum.accumulate(e)).max()), 1)


def luck(p, M, d, a, b, sets=2000, h=5, far=20, seed=149):
    """the same shares, as many trades, on other days of the same years (20 or more sessions from any meeting of that share): the share of such sets that did worse, in points over the average share"""
    T = len(p.dates); i0, i1 = np.searchsorted(p.dates.values, np.datetime64(a)), min(np.searchsorted(p.dates.values, np.datetime64(b), side="right"), T) - h - 1; t = np.arange(max(i0, 1), i1); up = np.array([lim(x) for x in p.dates[t]]); Of = np.where(np.isfinite(p.O), p.O, p.F)
    R = Of[t + h] / Of[t] - 1; ok = np.isfinite(p.O[t]) & (p.V[t] > 0) & (p.O[t] < p.F[t - 1] * (1 + .94 * up[:, None])); st = np.abs(np.diff(np.log(p.F), axis=0, prepend=np.nan)); big = pd.DataFrame(np.nan_to_num(st) > .25).rolling(h + 1, min_periods=1).max().values.astype(bool); ok &= ~big[t + h]
    e = p.el[t - 1] & np.isfinite(p.O[t]) & np.isfinite(p.O[t + h]) & (np.abs(R) < .6); m = np.where(e, R, 0).sum(1) / np.maximum(e.sum(1), 1); X = R - m[:, None]; rng = np.random.default_rng(seed); own = {}; [own.setdefault(j, []).append(x - 6) for j, x, _ in M]; G = []
    for j in d.j.values:
        k = ok[:, j] & np.all([np.abs(t - x) >= far for x in own[j]], axis=0); v = X[k, j]
        if len(v) >= 50: G.append(v[rng.integers(0, len(v), sets)])
    z = np.mean(G, 0); return round(100 * float((z < d.over.mean()).mean()), 1), round(100 * float(z.mean()), 2), round(100 * float(np.quantile(z, .975)), 2)


def lines(p, S, A, B, tag, need=40, sample=True):
    """A = (from, to) of the whole window, B = of the recent one. -> every line of the plan, and all versions beside it"""
    M = meetings(p, S, *A); inB = lambda d: d[(d.day >= B[0]) & (d.day <= B[1])]; O = {"list": len(M)}; print(f"=== {tag}: {len(M)} meetings in the list"); d, w = trades(p, M); c8 = trades(p, M, cost=.008)[0]; la = trades(p, M, late=1)[0]; avg = lambda x, k="net": float(x.groupby("day")[k].mean().mean()); T = lambda x, k: tt(x.groupby("day")[k].mean())
    O["rule"] = say(d, "THE RULE, 0.4%", w); O["rule since"] = say(inB(d), "  the recent window"); O["years"] = {int(y): [len(g), round(100 * g.net.mean(), 2), round(100 * g.over.mean(), 2)] for y, g in d.groupby(d.day.dt.year)}; print("   by year:", O["years"]); L = {}
    q = d.sort_values("net"); L["0 enough meetings"] = len(d) >= need
    L["1 earns after costs"] = bool(avg(d) > 0 and T(d, "net") >= 2 and avg(inB(d)) > 0 and avg(c8) > 0 and avg(inB(c8)) > 0)
    L["2 beats the average share"] = bool(T(d, "over") >= 2 and avg(inB(d), "over") > 0 and avg(d, "on") > 0 and avg(inB(d), "on") > 0)
    O["luck"] = luck(p, M, d, *A); O["luck since"] = luck(p, M, inB(d), *B); L["3 better than luck"] = O["luck"][0] >= 97.5 and O["luck since"][0] >= 80; L["4 one session late"] = bool(avg(la) > 0 and avg(inB(la)) > 0)
    day = d.groupby("day").net.sum(); O["biggest day's part of the profit"] = round(100 * float(day.max() / day.sum())) if day.sum() > 0 else None; L["5 not a few lucky ones"] = bool(avg(q.iloc[:-3]) > 0 and day.sum() > 0 and day.max() <= .25 * day.sum())
    O["account"] = account(p, d, *A); O["account since"] = account(p, d, *B); O["account 0.8%"] = account(p, d, *A, side=.004), account(p, d, *B, side=.004); L["6 the account"] = O["account"][0] > 0 and O["account since"][0] > 0 and O["account"][1] <= 10
    print("   luck (better than so many of 100 sets, their average, their 97.5):", O["luck"], O["luck since"], "| account, growth a year / worst fall:", O["account"], O["account since"], "at 0.8%", O["account 0.8%"], "| biggest day", O["biggest day's part of the profit"], "% of the profit"); O["lines"] = L; O["all"] = all(L.values()); print("   LINES", L, "->", "ALL HOLD" if O["all"] else "FAILS"); return O, d, M


def beside(p, S, M, A, B):
    O = {}; inB = lambda d: d[(d.day >= B[0]) & (d.day <= B[1])]
    for lab, kw in (("0.8% costs", dict(cost=.008)), ("bought one session late", dict(late=1)), ("easily traded shares only", dict(liquid=True)), ("bought 10 sessions before", dict(first=-11)), ("bought 7 sessions before", dict(first=-8)), ("bought 3 sessions before", dict(first=-4)), ("held over the meeting night", dict(last=0)), ("the five sessions after", dict(first=0, last=5))): z = trades(p, M, **kw)[0]; O[lab] = say(z, lab), say(inB(z), "   since")
    d = trades(p, M)[0]; b_ = d.ratio >= 1.25; O["gift of a quarter or more"] = say(d[b_], "gift of a quarter or more"), say(inB(d[b_]), "   since"); O["smaller gifts"] = say(d[~b_], "smaller gifts"), say(inB(d[~b_]), "   since"); g = d.on - d.net; up = -g > 0; O["the market rose"] = say(d[up], "the average share rose meanwhile"); O["the market fell"] = say(d[~up], "the average share fell meanwhile")
    global LOW, HIGH; keep = LOW, HIGH; LOW, HIGH = 4.9, 1000.; F = meetings(p, S, *A); LOW, HIGH = keep
    if len(F) > 5: z = trades(p, F)[0]; O["cuts of the face value (no gift)"] = say(z, "cuts of the face value (no gift)")
    return O


if __name__ == "__main__":
    S = json.load(open(sys.argv[2])); O = {}
    if sys.argv[1] == "practice":
        assert os.environ.get("R149_OPEN") != "1" and os.environ.get("R147_OPEN") != "1"; p = P("live"); assert p.dates[-1].year == 2019
        O["2015-19"], d = table(p, S, "2015-01-01", "2019-12-31", "2015-19"); O["2013-14"], _ = table(p, S, "2013-08-15", "2014-12-31", "July 2013 to 2014, not seen before"); q = P("old"); O["2010-12"], _ = table(q, S, "2010-01-01", "2012-12-31", "2010-12, not seen before (old price file)")
        B = pd.read_pickle(sys.argv[3]) if len(sys.argv) > 3 else None
        if B is not None:
            mine = {(p.cols[j].split("~")[0].split(".")[0], p.dates[x]) for j, x, _ in meetings(p, S, "2015-01-01", "2019-12-31")}; his = {(r.s, r.day_ex) for r in B.itertuples()}; same = mine & his; near = {(s, a) for s, a in his - same if any(s == u and abs((a - v).days) <= 7 for u, v in mine)}; print("lists: outside", len(mine), "analyst", len(his), "same day", len(same), "within a week", sorted((s, str(a.date())) for s, a in near), "only analyst", sorted((s, str(a.date())) for s, a in his - same - near)); print("only outside", sorted((s, str(a.date())) for s, a in mine - his if not any(s == u and abs((a - v).days) <= 7 for u, v in his)))
        json.dump(O, open(os.path.join(HERE, "practice149.json"), "w"), indent=1, default=str)
    if sys.argv[1] == "rehearse":
        assert os.environ.get("R149_OPEN") != "1" and os.environ.get("R147_OPEN") != "1"; p = P("live"); A, B = ("2013-08-15", "2019-12-31"), ("2017-01-01", "2019-12-31"); O["practice as an exam"], d, M = lines(p, S, A, B, "2013-19 with 2017-19"); rng = np.random.default_rng(1); n = 0
        import io, contextlib
        for k in range(40):                                                        # meetings on days drawn by chance: how often would the lines let them pass?
            F = {}
            for j, x, r in M: s_ = p.cols[j].split("~")[0].split(".")[0]; F.setdefault(s_, []).append([str(p.dates[int(rng.integers(20, len(p.dates) - 10))].date()), r])
            with contextlib.redirect_stdout(io.StringIO()): n += lines(p, F, A, B, "chance")[0]["all"]
        O["passes by chance, of 40"] = int(n); print("dates drawn by chance: all lines hold in", n, "of 40"); json.dump(O, open(os.path.join(HERE, "rehearsal149.json"), "w"), indent=1, default=str)
    if sys.argv[1] == "exam":
        assert os.environ.get("R149_OPEN") == "1" and os.environ.get("R147_OPEN") == "1"; p = P("live"); e = str(p.dates[-1].date()); A, B = ("2020-01-01", e), ("2023-01-01", e); O["exam"], d, M = lines(p, S, A, B, "2020-26 with 2023-26"); O["beside"] = beside(p, S, M, A, B)
        d.drop(columns=["raw"]).round(5).to_csv(os.path.join(os.path.dirname(sys.argv[2]), "trades149.csv"), index=False); json.dump(O, open(os.path.join(HERE, "exam149.json"), "w"), indent=1, default=str)
