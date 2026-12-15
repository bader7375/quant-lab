"""Pick score (round 95): a learned indicator of which stretched stock makes the better swing trade.

The user, 2026-12-15: "of course, there is better way to select best trade. i can't just buy the one who crossed. create indicator
by your intelligent help this strategy."

An event is a liquid stock's first close at stretch Z -2.0 or lower, or at -2.5 or lower (one row per stock and day). For every
event the indicator reads 32 numbers known at that close (FEATURES, words in WORDS) and predicts the swing trade it would make:
buy at the next open, sell at the open after the first close with stretch Z at 0 or above, or after 40 sessions, 0.4% round trip.
One model per year, trained only on events whose trade had finished before that year began (walk-forward), so a day's score never
moves afterwards. Research: research/r95. Nothing here changes a signal, a size or the live system."""
import os, numpy as np, pandas as pd

FEATURES = ["z", "z10", "z20", "z60", "zw", "vol", "volr", "resz", "beta", "dd250", "up250", "mom", "ma200", "drop1", "ndown", "lim5", "vsurge", "liq", "clv",
            "low5", "since", "own_avg", "own_n", "ms", "wx", "m5", "m20", "breadth", "nev", "age", "mdd", "mbounce"]
WORDS = {"z": "stretch Z", "z10": "10-session stretch", "z20": "20-session stretch", "z60": "60-session stretch", "zw": "weekly stretch",
         "vol": "volatility", "volr": "volatility rank", "resz": "stock-specific fall", "beta": "beta to the market", "dd250": "fall from its 1-year high",
         "up250": "height above its 1-year low", "mom": "12-month trend", "ma200": "distance from its 200-session average", "drop1": "the day's move",
         "ndown": "down days in the last 10", "lim5": "limit-down days in the last 5", "vsurge": "selling volume against normal", "liq": "liquidity",
         "clv": "where it closed in the day's range", "low5": "bounce off its 5-session low", "since": "days since its last stretched close",
         "own_avg": "its own past rebounds", "own_n": "how many past rebounds it has", "ms": "market momentum", "wx": "market weather",
         "m5": "market move over 5 sessions", "m20": "market move over 20 sessions", "breadth": "share of stocks stretched", "nev": "stretched stocks today",
         "age": "days into the sell-off", "mdd": "market fall from its 1-year high", "mbounce": "market bounce off its 20-session low"}
LINES, CAP, SALE, COST, GATE = (-2.0, -2.5), 40, 0.0, .004, -1.18
TARGETS = ("T1", "T2", "T3")
PARAMS = dict(objective="huber", alpha=0.1, n_estimators=300, learning_rate=0.03, num_leaves=8, min_child_samples=50, colsample_bytree=0.8, subsample=0.8,
              subsample_freq=1, reg_lambda=1.0, random_state=95, deterministic=True, force_row_wise=True, n_jobs=1, verbose=-1)
HERE = os.path.dirname(os.path.abspath(__file__)); MODEL_DIR = os.path.join(HERE, "pick_models")


def first_touch(Z, line):
    a = np.nan_to_num(Z, nan=9.) <= line; b = np.zeros_like(a); b[1:] = a[:-1]; return a & ~b


def tables(B, H, L, VAL):
    """dates x stocks feature tables and per-date market rows for a Book (fable/engine.py), from data up to each close.
    H, L, VAL: the day's high, low and value traded (dates x stocks, the panel's own masks)."""
    idx_, cols = B.dates, B.cols; T, N = B.T, B.N; C = B.C; Cf = C.ffill(); r = B.r
    H = H.reindex(index=idx_, columns=cols); L = L.reindex(index=idx_, columns=cols); V = VAL.reindex(index=idx_, columns=cols)
    sd = r.rolling(60, min_periods=40).std(); zk = lambda k: (r.rolling(k, min_periods=int(.8 * k)).sum() / (sd.shift(k) * np.sqrt(k))).values
    F = {"z": B.ZC.values, "z10": zk(10), "z20": zk(20), "z60": zk(60)}
    zw = B.ZW.reindex(columns=cols).reindex(index=idx_); F["zw"] = zw.shift(1).ffill().values             # the last week that ended before this day
    F["vol"] = B.VOL; F["volr"] = pd.DataFrame(B.VOL).where(B.EL).rank(axis=1, pct=True).values
    m = B.mret; M = pd.DataFrame(np.where(r.notna().values, m.values[:, None], np.nan), index=r.index, columns=r.columns); W = dict(window=120, min_periods=60)
    mr_, mm_ = r.rolling(**W).mean(), M.rolling(**W).mean(); cov = (r * M).rolling(**W).mean() - mr_ * mm_; varm = (M * M).rolling(**W).mean() - mm_ ** 2
    varr = (r * r).rolling(**W).mean() - mr_ ** 2; beta = cov / varm.where(varm > 0); resvol = np.sqrt((varr - beta ** 2 * varm).clip(lower=1e-10))
    res20 = r.rolling(20, min_periods=16).sum() - beta.shift(20) * M.rolling(20, min_periods=16).sum(); F["resz"] = (res20 / (resvol.shift(20) * np.sqrt(20))).values
    F["beta"] = beta.values
    F["dd250"] = (C / C.rolling(250, min_periods=120).max() - 1).values; F["up250"] = (C / C.rolling(250, min_periods=120).min() - 1).values
    F["mom"] = (Cf.shift(20) / Cf.shift(270) - 1).values; F["ma200"] = (C / C.rolling(200, min_periods=150).mean() - 1).values
    mv = C / Cf.shift(1) - 1; F["drop1"] = mv.values; F["ndown"] = (r < 0).astype(float).where(r.notna()).rolling(10, min_periods=5).sum().values
    F["lim5"] = (mv <= -.095).astype(float).where(mv.notna()).rolling(5, min_periods=1).sum().values
    med = V.rolling(60, min_periods=20).median(); F["vsurge"] = np.log((V.rolling(5, min_periods=3).mean() / med).where(med > 0)).values
    F["liq"] = np.log(med.where(med > 0)).values
    rng = (H - L); F["clv"] = ((C - L) / rng.where(rng > 0)).values; F["clv"] = np.where(np.isfinite(F["clv"]), F["clv"], .5)
    F["low5"] = (C / C.rolling(5, min_periods=3).min() - 1).values
    idx = np.exp(m.fillna(0).cumsum()); ms = np.asarray(B.MS, float)
    wx = np.where(~np.isfinite(ms), -1, np.where(ms <= -2.53, 3, np.where(ms <= GATE, 2, np.where(ms <= GATE / 2, 1, 0))))
    inw = np.nan_to_num(ms, nan=9.) <= GATE; age = np.full(T, 999.); last = -9999; start = -9999
    for t in range(T):
        if inw[t]:
            if t - last > 20: start = t
            last = t
        if t - last <= 20 and start >= 0: age[t] = t - start
    Zl = np.where(B.EL, np.nan_to_num(B.ZC.values, nan=9.), 9.)
    MK = {"ms": ms, "wx": wx.astype(float), "m5": (idx / idx.shift(5) - 1).values, "m20": (idx / idx.shift(20) - 1).values,
          "breadth": (Zl <= -2).sum(1) / np.maximum(B.EL.sum(1), 1), "age": age, "mdd": (idx / idx.rolling(250, min_periods=120).max() - 1).values,
          "mbounce": (idx / idx.rolling(20, min_periods=15).min() - 1).values}
    return dict(F=F, MK=MK, idx=idx.values)


def events(B, start=None, end=None):
    """event rows: (t, j) for every liquid stock's first close at -2.0 or lower, or at -2.5 or lower."""
    Z = B.ZC.values; E = (first_touch(Z, LINES[0]) | first_touch(Z, LINES[1])) & B.EL
    t, j = np.where(E); d = B.dates; m = np.ones(len(t), bool)
    if start is not None: m &= d[t] >= pd.Timestamp(start)
    if end is not None: m &= d[t] <= pd.Timestamp(end)
    ev = pd.DataFrame({"t": t[m], "j": j[m]}); ev["date"] = d[ev.t.values]; ev["sym"] = [str(B.cols[k]).split("~")[0] for k in ev.j]; return ev


def outcomes(B, ev, idx):
    """the swing trade of each event: entry at the next open, sale at the open after the first close with stretch Z at 0 or above, or
    after 40 sessions. Columns: d1, xo (exit open index; -1 when not finished inside the data), net (T1), excess (T2), dip (worst
    close below the buy price, 0 or less), quality (T3), held."""
    Z = B.ZC.values; Of, Cf, T = B.Of, B.Cf, B.T; out = []
    for t, j in zip(ev.t.values, ev.j.values):
        d1 = t + 1; xo = -1
        if d1 < T:
            for t2 in range(d1, T):
                if (np.isfinite(Z[t2, j]) and Z[t2, j] >= SALE) or t2 - d1 + 1 >= CAP: xo = t2 + 1; break
        if xo < 0 or xo >= T or not (np.isfinite(Of[d1, j]) and Of[d1, j] > 0): out.append((d1, -1, np.nan, np.nan, np.nan, np.nan, np.nan)); continue
        e = Of[d1, j]; net = Of[xo, j] / e - 1 - COST; dip = min(0.0, float(np.nanmin(Cf[d1:xo, j])) / e - 1); mk = idx[xo - 1] / idx[t] - 1
        out.append((d1, xo, net, (1 + net) / (1 + mk) - 1, dip, net + .5 * dip, xo - d1))
    o = pd.DataFrame(out, columns=["d1", "xo", "T1", "T2", "dip", "T3", "held"], index=ev.index); o["done_date"] = [B.dates[x] if x >= 0 else pd.NaT for x in o.xo.values]
    return o


def history(ev):
    """since (calendar days since the stock's previous event, at most 730; calendar days so that the library and Yahoo events line up)
    and the average result and count of the stock's own earlier events whose trades had finished by this close. ev needs date, sym,
    T1, done_date. One pass in date order: a result becomes known on its sale date."""
    ev = ev.sort_values(["date"]); since = {}; own_avg = {}; own_n = {}; last = {}; pending = {}; known = {}
    for k, s, d, done, x in zip(ev.index, ev.sym.values, ev.date.values, ev.done_date.values, ev.T1.values):
        for (dd, xx) in [p for p in pending.get(s, []) if p[0] <= d]: known.setdefault(s, []).append(xx)
        pending[s] = [p for p in pending.get(s, []) if p[0] > d]
        since[k] = min(730., (d - last[s]) / np.timedelta64(1, "D")) if s in last else 730.; kn = known.get(s, [])
        own_avg[k] = float(np.mean(kn)) if kn else np.nan; own_n[k] = float(len(kn)); last[s] = d
        if not pd.isna(done) and np.isfinite(x): pending.setdefault(s, []).append((done, x))
    return pd.Series(since), pd.Series(own_avg), pd.Series(own_n)


def matrix(TB, ev):
    """the feature matrix (rows = events, columns = FEATURES). ev needs t, j, nev, since, own_avg, own_n."""
    F, MK = TB["F"], TB["MK"]; t, j = ev.t.values, ev.j.values; X = {}
    for f in FEATURES:
        if f in F: X[f] = F[f][t, j]
        elif f in MK: X[f] = MK[f][t]
        else: X[f] = ev[f].values
    return pd.DataFrame(X, index=ev.index)[FEATURES].astype(float)


def fit(X, y):
    import lightgbm as lgb
    m = lgb.LGBMRegressor(**PARAMS); m.fit(X.values, y.values); return m.booster_


def save(booster, target, year, X_train):
    os.makedirs(MODEL_DIR, exist_ok=True); booster.save_model(os.path.join(MODEL_DIR, f"{target}_{year}.txt"))
    q = np.quantile(booster.predict(X_train.values), np.linspace(0, 1, 101)); np.save(os.path.join(MODEL_DIR, f"{target}_{year}_q.npy"), q)


def load(target, year):
    import lightgbm as lgb
    p = os.path.join(MODEL_DIR, f"{target}_{year}.txt")
    if not os.path.exists(p): return None, None
    qp = os.path.join(MODEL_DIR, f"{target}_{year}_q.npy"); return lgb.Booster(model_file=p), (np.load(qp) if os.path.exists(qp) else None)


def score(booster, q, X):
    """-> (predicted result, score 0-100 = its place among the model's own training predictions, top reasons as (feature, contribution))."""
    p = booster.predict(X.values); s = np.interp(p, q, np.linspace(0, 100, 101)) if q is not None else np.full(len(p), np.nan)
    C = booster.predict(X.values, pred_contrib=True)[:, :-1]; why = []
    for row in C:
        o = np.argsort(-np.abs(row))[:3]; why.append([(FEATURES[k], float(row[k])) for k in o])
    return p, s, why


# ---------------------------------------------------------------- Reversal Odds (round 97): volatility and Bollinger readings, reversal outcomes
FEATURES_R = FEATURES + ["bbp", "bbw", "volx", "downup", "atr", "room"]
WORDS.update({"bbp": "Bollinger %B (below 0 = under the lower band)", "bbw": "Bollinger width", "volx": "volatility now against its year",
              "downup": "downside against upside volatility", "atr": "the day's range", "room": "room to normal"})
HORIZONS = (10, 20, 40)


def band_next(C, level, clip=.25):
    """the close at the next bar that gives stretch Z = level (the same formula as research/r27/zbands.py; NaN beyond the clip)."""
    r = np.log(C.where(C > 0)).diff().clip(-clip, clip); sd = r.rolling(60, min_periods=40).std(); A = 0.0; Bc = 0.0
    for k in (10, 20, 60):
        s = sd.shift(k - 1) * np.sqrt(k); A = A + r.rolling(k - 1, min_periods=int(.8 * k) - 1).sum() / s / 3 if k > 1 else A; Bc = Bc + 1 / s / 3
    x = (level - A) / Bc; return (C * np.exp(x)).where(x.abs() <= clip)


def vol_tables(B, H, L):
    """dates x stocks volatility and Bollinger readings, from data up to each close."""
    idx_, cols = B.dates, B.cols; C = B.C; r = B.r; H = H.reindex(index=idx_, columns=cols); L = L.reindex(index=idx_, columns=cols)
    ma = C.rolling(20, min_periods=20).mean(); sd = C.rolling(20, min_periods=20).std(ddof=0)
    F = {"bbp": ((C - (ma - 2 * sd)) / (4 * sd).where(sd > 0)).values, "bbw": (4 * sd / ma).values}
    F["volx"] = (r.rolling(20, min_periods=15).std() / r.rolling(250, min_periods=120).std()).values
    dn = r.where(r < 0, 0.0).pow(2).rolling(60, min_periods=40).mean(); up = r.where(r > 0, 0.0).pow(2).rolling(60, min_periods=40).mean(); F["downup"] = np.sqrt(dn / up.where(up > 0)).values
    F["atr"] = ((H - L) / C).rolling(14, min_periods=10).mean().values
    F["room"] = (band_next(C, SALE) / C - 1).values
    return F


def reversal_outcomes(B, ev):
    """for each event, after a buy at the next open: the session (1-40) of the first close with stretch Z at 0 or above (NaN if none
    within 40), whether it came within 10 / 20 / 40 sessions, the worst close below the buy price until then (0 or less), and the date
    the outcome was known (the reversal close, or the 40th session). Not known (NaN) when the data ends first."""
    Z = B.ZC.values; Of, Cf, T, d = B.Of, B.Cf, B.T, B.dates; out = []
    for t, j in zip(ev.t.values, ev.j.values):
        d1 = t + 1; rev = None; known = None
        if d1 < T and np.isfinite(Of[d1, j]) and Of[d1, j] > 0:
            for t2 in range(d1, min(d1 + 40, T)):
                if np.isfinite(Z[t2, j]) and Z[t2, j] >= SALE: rev = t2 - d1 + 1; known = t2; break
            if rev is None and d1 + 39 <= T - 1: known = d1 + 39
        if known is None: out.append((np.nan, np.nan, np.nan, np.nan, np.nan, pd.NaT)); continue
        e = Of[d1, j]; dip = min(0.0, float(np.nanmin(Cf[d1:known + 1, j])) / e - 1)
        out.append((np.nan if rev is None else float(rev),) + tuple(float(rev is not None and rev <= h) for h in HORIZONS) + (dip, d[known]))
    return pd.DataFrame(out, columns=["rev_day", "R10", "R20", "R40", "dip40", "known_date"], index=ev.index)


def fit_odds(X, y):
    import lightgbm as lgb
    p = dict(PARAMS); p.pop("alpha"); p["objective"] = "binary"; m = lgb.LGBMClassifier(**p); m.fit(X.values, y.values.astype(int)); return m.booster_


def fit_dip(X, y):
    import lightgbm as lgb
    p = dict(PARAMS); p["objective"] = "quantile"; p["alpha"] = 0.5; m = lgb.LGBMRegressor(**p); m.fit(X.values, y.values); return m.booster_
