"""Round 142, cut-data test: the lists (cheapest and dearest fifth) of five evenings made again when nothing later than that evening exists: no later quotes, closes cut there. The forecast swing itself passed the same test in round 137 (nine evenings).
R142_OPEN=1 python3 cut142.py"""
from pair142 import *
import chain137 as Q, world137 as W


def main():
    full = pd.read_pickle(f"{OUT}/str_open.pkl"); d = pickle.load(open(f"{TOP}/r137/cases.pkl", "rb"))["d"]; C = Q.raw()["close"]; same = []
    for r in [r for r in W.rounds() if r[1] in ("2020-03-13", "2021-06-18", "2022-10-14", "2024-02-16", "2026-04-24") or r[1][:7] in ("2020-02", "2023-05", "2025-04")][:7]:
        day = r[1]; g = d[(d.day == day) & d.set.isin(["main", "7%", "15%"])].assign(o=lambda x: x.set.map({"main": 0, "7%": 1, "15%": 2})).sort_values(["name", "o", "put"], ascending=[True, True, False]).drop_duplicates("name")
        if not len(g): continue
        rows = [dict(name=a.name_, sym=a.sym, kind="30", exp=a.exp, T=a.T, sw=a.sw, rep=a.rep, days=a.days, busy=0) for a in g.rename(columns={"name": "name_"}).itertuples()]; c = C.loc[:day].iloc[-1]; raw = {(day, s): float(c[s]) for s in {x["sym"] for x in rows} | {"SPY"} if s in c and np.isfinite(c[s])}; idx = pd.DatetimeIndex([pd.Timestamp(day), pd.Timestamp("2030-01-01")]); px = pd.DataFrame(1., idx, [x["name"] for x in rows] + ["SPY"])      # closes after the evening are replaced by nothing useful
        A = ranked(pd.DataFrame(one(((r[0], day, []), rows, raw, px, set())))); B = ranked(full[full.day == day]); pick = lambda x: (list(x.name[x.pos < .2]), list(x.name[x.pos > .8])); same.append((day, len(A), pick(A) == pick(B), float(np.abs(A.R.values - B.R.values).max()) if len(A) == len(B) else "lengths differ"))
    print("evening, shares, the same lists, largest difference of price against forecast:"); [print("  ", *x) for x in same]


if __name__ == "__main__": main()
