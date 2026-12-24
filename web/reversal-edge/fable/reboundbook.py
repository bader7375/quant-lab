"""The Rebound 100 picture book for the terminal (rule: research/r109; numbers: the complete share list of research/r111): one document made once from the tested accounts. It changes only when the research changes; the evening list is rebound100.py.
Usage: RE_WORK=<work folder> R107_OPEN=1 R108_OPEN=1 R109_OPEN=1 python3 reboundbook.py   -> <work>/fable/lab_rebound.json (the terminal's lab/rebound)
Needs the rounds' own files (r111/risk111.py make, r109/risk109.py show, saudi_accounts of round 108, r111/crash111.json, r111/walkmix111.json) and the prices of rebound100.py fetch."""
import os, sys, json, pickle, numpy as np, pandas as pd
os.environ.setdefault("REB", "111"); TAG = os.environ["REB"]
HERE = os.path.dirname(os.path.abspath(__file__)); RS = os.path.join(HERE, "..", "research")
for p in ("r109", "r108", "r107"): sys.path.insert(0, os.path.join(RS, p))
import together109 as TG, together108 as T, rebound100 as Q, rebound109 as RB
import sim106 as S
OUT = os.path.join(Q.WORK, "fable", "lab_rebound.json"); END = "2026-12-23"
U = {"1": "8 x 5% + 20 x 2.5%", "1.5": "8 x 7.5% + 20 x 3.75%", "2": "8 x 10% + 20 x 5%"}; SA = {"A": "A alone", "L50": "A + Leaders 50%", "L75": "A + Leaders 75%"}
P55 = [("1972-79", "1972-01-01", "1979-12-31"), ("1980-89", "1980-01-01", "1989-12-31"), ("1990-99", "1990-01-01", "1999-12-31"), ("2000-09", "2000-01-01", "2009-12-31"), ("2010-19", "2010-01-01", "2019-12-31"), ("2020-26", "2020-01-01", END), ("1972-2026", "1972-01-01", END)]
P13 = [("2013-19", "2013-01-01", "2019-12-31"), ("2020-26", "2020-01-01", END), ("2023-26", "2023-01-01", END), ("2013-26", "2013-01-01", END)]
R4 = lambda x, n=4: round(float(x), n)


def two(e, per): o = {k: S.perf(e, a, b) for k, a, b in per}; return {k: [R4(q["g"]), R4(q["dd"])] for k, q in o.items()}


def weekly(e, k): w = e.resample("W-FRI").last().ffill(); return w, [int(round(k * v)) for v in np.log(w.values)]


def feel(e, t):
    m = e.resample("ME").last(); mm = m.pct_change().dropna(); y12 = (m / m.shift(12) - 1).dropna(); y = e.resample("YE").last(); y = (y / y.shift(1).fillna(1.) - 1); run = (e < e.cummax()); g = run.groupby((~run).cumsum()).cumsum(); w = int(g.max()); n = t.groupby(t.buy.dt.year).size().reindex(range(1972, 2027)).fillna(0)
    return dict(py=R4(len(t) / 54.98, 0), win=R4((t.net > 0).mean(), 3), avg=R4(t.net.mean()), gain=R4(t.net[t.net > 0].mean()), loss=R4(t.net[t.net <= 0].mean()), worst=R4(t.net.min(), 3), month=R4(mm.min()), y12=R4(y12.min()), lose=int((y < 0).sum()), badyear=[int(y.idxmin().year), R4(y.min())], wait=R4(w / 252, 1), fewest=[int(n.idxmin()), int(n.min())], most=[int(n.idxmax()), int(n.max())], since2013=R4(len(t[t.buy >= "2013"]) / 13.98, 0))


def main():
    R = TG.R; q = TG.q; fund = TG.fund.loc[:END]; acc = {k: R[(v, .002, 0)] for k, v in U.items()}; doc = dict(v=1, asof=END, first="1972-01-07")
    w0, sp = weekly(fund, 1000); doc["n"] = len(sp); doc["us"] = {"sp": sp}; doc["last"] = str(w0.index[-1].date())
    for k in U: w, v = weekly(acc[k][0], 1000); assert (w.index == w0.index).all(); doc["us"][k] = v
    yr = lambda e: (lambda y: (y / y.shift(1).fillna(1.) - 1))(e.resample("YE").last()); doc["years"] = {"y0": 1972, "sp": [R4(v) for v in yr(fund)], **{k: [R4(v) for v in yr(acc[k][0])] for k in U}}
    doc["per"] = {"sp": two(fund, P55), **{k: two(acc[k][0], P55) for k in U}}; doc["feel"] = {**{k: feel(acc[k][0], acc[k][2]) for k in U}}
    s = fund; m = s.resample("ME").last(); y = yr(fund); run = s < s.cummax(); doc["feel"]["sp"] = dict(month=R4(m.pct_change().min()), y12=R4((m / m.shift(12) - 1).min()), lose=int((y < 0).sum()), badyear=[int(y.idxmin().year), R4(y.min())], wait=R4(int(run.groupby((~run).cumsum()).cumsum().max()) / 252, 1))
    # the Saudi side and every mix, day by day, shares set back each January
    sa = {k: q[c].dropna().loc[:END] for k, c in SA.items()}; ix = None; doc["sa"] = {}
    for k, e in sa.items(): e = pd.concat([pd.Series([1.], index=[pd.Timestamp("2012-12-28")]), e.loc["2013":]]) if e.index[0] > pd.Timestamp("2012-12-28") else e; w, v = weekly(e / float(e.loc[:"2012-12-31"].iloc[-1]), 10000); doc["sa"][k] = v; ix = w.index if ix is None else ix; assert (ix == w.index).all(); doc["sa0"] = str(w.index[0].date())
    us = {k: acc[k][0].loc["2012-12-31":] for k in U}; mix = {}
    for a in SA:
        for k in U:
            for h in range(0, 11):
                e = sa[a] if h == 0 else us[k] if h == 10 else T.mix([(1 - h / 10, sa[a]), (h / 10, us[k])]); x = two(e, P13); mix[f"{a}|{k}|{h}"] = [z for p, _, _ in P13 for z in x[p]]
    doc["mix"] = mix; doc["mixp"] = [p[0] for p in P13]; f13 = two(fund, P13); doc["sp13"] = [z for p, _, _ in P13 for z in f13[p]]; t2 = acc["1"][2]; doc["say"] = dict(trades=len(t2), stocks=int(t2.stock.nunique()))
    # hard times: the mix's own worst fall since 2004 with its year, and the deepest fall of the US pot since 1980 with the unluckiest of 40 lists of companies (crash109.py and third109.py with REB=111)
    hard = json.load(open(os.path.join(RS, "r" + TAG, f"crash{TAG}.json"))); assert set(hard["mix"]) == set(mix); doc["hard"] = {k: [v[9], v[12]] for k, v in hard["mix"].items()}; doc["crash"] = {"us": {k: R4(v) for k, v in hard["us"].items()}, "sa": {k: R4(v) for k, v in hard["sa"].items()}}; doc["y1"] = {**{k: v[13:15] for k, v in hard["mix"].items()}, "sp": hard["sp"]}; doc["sp04"] = R4(S.perf(fund, "2004-01-01", END)["dd"])
    doc["same"] = json.load(open(os.path.join(RS, "r" + TAG, f"walkmix{TAG}.json")))      # slider positions where the choice made each January since 2009 from the past only was always this same mix (walkmix109.py)
    # an S&P 500 fund with only part of the money in it (0, 10 ... 100%), set back each January: growth 2013-26 and the worst fall since 2004
    sp_ = [T.mix([(max(z, 1) / 100, fund.loc["2003-12-31":])]) for z in range(0, 101, 10)]; doc["sppart"] = [[0., 0.]] + [[R4(S.perf(e, "2013-01-01", END)["g"]), R4(S.perf(e, "2004-01-01", END)["dd"])] for e in sp_[1:]]
    # the last 60 finished trades with their price path (prices without splits, 45 sessions before the buy to 8 after the sale)
    C, O, X, raw = Q.panel(Q.raw()); D = [str(d.date()) for d in C.index]; pos = {d: i for i, d in enumerate(D)}; names = json.load(open(Q.SYM)); nm = list(C.columns); t = t2[t2.out.notna()].sort_values(["out", "buy"]).tail(60); tr = []; seen = {}
    for r in t.itertuples():
        s_ = r.stock[3:] if r.stock[:3] == "us_" or r.stock[:3] == "us:" else r.stock.split(":")[-1]; s_ = s_ if s_ in nm else r.stock[3:]; j = nm.index(s_); b, x = pos[str(r.buy.date())], pos[str(r.out.date())]; i = b - 1
        e = seen.setdefault(i, None) or RB.evening(C.iloc[:i + 1], X.iloc[:i + 1]); seen[i] = e; a, z = max(0, b - 45), min(len(D), x + 9); c = C.iloc[a:z, j].ffill().values; k = 1 / c[0]
        o1, o2 = float(O.iloc[b, j]), float(O.iloc[x, j]); net = o2 * .998 / (o1 * 1.002) - 1; assert abs(net - r.net) < 2e-3, (s_, r.buy, net, r.net)
        tr.append(dict(s=s_, n=names.get(s_, s_), k=int(r.k), b=D[b], x=D[x], net=R4(r.net), z3=R4(e["z3"][j], 2), S=R4(e["S"][j], 2), up=R4(e["up"][j], 2), w=R4(e["weather"], 2), d0=D[a], bi=b - a, xi=x - a, bp=R4(o1, 2), xp=R4(o2, 2), c=[int(round(1000 * v * k)) for v in c], pb=int(round(1000 * o1 * k)), px=int(round(1000 * o2 * k))))
    if TAG == "111": h = json.load(open(os.path.join(RS, "r111", "human111.json"))); short = {"every order": "all", "orders only after the closes of Mon, Wed, Fri": "mwf", "20 of 100 evenings missed": "eve", "25 of 100 buys missed": "buy", "orders once a week, after Friday's close": "week"}; doc["work"] = dict(none=h["none"], week=h["week"], **{k: {short[n]: v for n, v in q.items() if n in short} for k, q in ((z[:-1], v) for z, v in h["sizes"].items())})          # what a person who does not follow every order gets (human111.py)
    doc["trades"] = tr[::-1]; json.dump(doc, open(OUT, "w"), separators=(",", ":"), allow_nan=False, ensure_ascii=False)
    print(os.path.getsize(OUT), "bytes,", doc["n"], "weeks,", len(mix), "mixes,", len(tr), "trades", tr[0]["x"], "to", tr[-1]["x"], "| won", sum(z["net"] > 0 for z in tr)); print(json.dumps(doc["feel"])); print(json.dumps(doc["per"]["2"])); print(mix["L75|2|5"], mix["A|2|5"], mix["A|1|0"], doc["sp13"])


if __name__ == "__main__": main()
