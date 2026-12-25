"""Round 136, step 2: the five versions, taught again every January on earlier years only.
python3 learn136.py L LR A [M] [AM] [AV] [SH]     -> <root>/r136/<design|open>/sig_<version>.npz: the expected swing of one day until the date (ln), for 5, 10, 21, 42 sessions, every row, made by a formula that had not seen that year
AV = A plus the VIX (information only). SH = A taught with shuffled results (must be worth nothing)."""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import facts136 as F
ROOT, HZ = F.ROOT, F.HZ; GAP = 45; FIRST = 2007; PULL = 3.; E = np.arange(-40, 41); NODES = np.log([.012, .022, .040]); BINS = np.arange(-15, 15.0001, .05); NB = len(BINS) - 1; LOW = .0005
OWN, LIST = [f"q{k}" for k in F.WIN], [f"m{k}" for k in F.WIN]; TEN = ["S", "absS", "dd", "price", "money", "jump", "night", "i21", "i63", "z3"]


class Data:
    def __init__(s, d=None):
        d = d or ROOT; z = np.load(f"{d}/rows.npz"); s.z = {k: z[k] for k in z.files if k not in ("X", "names")}; s.names = [str(x) for x in z["names"]]; s.X = z["X"]; s.dates = pd.DatetimeIndex(s.z["dates"]); s.ti = s.z["ti"]; s.year = s.dates.year.values[s.ti]; s.busy = s.z["busy"] <= 200
        r = np.load(f"{d}/reports.npz"); s.err, s.worth = r["err"], r["worth"]; s.first = {y: int(np.searchsorted(s.dates.values, np.datetime64(f"{y}-01-01"))) for y in range(2005, 2029)}
    def col(s, k): return s.X[:, s.names.index(k)]
    def before(s, y): return s.ti <= s.first[y] - GAP


def calendar_table(D, y):
    """how far the reports of earlier years came from the expected session: P(error <= e), e = -40 .. 40 sessions; and what two report sessions are worth in normal days."""
    lim = D.first[y] - 1; e = D.err[D.err[:, 0] < lim, 1]; e = np.clip(e, E[0], E[-1]); G = np.cumsum(np.bincount(e - E[0], minlength=len(E))) / max(len(e), 1); w = D.worth[D.worth[:, 0] < lim, 1]; return G, float(w.mean())


def inside(G, u, h):
    """chance that the next report falls within h sessions, when it is expected in u sessions (u < 0: late) and has not come yet."""
    g = lambda x: np.where(x < E[0], 0., np.interp(np.clip(x, E[0], E[-1]), E, G)); a = g(-u); return np.where(np.isfinite(u), np.clip((g(h - u) - a) / np.maximum(1 - a, .02), 0, 1), 0.)


def load_of(D, G, m, h):
    """the reports inside the time as a factor of the swing: ln of the root of (h + chance x (worth - 2)) / h."""
    u = D.col("u").astype("float64"); p = inside(G, u, h); w = (D.col("e4") + PULL * m) / (D.col("n4") + PULL); return .5 * np.log1p(p * np.maximum(w - 2, 0) / h), p


def matrix(D, ver, RL, vix=None):
    own, lst = ([f"p{k}" for k in F.WIN], [f"mp{k}" for k in F.WIN]) if ver == "L" else (OWN, LIST); c = [D.col(k) for k in own]; base = np.where(np.isfinite(c[3]), c[3], c[4]); base = np.where(np.isfinite(base), base, np.nanmedian(base)); c = [np.where(np.isfinite(x), x, base) for x in c] + [np.nan_to_num(D.col(k), nan=-4.) for k in lst]
    if ver != "L": c += [RL, 1. - D.col("known")]
    if ver not in ("L", "LR"): c += [np.nan_to_num(D.col(k), nan=(-4.6 if k[0] == "i" else 0.)) for k in TEN]
    if vix is not None: c += [vix]
    return np.column_stack(c + [np.ones(len(base))]).astype("float64")


def line(A, y):
    g = np.isfinite(y); A, y = A[g], y[g]; X = A.T @ A; d = np.diag(X); X[np.diag_indices_from(X)] += 1e-6 * d + (d == 0); return np.linalg.solve(X, A.T @ y)


def trees(A, y, B, seed):
    import lightgbm as lgb
    g = np.isfinite(y); d = lgb.Dataset(A[g].astype("float32"), y[g]); m = lgb.train(dict(objective="l2", num_leaves=31, learning_rate=.03, feature_fraction=.5, bagging_fraction=.5, bagging_freq=1, min_data_in_leaf=1000, num_threads=4, verbosity=-1, seed=seed), d, 400); return m.predict(B.astype("float32"), num_threads=4)


def teach(ver, D, years, keep=None):
    t0 = time.time(); out = np.full((len(D.ti), len(HZ)), np.nan, "float32"); vix = None; rng = np.random.default_rng(1360)
    if ver == "AV": v = json.load(open(f"{F.P.TOP}/r136/cboe/_VIX.json")); v = pd.Series([x[1] for x in v], pd.to_datetime([x[0] for x in v])).reindex(D.dates).ffill(); vix = np.log(v.values)[D.ti]
    for y in years:
        tr = D.before(y); te = D.year == y; G, m = calendar_table(D, y)
        for q, h in enumerate(HZ):
            RL, _ = load_of(D, G, m, h); A = matrix(D, "A" if ver in ("M", "AV", "SH") else ver, RL, vix); Y = D.z[f"y{h}"].astype("float64")
            if ver == "M": g = tr & ((D.ti - D.ti.min()) % 10 == 0); out[te, q] = trees(A[g, :-1], Y[g], A[te, :-1], y * 10 + q); continue
            t = Y[tr]; b = line(A[tr], rng.permutation(t) if ver == "SH" else t); out[te, q] = A[te] @ b
            if keep is not None: keep[(y, h)] = b
        print(ver, y, f"{tr.sum()} rows, {time.time()-t0:.0f} s", flush=True)
    return out


def hats(s):
    """weights of the three swing levels (calm, middle, wild) for the expected swing of a day, ln."""
    x = np.clip(s, NODES[0], NODES[2]); a = np.clip((NODES[1] - x) / (NODES[1] - NODES[0]), 0, 1); c = np.clip((x - NODES[1]) / (NODES[2] - NODES[1]), 0, 1); return np.stack([a, 1 - a - c, c])


def tail(D, sig, y, h, R=None, G=None):
    """the tail table before year y: 2 (without, with a report) x 3 (calm, middle, wild) x bins, share of cases below each bin edge; from forecasts of years the formula had not seen."""
    q = HZ.index(h); s = sig[:, q].astype("float64"); r = D.z[f"R{h}"] if R is None else R; g = D.before(y) & np.isfinite(s) & np.isfinite(r) & (r > -1); G = calendar_table(D, y)[0] if G is None else G; p = inside(G, D.col("u").astype("float64")[g], h); z = np.log1p(r[g].astype("float64")) / (np.exp(s[g]) * np.sqrt(h)); b = np.clip(((z - BINS[0]) / .05).astype(int), 0, NB - 1); H = hats(s[g]); T = np.empty((2, 3, NB + 1)); every = np.bincount(b, minlength=NB)
    for i, w in enumerate((1 - p, p)):
        for j in range(3): c = np.bincount(b, w * H[j], NB); c = c if c.sum() >= 500 else every; T[i, j] = np.r_[0, np.cumsum(c)] / c.sum()      # a group with almost no cases takes the table of all
    return T


def below(T, z, p, s):
    """the chance to end below z expected swings."""
    x = np.clip((z - BINS[0]) / .05, 0, NB - 1e-9); i = x.astype(int); f = x - i; H = hats(s); o = 0.
    for a, w in enumerate((1 - p, p)):
        for j in range(3): o = o + w * H[j] * (T[a, j][i] * (1 - f) + T[a, j][i + 1] * f)
    return o


def chances(D, sig, years, cells, base=None, R=None):
    """(row x cell) chance that the level is broken. cells: (h, x, side 'd' or 'u')."""
    P_ = np.full((len(D.ti), len(cells)), np.nan, "float32")
    for y in years:
        te = np.flatnonzero(D.year == y); G, m = calendar_table(D, y)
        for h in HZ:
            C = [(k, c) for k, c in enumerate(cells) if c[0] == h]
            if not C: continue
            s = sig[te, HZ.index(h)].astype("float64"); T = tail(D, sig, y, h, None if R is None else R[h], G); p = inside(G, D.col("u").astype("float64")[te], h); w = np.exp(s) * np.sqrt(h)
            for k, (_, x, side) in C: b = below(T, np.log(1 - x if side == "d" else 1 + x) / w, p, s); P_[te, k] = b if side == "d" else 1 - b
    return np.clip(P_, LOW, 1 - LOW)


CELLS = [(h, x, s) for h in HZ for x in F.XS for s in "du"]


def broke(D, cells):
    O = np.full((len(D.ti), len(cells)), np.nan, "float32")
    for k, (h, x, s) in enumerate(cells): r = D.z[f"R{h}"]; O[:, k] = np.where(np.isfinite(r), (r < -x) if s == "d" else (r > x), np.nan)
    return O


def yardsticks(D, years, cells):
    """B: 60 closes and the bell curve. H: the share's own last 500 windows with 20 average cases. base: the long-term average of the busy list."""
    from scipy.special import ndtr
    n = len(D.ti); B, H, Z = (np.full((n, len(cells)), np.nan, "float32") for _ in range(3)); sd = np.exp(D.col("sd60").astype("float64")); Y = broke(D, cells)
    for k, (h, x, s) in enumerate(cells):
        a = ndtr(np.log(1 - x) / (sd * np.sqrt(h))) if s == "d" else ndtr(-np.log(1 + x) / (sd * np.sqrt(h))); B[:, k] = np.where(np.isfinite(a), a, .1); nm = f"h{s}{h}_{int(round(100*x))}"
        for y in years:
            tr = D.before(y) & D.busy; te = D.year == y; b = np.nanmean(Y[tr, k]); Z[te, k] = b
            if nm in D.names: H[te, k] = (D.col(nm)[te] + 20 * b) / (D.col(f"hn{h}")[te] + 20)
    return [np.clip(q, LOW, 1 - LOW) for q in (B, H, Z)], Y


def main(V):
    D = Data(); last = int(D.year.max()); years = range(FIRST, last + 1)
    for v in V:
        if v == "AM": a, m = (np.load(f"{ROOT}/sig_{k}.npz")["s"] for k in "AM"); s = (a + m) / 2
        else: s = teach(v, D, years)
        np.savez(f"{ROOT}/sig_{v}.npz", s=s)


if __name__ == "__main__": main(sys.argv[1:])
