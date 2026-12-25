"""Round 138: in which weather is the seller of insurance paid? Practice years 2006-2019 only (fear138.py cuts everything after 2019). Looked at before Addition 1 of PREREG.md was written.
python3 look138.py"""
from fear138 import *
D = dials(); a0, b0 = "2006-07-17", "2019-12-31"; idx = D[a0:b0].index; si = short_index(idx); half = .5*si
vx = rd("_VIX").c.reindex(D.index); D["mid"] = vx.dropna().expanding(250).median().shift(1).reindex(D.index); D["lev"] = D.vix/D.mid; D["peak"] = D.vix/D.vix.rolling(21).max(); D["own"] = 100*np.sqrt(252)*short_index(D.index).rolling(20).std().reindex(D.index)
Z = D[a0:b0].copy(); Z["next"] = half.shift(-2)
def line(x): return f"n {len(x):4d}, {25200*x.next.mean():+5.0f} a year, swing {100*np.sqrt(252)*x.next.std():3.0f}, ratio {np.sqrt(252)*x.next.mean()/x.next.std():+.2f}, worst {100*x.next.min():.0f}" if len(x) > 5 else f"n {len(x)}"
for a, b in list(P_A.values()) + [(a0, b0)]:
    w = Z[a:b].dropna(subset=["next", "time", "lev"]); print("\n", a[:4], b[:4], "middle VIX", round(w.mid.median(), 1))
    for nm, m in (("curve calm, VIX below its middle", (w.time < 1) & (w.lev < 1)), ("curve calm, VIX above its middle", (w.time < 1) & (w.lev >= 1)), ("curve upside down, VIX below", (w.time >= 1) & (w.lev < 1)), ("curve upside down, VIX above", (w.time >= 1) & (w.lev >= 1))): print("  ", f"{nm:36s}", line(w[m]))
    for nm, lo, hi in (("time < .85", 0, .85), (".85-.90", .85, .9), (".90-.95", .9, .95), (".95-1", .95, 1), ("1-1.05", 1, 1.05), ("> 1.05", 1.05, 9)): print("  ", f"{nm:36s}", line(w[(w.time >= lo) & (w.time < hi)]))
    q = pd.qcut(w.own, 5, labels=False); print("   own swing of the last 20 sessions, fifths:", " | ".join(f"{w.own[q == i].median():.0f}: {25200*w.next[q == i].mean():+.0f}/{100*np.sqrt(252)*w.next[q == i].std():.0f}" for i in range(5)))
# the S&P 500 after a high or low price of fear, 1990-2019
sp = rd("_SP500TR").c.reindex(D.index); D["fut"] = np.log(sp.shift(-22)/sp.shift(-1)); w = D["1990":"2019"].dropna(subset=["fut", "price"])
for a, b in (("1990", "2005"), ("2006", "2019")):
    z = w[a:b]
    for k in ("price", "lev"): q = pd.qcut(z[k], 5, labels=False); print("S&P next 21 sessions by fifths of", k, a, b, " | ".join(f"{z[k][q == i].median():.2f}: {100*z.fut[q == i].mean():+.2f}% (swing {100*z.fut[q == i].std():.1f})" for i in range(5)))
