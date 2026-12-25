"""Round 138: no look-ahead. The dials and the wanted share are made again from files that end on that evening and must be the same as in the long run.
python3 cut138.py [n]      (practice years; with R138_OPEN=1 the evenings of 2020-26)"""
import sys; from fear138 import *; from steer138 import share
n = int(sys.argv[1]) if len(sys.argv) > 1 else 60; D = dials(); on, b2 = wish(D, "A10"), share(D.sp, D.f, "B2"); lo = "2020-01-01" if OPEN else "2006-08-01"; days = D[lo:].index; rng = np.random.default_rng(38); flips = on[lo:].index[on[lo:].diff().abs() > 0]; pick = sorted(set(rng.choice(days, n, replace=False)) | set(rng.choice(flips, min(len(flips), n // 2), replace=False))); bad = []
for d in pick:
    d = pd.Timestamp(d); C = dials(upto=str(d)[:10]); assert C.index[-1] == d; a, b = float(wish(C, "A10").iloc[-1]), float(share(C.sp, C.f, "B2").iloc[-1])
    if a != on[d] or abs(b - b2[d]) > 1e-9 or abs(C.f.iloc[-1] - D.f[d]) > 1e-9 or abs(C.mid.iloc[-1] - D.mid[d]) > 1e-12: bad.append((str(d)[:10], a, float(on[d]), b, float(b2[d])))
print(len(pick), "evenings cut off,", len(flips), "changes in the time; different:", len(bad), bad[:5])
