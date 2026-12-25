"""Prices with every payout counted exactly once.  Written on 25 December 2026 after two data errors were found in Yahoo's files (rounds 121, 122, 128 and 129 use it since then):
Kuwait's 'dividends included' prices hold each payout 1000 times too small, and Dubai's hold some payouts one row away from their date, so that putting the 'missing' ones in again counted them twice.
Here the prices are built from the plain closing prices and the list of payouts alone; Yahoo's own 'dividends included' prices are not used."""
import os, numpy as np, pandas as pd


def listed(f, end="2099-01-01"):
    if not os.path.exists(f): return pd.DataFrame(dict(date=pd.DatetimeIndex([]), value=np.array([], float)))
    v = pd.read_csv(f, parse_dates=["date"]); v = v[(v["type"] == "div") & (v.date <= end)].copy(); v["value"] = pd.to_numeric(v["value"]); return v[v.value > 0][["date", "value"]].sort_values("date").reset_index(drop=True)


def once(raw, v):
    """raw: the days of one share (index = date, column close, in one unit); v: its payouts (date, value).  A payout belongs to the first day at or after its date.
    Errors of the list that are left out: (1) the same amount twice within 60 days: only the one with the larger price fall that day stays; (2) a payout below 0.1% or above 30% of the price; (3) a payout of 10% or more whose price fell by less than half of it that day.
    All three leave out payouts that would look like easy gains, never like losses.   Returns the factor of every day (1 on the last), the payouts kept [(row, value, share of the price)] and the counts (listed, kept, twice, impossible)."""
    c = raw.close.values.astype(float); ix = raw.index; P = []; n = [0, 0, 0, 0]
    for x, q in zip(v.date, v.value):
        i = int(ix.searchsorted(x))
        if i < 5 or i >= len(c) or (ix[i] - x).days > 10: continue
        n[0] += 1; P.append(dict(i=i, x=x, q=float(q), y=q / c[i - 1], fall=1 - c[i] / c[i - 1], ok=True))
    for a in range(len(P)):
        for b in range(a + 1, len(P)):
            p, r = P[a], P[b]
            if p["ok"] and r["ok"] and (r["x"] - p["x"]).days <= 60 and abs(p["q"] / r["q"] - 1) < 1e-6: (p if p["fall"] < r["fall"] or (p["i"] == r["i"]) else r)["ok"] = False; n[2] += 1
    lf = np.zeros(len(c))
    for p in P:
        if not p["ok"]: continue
        if not .001 <= p["y"] <= .3 or (p["y"] >= .1 and p["fall"] < .5 * p["y"]): p["ok"] = False; n[3] += 1; continue
        lf[:p["i"]] += np.log(1 - p["y"]); n[1] += 1
    return np.exp(lf), [(p["i"], p["q"], p["y"]) for p in P if p["ok"]], n


if __name__ == "__main__":                                                                # a made-up share: 100 days at 10, one payout of 0.5 listed twice, one impossible one
    ix = pd.bdate_range("2020-01-01", periods=100); c = np.full(100, 10.); c[50:] = 9.5; raw = pd.DataFrame(dict(close=c), ix); v = pd.DataFrame(dict(date=[ix[30], ix[50], ix[80]], value=[.5, .5, 2.]))
    f, k, n = once(raw, v); assert [q[0] for q in k] == [50] and n == [3, 1, 1, 1] and abs(f[0] - .95) < 1e-12 and f[-1] == 1 and abs((c * f)[49] - (c * f)[50]) < 1e-12; print("payouts121: made-up share as expected")
