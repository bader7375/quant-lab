"""Round 131: the marks taught on US shares, read in the other countries, nothing learned there.
python3 abroad131.py <version> [first year] [last year]      version as in marks.npz (Lkl, Mal, MLks, E ...) or adapt.npz (AV, W36 ...) -> <root>/<design|open>/world_marks.npz (columns are added)"""
import os, sys, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
import panel131 as P, facts131 as F, learn131 as LN
from concurrent.futures import ProcessPoolExecutor
W = {}


def world():
    if not W: z = np.load(f"{P.DIR}/world.npz"); W.update({k: z[k] for k in z.files}); W["yr"] = W["day"].astype("datetime64[Y]").astype(int) + 1970; W["g"] = W["mk"].astype("int64") * 10 ** 6 + W["ti"]
    return W


def fit(job):
    """the same lesson as learn131.fit, read on the other countries' rows of that year."""
    kind, y, lst, aim, seed = job; d = LN.rows(); w = world(); te = np.flatnonzero(w["yr"] == y); keep = d["X1000"], d["X"], d["yr"], d["rk"]; n = len(d["ti"]); full = LN.lesson(y, lst, aim)       # the lesson itself is untouched; only the pages it is asked about change
    X = np.vstack([keep[0] if lst == 1000 else keep[1], w["P"][te]]); d2 = dict(d); d2["X1000"] = d2["X"] = X; d2["yr"] = np.r_[np.where(d["yr"] == y, -1, d["yr"]), np.full(len(te), y)]; d2["rk"] = np.r_[d["rk"], np.zeros(len(te), "float32")]
    old_rows, old_lesson = LN.rows, LN.lesson; LN.rows = lambda: d2; LN.lesson = lambda *a: full
    try: _, t2, p, _ = LN.fit(job)
    finally: LN.rows, LN.lesson = old_rows, old_lesson
    assert (t2 >= n).all(); return job, te[t2 - n], p


def add(cols):
    f = f"{P.DIR}/world_marks.npz"; S = dict(np.load(f)) if os.path.exists(f) else {}; S.update(cols); np.savez(f, **S)


def main(v, a, b, workers=4):
    t0 = time.time(); w = world(); pl = lambda x: LN.place(np.where(np.isfinite(x), x, np.nan), w["g"]); n = len(w["ti"])
    if v == "E":
        o = np.zeros(n, "float32"); fam = sorted({f for f, s in zip(LN.FAM, LN.SIGN) if s})
        for f in fam: j = [i for i in range(len(LN.FAM)) if LN.FAM[i] == f and LN.SIGN[i]]; o += (w["P"][:, j] * LN.SIGN[j]).mean(1) / len(fam)
        z = pl(o)
    elif v[0] in "AW":
        import adapt131 as A
        d = LN.rows(); g = np.flatnonzero(d["rk"] <= 1000); L = A.links(d["X1000"][g], d["aim"][1000, "s"][g], d["ti"][g], d["wk"]); day = d["dates"].values.astype("datetime64[D]")[d["wk"]]; e = np.searchsorted(day, w["day"], side="right") - 1; fam = np.array(LN.FAM); level = np.exp(np.cumsum(d["mk"])); down = (level < pd.Series(level).rolling(250, min_periods=200).mean().values)[d["wk"]][np.maximum(e, 0)]; R = []
        for m in (A.WINDOWS if v[1:] == "V" else (int(v[1:]),)):
            Q = A.weights(L, d["wk"], m, LN.SIGN); Q = Q[np.maximum(e, 0)]; part = {f: (w["P"][:, fam == f] * Q[:, fam == f]).mean(1) for f in sorted(set(fam))}; s = sum(np.where(down, 0., p) if v[0] == "W" and f == "trend" else p for f, p in part.items()); R.append(pl(np.where((np.abs(Q).sum(1) > 0) & (e >= 0), s, np.nan)))
        z = R[0] if len(R) == 1 else pl(sum(R))
    else:
        import re
        k, l, aim = re.match(r"(ML|L|M|T|N)([ka])([sl])", v).groups(); J = [(q, y, 1000 if l == "k" else 9999, aim, s) for y in range(a, b + 1)[::-1] for q in k for s in range({"L": 1, "M": 3, "T": 3, "N": 5}[q])]; S = {}
        with ProcessPoolExecutor(workers) as ex:
            for job, te, p in ex.map(fit, J): s = S.setdefault(job[0], np.full(n, np.nan, "float32")); s[te] = np.where(np.isfinite(s[te]), s[te], 0) + p
        R = [pl(s) for s in S.values()]; z = R[0] if len(R) == 1 else pl(sum(R))
    add({v: z.astype("float32")}); print(v, "read abroad:", int(np.isfinite(z).sum()), "marks,", f"{time.time()-t0:.0f} s")


if __name__ == "__main__": a, b = (int(x) for x in sys.argv[2:4]) if len(sys.argv) > 3 else (2000, 2019); assert b <= 2019 or P.OPEN; main(sys.argv[1], a, b)
