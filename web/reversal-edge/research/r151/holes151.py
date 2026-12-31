"""Round 151, a check made after the exam (31 December 2026): the source gives almost no volume (about 1/150 of the usual) for most Saudi shares on 31 evenings from March to May 2023. Do the results rest on them?
The faulty evenings get each share's usual money (the median of the 60 sessions before) and the two exam parts that use volume are computed again. Nothing is chosen here; the exam's own numbers stay the record.
R151_OPEN=1 python3 holes151.py C | B"""
import sys, json, os, numpy as np, pandas as pd, exam151 as E


def repair(D):
    """the panel with the faulty evenings filled: an evening counts as faulty when a quarter of all shares or more has under 1/50 of its own usual money"""
    V = np.asarray(D.V, float); g = np.isfinite(np.asarray(D.C, float)); m = pd.DataFrame(np.where(V > 0, V, np.nan)).rolling(60, min_periods=20).median().shift(1).values; low = g & np.isfinite(m) & (np.nan_to_num(V) < .02 * m)
    bad = low.sum(1) >= .25 * np.maximum((g & np.isfinite(m)).sum(1), 1); D.V = np.where(bad[:, None] & low, m, V); return D, pd.DatetimeIndex(D.dates)[bad]


if __name__ == "__main__":
    os.environ["R147_OPEN"] = "1"; import back147; P0 = back147.P; said = []
    def P(*a, **k): D, d = repair(P0(*a, **k)); said.append(len(d)); return D
    back147.P = P; keep = {}; E.save = lambda n, o: keep.update({n: o}); part = sys.argv[1]
    if part == "C": E.partC_sa()
    else: E.partB("vwap")
    json.dump(dict(evenings_repaired=said[:1], **keep), open(os.path.join(E.HERE, f"holes151_{part}.json"), "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x)); print("written")
