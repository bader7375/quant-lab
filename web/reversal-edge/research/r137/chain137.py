"""Round 137, part B, step 1: the downloaded option quotes and raw share prices, put in order. No result is worked out here.
Source: DoltHub, post-no-preference/options (option_chain) and post-no-preference/stocks (ohlcv, split, dividend), licence CC BY-SA 4.0, taken with the site's own table download on 25 December 2026.
python3 chain137.py days       -> days.json: to which session of New York the quotes of each stamp belong (found from the quotes themselves: a call minus a put at the same strike gives the share price)"""
import os, sys, json, gzip, glob, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, p)) for p in ("../r131", "../r136")]
TOP = os.path.dirname(os.environ["RE_WORK"].rstrip("/")); DOLT = f"{TOP}/r137/dolt"; STO = f"{TOP}/r137/stocks"; OUT = f"{TOP}/r137"
NAMES = ["date", "sym", "exp", "k", "cp", "bid", "ask", "vol", "delta"]
stamps = lambda: sorted(os.path.basename(f)[:10] for f in glob.glob(f"{DOLT}/*.csv.gz"))


def quotes(stamp):
    """all contracts of one stamp that end within 75 days."""
    d = pd.read_csv(f"{DOLT}/{stamp}.csv.gz", header=None, names=NAMES, dtype={"date": str, "sym": str, "exp": str, "cp": str}, na_values=[""], keep_default_na=False); d["put"] = d.cp.str[0].eq("P"); return d.drop(columns=["date", "cp"])


def raw():
    """raw closes (as traded that day): sessions x symbols, from the same author's table. Kept as a file."""
    f = f"{OUT}/raw.pkl"
    if os.path.exists(f):
        R = pd.read_pickle(f); c = R["close"]; dup = ((c == c.shift(1)).sum(1) > .8 * c.notna().sum(1)).values; return {k: v[~dup] for k, v in R.items()}      # a day copied from the day before (17 February 2020, a holiday) is no session
    d = pd.read_csv(f"{STO}/ohlcv.csv.gz", dtype={"act_symbol": str}, keep_default_na=False, na_values=[""], parse_dates=["date"]); R = {k: d.pivot_table(index="date", columns="act_symbol", values=k, aggfunc="last").astype("float32" if k != "volume" else "float64") for k in ("open", "high", "low", "close", "volume")}; pd.to_pickle(R, f); return R


def implied(d, day):
    """per share the price that calls and puts together point to: the strike nearest the money (smallest gap between call and put), the end date nearest 30 days."""
    e = (pd.to_datetime(d.exp) - pd.Timestamp(day)).dt.days; d = d[(e >= 7) & (e <= 75) & (d.bid > 0) & (d.ask >= d.bid)]; m = (d.bid + d.ask) / 2; e = e[d.index]; c, p = (pd.DataFrame(dict(sym=d.sym, exp=d.exp, k=d.k, e=e, m=m))[d.put == q] for q in (False, True)); j = c.merge(p[["sym", "exp", "k", "m"]], on=["sym", "exp", "k"], suffixes=("c", "p")); j["gap"] = (j.mc - j.mp).abs() / j.k; j["far"] = (j.e - 30).abs(); j = j.sort_values(["sym", "far", "gap"]).drop_duplicates("sym"); return pd.Series((j.k + j.mc - j.mp).values, j.sym.values)


def day_of(a):
    stamp, C = a; q = quotes(stamp); s = implied(q, stamp); i = C.index.searchsorted(pd.Timestamp(stamp), side="right") - 1; O = []
    for k in range(3):
        c = C.iloc[i - k].reindex(s.index); r = np.abs(np.log(s / c)); O.append((str(C.index[i - k])[:10], round(float(r.median()), 5), int(r.notna().sum()), round(float((r < .01).mean()), 3)))
    return stamp, O


def days():
    from concurrent.futures import ProcessPoolExecutor
    t0 = time.time(); C = raw()["close"]; S = [s for s in stamps() if pd.Timestamp(s) <= C.index[-1] + pd.Timedelta(days=4)]
    with ProcessPoolExecutor(4) as ex: R = dict(ex.map(day_of, [(s, C.loc[pd.Timestamp(s) - pd.Timedelta(days=12):s]) for s in S], chunksize=8))
    O = {}
    for s, o in R.items(): b = min(o, key=lambda x: x[1]); O[s] = dict(day=b[0], err=b[1], n=b[2], near=b[3], others=[x for x in o if x is not b])
    json.dump(O, open(f"{OUT}/days.json", "w"), indent=0); back = pd.Series([int(np.busday_count(v["day"], s)) for s, v in O.items()]); print(len(O), "stamps; the quotes are from the session", back.value_counts().to_dict(), "working days before the stamp; middle error", round(float(np.median([v["err"] for v in O.values()])), 4), "worst", max((v["err"], s) for s, v in O.items()), f"| {time.time()-t0:.0f} s")


if __name__ == "__main__": dict(days=days, raw=raw)[sys.argv[1]]()
