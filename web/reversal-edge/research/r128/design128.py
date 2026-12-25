"""Round 128, step 1: 36 versions on Saudi 2013-19 only."""
import itertools, numpy as np, pandas as pd, lib128 as L
assert not L.OPEN; P = L.saudi(); E = L.events(P); E = E[(E.date >= "2013-01-01") & (E.date <= "2019-12-31")]
print("Saudi payouts 2013-19:", len(E), "| kinds", E.kind.value_counts().to_dict(), "| date is a session:", int(E.exact.sum()), "| middle payout", f"{100*E.y.median():.1f}% of the price")
A = E[E.y >= .01]; g = lambda h: np.nanmedian(P["O"][A.i + h, A.j] / P["C"][A.i + h - 1, A.j] * 0 + (P["raw"][A.i + h, A.j] / P["raw"][A.i + h - 1, A.j] - 1) + 0) * 100
print("raw close-to-close move, middle of payouts of 1% or more, at D-2 .. D+2:", [round(float(g(h)), 2) for h in (-2, -1, 0, 1, 2)], "| middle payout", round(float(100 * A.y.median()), 2)); R = []
print(f"\n{'kind':9s}{'buy':>5s}{'sell':>6s}{'payout':>8s} | trades a year | after costs   over market   t (weeks)   above 0 | over market 2013-16  2017-19 | ok?")
for kind, ks in (("assembly", (3, 5, 7, 10)), ("board", (1, 2))):
    for k, out, y in itertools.product(ks, (0, 1), (0, .02, .04)):
        T = L.trade(P, E[(E.kind == kind) & (E.y >= y)], k, out); a, b = T[T.date < "2017"].x.mean(), T[T.date >= "2017"].x.mean(); t = L.tw(T); n = len(T) / 7; ok = a > 0 and b > 0 and n >= 25; R.append((kind, k, out, y, t, ok, T.x.mean()))
        print(f"{kind:9s}{'D-'+str(k):>5s}{'D' if not out else 'D+1':>6s}{100*y:7.0f}% | {n:12.0f}  | {100*T.r.mean():+9.2f}%  {100*T.x.mean():+9.2f}%  {t:9.1f}  {100*(T.r>0).mean():8.0f}% | {100*a:+12.2f}%  {100*b:+9.2f}%  | {'yes' if ok else 'no'}")
for kind in ("assembly", "board"):
    q = sorted([r for r in R if r[0] == kind and r[5]], key=lambda r: -r[4]); print("\n", kind, "chosen:", q[0][:5] if q and q[0][4] >= 2.5 else f"nothing (best t {q[0][4]:.1f})" if q else "nothing")
print("\nday by day, assembly payouts, over the market before costs (open to open):")
E = E[E.i + 9 < len(P["d"])]; S = E[E.kind == "assembly"]; Of = P["O"]; o = []
for h in range(-12, 8):
    r = Of[S.i + h + 1, S.j] / Of[S.i + h, S.j] - 1; m = np.exp(P["cum"][S.i + h + 1] - P["cum"][S.i + h]) - 1; e = P["el"][S.i + h - 1, S.j] & np.isfinite(r) & (np.abs(r) < .25); o.append(f"D{h:+d} {100*np.mean((r-m)[e]):+.2f}")
print("  " + "  ".join(o))
S = E[E.kind == "board"]; o = []
for h in range(-12, 8):
    r = Of[S.i + h + 1, S.j] / Of[S.i + h, S.j] - 1; m = np.exp(P["cum"][S.i + h + 1] - P["cum"][S.i + h]) - 1; e = P["el"][S.i + h - 1, S.j] & np.isfinite(r) & (np.abs(r) < .25); o.append(f"D{h:+d} {100*np.mean((r-m)[e]):+.2f}")
print("board payouts:\n  " + "  ".join(o))
