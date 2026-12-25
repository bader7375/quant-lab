"""Round 137, looked at AFTER the exam, for understanding only: nothing here was a line of the plan and nothing may be chosen from it.
R131_OPEN=1 python3 after137.py      -> after137.json
1 how much money one contract needs (the floor price times 100) and what account the tested list would have needed
2 how much of the result was the direction of the shares: the same contracts with the direction taken out (|delta| shares sold short beside each put, |delta| shares owned beside each call, from the sale to the end)
3 rounds in which the S&P 500 rose or fell from the sale to the end
4 rounds by the fear index on the evening of the sale
5 a hundred sold contracts, sorted from the best to the worst (each figure the mean of a hundredth of them): how many small gains does one big loss eat?
6 what the buyer's price knew: contracts in groups of pay against my fair pay, promised to break against broken, with and without the crash of February and March 2020
7 the middle pay against fair pay of a list, on a usual evening and on the evening of the worst list"""
import os, sys, json, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import partb137 as B, chain137 as Q
WIN = {"2020-26": (2020, 2026), "2023-26": (2023, 2026)}


def delta(S, k, v, days, put):
    """size of the option's move for one dollar of the share (option formula, no interest)"""
    from scipy.special import ndtr
    v = np.maximum(v * np.sqrt(np.maximum(days, .5) / 365), 1e-6); d = np.log(S / k) / v + v / 2; return np.where(put, ndtr(d) - 1, ndtr(d))


def main():
    d = pickle.load(open(f"{B.OUT}/cases.pkl", "rb"))["d"]; d = d[(d.set == "main") & (d.yr >= 2020) & d.b1.notna()].copy(); C = f"{Q.TOP}/r136/cboe"; ix = lambda n: pd.Series(dict((pd.Timestamp(a), b) for a, b in json.load(open(f"{C}/{n}.json")))).dropna().sort_index(); sp, vx = ix("_SP500TR"), ix("_VIX"); O = {}
    dd = (pd.to_datetime(d.exp1) - pd.to_datetime(d.d1)).dt.days; d["dl"] = delta(d.S1.values, d.k1.values, d.iv1.values, dd.values, d.put.values); base = np.where(d.put, d.k1, d.S); d["r"] = B.res(d); end1 = np.where(d.put, np.where(d.pay1 > 0, d.k1 - d.pay1, np.nan), np.where(d.pay1 > 0, d.k1 + d.pay1, np.nan)); px = pickle.load(open(f"{B.OUT}/px.pkl", "rb"))["px"]; P = px.ffill()
    e1 = np.array([P[n].values[int(T)] / P[n].values[int(t)] * S for n, t, T, S in zip(d.name, d.t, d["T1"], d.S)]); e1 = np.where(np.isfinite(end1), end1, e1); d["move"] = (e1 - d.S1) / base; d["hedged"] = d.r + d.dl * d.move      # a sold option moves by minus delta x move: adding it back takes the direction out
    d["sp"] = sp.reindex(pd.to_datetime(d.exp1), method="ffill").values / sp.reindex(pd.to_datetime(d.d1), method="ffill").values - 1; d["vix"] = vx.reindex(pd.to_datetime(d.d1), method="ffill").values
    for side, put in (("puts", True), ("calls", False)):
        e = d[d.put == put]; c = B.pick(e); o = O[side] = {}
        for w, (a, b) in WIN.items():
            x, y = c[(c.yr >= a) & (c.yr <= b)], e[(e.yr >= a) & (e.yr <= b) & e.quote]; f = lambda z, k: [round(100 * float(z.groupby("day")[k].mean().mean()), 3), B.tval(z.groupby("day")[k].mean())]; g = x.groupby("day"); up = g.sp.mean() > 0; m = g.r.mean()
            o[w] = dict(one_contract=[round(100 * float(q)) for q in x.k1.quantile([.25, .5, .75])], list_of_20=round(100 * float(x.k1.groupby(x.day).sum().median())), result=f(x, "r"), hedged=f(x, "hedged"), all_result=f(y, "r"), all_hedged=f(y, "hedged"), market_up=[int(up.sum()), round(100 * float(m[up].mean()), 2)], market_down=[int((~up).sum()), round(100 * float(m[~up].mean()), 2)], by_fear=[[lo, hi if hi < 99 else None, int(q.sum()), round(100 * float(m[q].mean()), 2)] for lo, hi in ((0, 15), (15, 20), (20, 30), (30, 999)) for q in [(g.vix.mean() >= lo) & (g.vix.mean() < hi)] if q.sum()], delta=round(float(x.dl.abs().mean()), 3))
            r = np.sort(x.r.values)[::-1]; o[w].update(sorted100=[round(100 * float(q.mean()), 2) for q in np.array_split(r, 100)], gained=[round(100 * float((r > 0).mean()), 1), round(100 * float(r[r > 0].mean()), 2)], lost=[round(100 * float((r <= 0).mean()), 1), round(100 * float(r[r <= 0].mean()), 2)], worst=[[q.day, q.name, round(100 * float(q.r), 1)] for q in x.rename(columns={"name": "nm"}).assign(name=lambda v: v.nm).sort_values("r").head(5)[["day", "name", "r"]].itertuples(index=False)])
        q = e[e.ok]; q = q.assign(g=pd.cut(q.ratio, [0, .8, 1., 1.25, 1.6, 99], labels=False, right=False), hit=(q.pay1 > 0)); crash = q.day.between("2020-02-01", "2020-03-31")
        o["knew"] = {nm: [[int(len(v)), round(100 * float(v.q.mean()), 1), round(100 * float(v.hit.mean()), 1), round(100 * float(v.r.mean()), 2)] for _, v in x.groupby("g")] for nm, x in (("2020-26", q), ("without the crash", q[~crash]), ("2021-22", q[q.yr.isin([2021, 2022])]), ("2023-26", q[q.yr >= 2023]))}
        z = [(v.hit[v.g >= 3].mean() - v.q[v.g >= 3].mean()) - (v.hit[v.g < 3].mean() - v.q[v.g < 3].mean()) for _, v in q[~crash].groupby("day") if (v.g >= 3).any() and (v.g < 3).any()]; o["knew more"] = [round(100 * float(np.mean(z)), 2), B.tval(z), len(z)]      # evenings apart from the crash: broke more often than promised, dearer than 1.25 against cheaper
        md = c.groupby("day").ratio.median(); bad = c.assign(r_=c.r).groupby("day").r_.sum().idxmin(); o["paid against fair"] = dict(usual=round(float(md.median()), 2), worst_day=bad, worst=round(float(md[bad]), 2))
        print(side, json.dumps(o))
    json.dump(O, open(os.path.join(HERE, "after137.json"), "w"), indent=0)


if __name__ == "__main__": main()
