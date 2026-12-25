"""Round 138: the two dials, the engine of one account, and strategy A (the insurance seller). Plan: PREREG.md.
Prices: Yahoo's daily bars, one file a symbol in <top>/r138/raw (yget.py). Nothing after 2019 is used unless R138_OPEN=1.
python3 fear138.py dials      -> how good the forecast is, how often the dials are on (practice years)
python3 fear138.py design     -> every version of A in the practice years, the choice, the share of the account -> design138.json"""
import os, sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(os.environ["RE_WORK"].rstrip("/")); RAW = f"{TOP}/r138/raw"
OPEN = os.environ.get("R138_OPEN") == "1"; LAST = "2100-01-01" if OPEN else "2019-12-31"
FEE, BILLFEE, CUT = .0095, .25, .25                      # the fund's cost a year; what is taken off the bills, points a year; a held share is set right when it is this far (of the wanted one) away
WN = (5, 21, 63, 126, 252); H = 21
P_A = {"2006-12": ("2006-07-17", "2012-12-31"), "2013-19": ("2013-01-01", "2019-12-31")}; E_A = {"2020-26": ("2020-01-01", "2026-12-31"), "2023-26": ("2023-01-01", "2026-12-31")}


def rd(s, upto=None):
    d = pd.DataFrame(json.load(open(f"{RAW}/{s}.json"))["rows"], columns=["d", "o", "h", "l", "c", "v", "a"]); d["d"] = pd.to_datetime(d.d); d = d.drop_duplicates("d", keep="last").set_index("d").sort_index(); return d[:min(upto or LAST, LAST)]


# ---- the forecast
def facts(c):
    """logs of the mean squared daily move of the last 5 ... 252 sessions, and of the next 21 (the thing to forecast)."""
    r2 = np.log(c).diff() ** 2; X = pd.concat([np.log(r2.rolling(n).mean().clip(lower=1e-8)) for n in WN], axis=1); X.columns = WN; y = np.log(r2.rolling(H).mean().shift(-H).clip(lower=1e-8)); return X, y


def teach(X, y, end):
    """straight line on all evenings whose 21 sessions were over before `end`."""
    n = X.index.searchsorted(pd.Timestamp(end)) - H; ok = (X.notna().all(axis=1) & y.notna()).values[:n]; A = np.column_stack([np.ones(ok.sum()), X.values[:n][ok]]); b, *_ = np.linalg.lstsq(A, y.values[:n][ok], rcond=None); e = y.values[:n][ok] - A @ b; return b, float(e.var()), int(ok.sum())


def forecast(c, first=1960, frozen=None):
    """swing in % a year for the next 21 sessions, every year by the line taught before it. frozen = (b, var): that line for all years."""
    X, y = facts(c); out = pd.Series(np.nan, X.index); L = {}
    for yr in ([None] if frozen else range(max(first, X.index[0].year), X.index[-1].year + 1)):
        b, v, n = frozen + (0,) if frozen else teach(X, y, f"{yr}-01-01"); g = slice(None) if frozen else X.index.year == yr; out[g] = 100 * np.sqrt(252 * np.exp(b[0] + X[g].values @ b[1:] + v / 2)); L[yr] = (b, v)
    return out, L


def dials(upto=None):
    c = rd("_GSPC", upto).c["1950-01-01":]; f, L = forecast(c); D = pd.DataFrame(dict(sp=c, f=f)); D["vix"] = rd("_VIX", upto).c.reindex(c.index); D["v3"] = rd("_VIX3M", upto).c.reindex(c.index); D["price"] = D.vix / D.f; D["time"] = D.vix / D.v3
    past = f.dropna(); D["m"] = past.expanding(min_periods=250).median().shift(1); D["p80"] = past.expanding(min_periods=250).quantile(.8).shift(1); D["mid"] = D.vix.dropna().expanding(min_periods=250).median().shift(1).reindex(D.index); return D


def two_lines(tm, vm, idx, lo, hi, leave=.85):
    """in when the time dial is below `lo` (and the VIX above its middle), out when it is above `hi` (or the VIX below `leave` times its middle); in between nothing is changed."""
    k = np.zeros(len(tm)); on = False
    for i in range(len(tm)):
        if np.isnan(tm[i]): on = False
        elif on and (tm[i] >= hi or vm is not None and vm[i] < leave): on = False
        elif not on and tm[i] < lo and (vm is None or vm[i] > 1): on = True
        k[i] = on
    return pd.Series(k, idx)


def wish(D, version, lp=1., lt=1., lm=1., two=None):
    """the wanted share of the fund on every evening (1 = the full share); A6 returns minus for the opposite fund. lp, lt, lm = the lines of the price dial, the time dial and (times the middle) of the VIX."""
    p, t = D.price > lp, D.time < lt; k = pd.Series({"A0": 1., "A1": 0, "A2": 0}.get(version, 0), D.index, dtype=float)
    if version == "A1": k = t.astype(float)
    if version == "A2": k = p.astype(float)
    if version in ("A3", "A4", "A5", "A6"): k = (p & t).astype(float)
    if version == "A4": k = k * (D.m / D.f).clip(upper=1)
    if version == "A5": k = k * ((D.price - 1) / .25).clip(0, 1)
    if version == "A6": k = k - (~p & ~t).astype(float)
    dear = D.vix > lm * D.mid
    if version == "A7": k = (t & dear).astype(float)
    if version == "A8": k = t.astype(float) * np.where(dear, 1., .5)
    if version in ("A9", "A10"): k = two_lines(D.time.values, (D.vix / D.mid / lm).values if version == "A10" else None, D.index, *(two or (.95, 1.)))
    return k.where(D.price.notna() & (D.time.notna() | (version in ("A0", "A2"))), 0.)


# ---- the prices of the insurance seller
def bills(idx):
    b = rd("_IRX").c.reindex(idx, method="ffill").shift(1); days = pd.Series(idx, idx).diff().dt.days; return ((b - BILLFEE).clip(lower=0) / 100 * days / 365).fillna(0)      # the rate of the evening before, for the days up to this close


def short_index(idx):
    """daily gain of the fund by the index of being short fear futures; with what really hit such funds on 5 and 6 February 2018."""
    s = rd("_SHORTVOL").c.reindex(idx).ffill(); r = s.pct_change(); r[pd.Timestamp("2018-02-05")] = -.961; r[pd.Timestamp("2018-02-06")] = .338; return r


# ---- one account: a share of it in something, the rest in bills
def account(k, gain, cash, cost=.004, idle=True, band=CUT, opposite=None):
    """close to close. k = wanted share decided on evening t, held from the close of t+1 on (so it earns from t+2). gain, opposite = daily gains of the two funds. -> daily gain of the account, held share, number of trades"""
    k = k.fillna(0).values; g = gain.fillna(0).values; o = None if opposite is None else opposite.fillna(0).values; i = cash.fillna(0).values if idle else np.zeros(len(k)); n = len(k); R = np.zeros(n); held = np.zeros(n); x = 0.; tr = 0; turn = 0.
    for t in range(n):
        q = g[t] if x >= 0 or o is None else o[t]; a = abs(x); d = a * q + (1 - a) * i[t]; R[t] = d; x = np.sign(x) * a * (1 + q) / (1 + d) if a else 0.
        w = k[t - 1] if t else 0.
        if w == 0 and x != 0 or w != 0 and (x == 0 or np.sign(w) != np.sign(x) or abs(w - x) >= band * abs(w)): c = abs(w - x) * cost / 2; R[t] = (1 + R[t]) * (1 - c) - 1; turn += abs(w - x); tr += (x == 0) != (w == 0); x = w
        held[t] = x
    return pd.Series(R, gain.index), pd.Series(held, gain.index), tr, turn


def nw(x, lags=10):
    x = np.asarray(x, float); n = len(x); e = x - x.mean(); s = (e @ e) / n
    for l in range(1, lags + 1): s += 2 * (1 - l / (lags + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / np.sqrt(s / n)) if s > 0 else 0.


def judge(R, cash, a, b):
    """growth a year, worst fall, growth above bills, t of the daily gain above bills, worst evening."""
    r, i = R[a:b], cash.reindex(R.index).fillna(0)[a:b]; y = len(r) / 252; g = (1 + r).prod() ** (1 / y) - 1; gb = (1 + i).prod() ** (1 / y) - 1; e = np.r_[1., (1 + r).cumprod().values]; dd = float((1 - e / np.maximum.accumulate(e)).max())
    return dict(growth=round(100 * g, 2), fall=round(100 * dd, 1), above=round(100 * (g - gb), 2), t=round(nw((r - i).values), 1), night=round(100 * float(r.min()), 1), ratio=round((g - gb) / max(dd, 1e-9), 2))


VERS = ("A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "A9", "A10"); SIMPLE = ("A1", "A2", "A9", "A7", "A10", "A3", "A8", "A5", "A4", "A6")      # A7 and A8 came with Addition 1, A9 and A10 with Addition 2


def stage(name):
    D = dials()
    if name == "dials":
        X, y = facts(D.sp); act = 100 * np.sqrt(252 * np.exp(y)); z = pd.DataFrame(dict(f=D.f, a=act, s20=100 * np.sqrt(252 * np.exp(X[21])))).dropna()
        for a, b in (("1960", "1989"), ("1990", "2012"), ("2013", "2019")): w = z[a:b]; print(f"{a}-{b}: link of the logs, forecast with what came {np.log(w.f).corr(np.log(w.a)):.2f}, last month with what came {np.log(w.s20).corr(np.log(w.a)):.2f}; middle forecast {w.f.median():.1f}, middle that came {w.a.median():.1f}; mean square forecast {np.sqrt((w.f ** 2).mean()):.1f}, came {np.sqrt((w.a ** 2).mean()):.1f}")
        for n, (a, b) in P_A.items(): w = D[a:b]; print(n, len(w), "evenings; price dial above 1:", round(100 * (w.price > 1).mean()), "of 100; time dial below 1:", round(100 * (w.time < 1).mean()), "; both:", round(100 * ((w.price > 1) & (w.time < 1)).mean()), "; middle price dial", round(w.price.median(), 2), "| VIX above what came:", round(100 * (w.vix > act.reindex(w.index)).mean()), "of 100")
        print(D["2018-01-30":"2018-02-09"][["vix", "v3", "f", "price", "time"]].round(2)); return
    a0, b0 = P_A["2006-12"][0], P_A["2013-19"][1]; idx = D[a0:b0].index; cash = bills(idx); si = short_index(idx); half = .5 * si + .5 * cash - FEE / 252; opp = -.5 * si + .5 * cash - FEE / 252; O = {"full": {}, "share": {}}
    for v in VERS:
        R, held, tr, turn = account(wish(D, v).reindex(idx), half, cash, opposite=opp); J = {n: judge(R, cash, *w) for n, w in P_A.items()}; J["score"] = round(min(J[n]["ratio"] for n in P_A), 2); J["trades a year"] = round(tr / 2 / (len(idx) / 252), 1); J["in"] = round(100 * float((held != 0).mean())); O["full"][v] = J
        print(v, "| " + " | ".join(f"{n}: {J[n]['growth']:+.1f} / {J[n]['fall']:.1f}, above bills {J[n]['above']:+.1f} (t {J[n]['t']}), ratio {J[n]['ratio']}, worst evening {J[n]['night']}" for n in P_A), f"| score {J['score']}, {J['trades a year']} round trips a year, in {J['in']} of 100")
    print("\nfor information, with 10% of the account:")
    for v in VERS:
        R, held, tr, turn = account(.1 * wish(D, v).reindex(idx), half, cash, opposite=opp); J = {n: judge(R, cash, *w) for n, w in P_A.items()}; O.setdefault("tenth", {})[v] = J; print(" ", v, "| " + " | ".join(f"{n}: above bills {J[n]['above']:+.2f} (t {J[n]['t']}), worst fall {J[n]['fall']}, ratio {J[n]['ratio']}, worst evening {J[n]['night']}" for n in P_A))
    best = max(O["full"][v]["score"] for v in SIMPLE); pick = next(v for v in SIMPLE if O["full"][v]["score"] >= .9 * best); O["pick"] = pick; print("chosen:", pick, "| better than A0:", O["full"][pick]["score"] > O["full"]["A0"]["score"])
    for s in (.10, .15, .20, .25):
        R, *_ = account(s * wish(D, pick).reindex(idx), half, cash, opposite=opp); J = judge(R, cash, a0, b0) | {n: judge(R, cash, *w) for n, w in P_A.items()}; O["share"][str(s)] = J; print(f"share {s:.0%}: 2006-19 {J['growth']:+.2f} a year, worst fall {J['fall']}, above bills {J['above']:+.2f} (t {J['t']}), worst evening {J['night']} | " + " | ".join(f"{n} {J[n]['growth']:+.1f} / {J[n]['fall']}" for n in P_A))
    ok = [s for s in (.10, .15, .20, .25) if s * .5 <= .10 and O["share"][str(s)]["fall"] <= 10]; O["w"] = max(ok) if ok else None; print("share of the account:", O["w"]); json.dump(O, open(f"{HERE}/design138.json", "w"), indent=1)


if __name__ == "__main__": stage(sys.argv[1])
