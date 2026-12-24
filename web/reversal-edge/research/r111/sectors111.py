"""Round 111, information only: the frozen rule when a whole kind of company is left out, and the 100 most traded are chosen again from the rest (for people who do not want to own banks, for example).
Sectors as Yahoo files them today. Same code as the random-thirds question (r109/third109.py), complete list.
REB=111 python3 sectors111.py"""
import os, sys; os.environ["REB"] = "111"
import world111 as W1, third109 as T3, numpy as np, json, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
Z = json.load(open(os.path.join(W1.ROOT, "list111.json"))); HAND = dict(CBOE="financial", CFR="financial", DDS="consumer cyclical", FMCC="financial", FNMA="financial", HAIN="consumer defensive", PLCE="consumer cyclical")
SEC = {**{s: z["sector"] for s, z in Z.items()}, **HAND}; VICE = set("MO PM BTI UVV TPB VGR STZ TAP BF-B DEO ABEV SAM BUD CCU LVS WYNN MGM CZR PENN BYD DKNG IGT BRSL LNW CHDN RRR MLCO FLUT".split())
OUT = {}
for K in ("old", "new"):
    T3._K, T3._Q = K, T3.SET[K]; T3._R = T3.raw(T3._Q); names = list(T3._R[0].columns); sec = {s: SEC.get(s) for s in names}; J = [("nothing left out", names, 100)]
    for q in sorted({v for v in sec.values() if v}): J.append((f"without {q}", [s for s in names if sec[s] != q], 100))
    J.append(("without financial, alcohol, tobacco, casinos", [s for s in names if sec[s] != "financial" and s not in VICE], 100))
    with ProcessPoolExecutor(3, mp_context=mp.get_context("fork")) as ex: R = list(ex.map(T3.go, J))
    E = [e[0] for e in T3._Q["E"]]; print(f"== {K}: {len(names)} shares, sector unknown for {sum(v is None for v in sec.values())}\n{'':46s}{'left':>5s} | normal size: " + " ".join(f"{e:>10s}" for e in E) + " | 1.5 times: " + " ".join(f"{e:>10s}" for e in E) + " | a year, won, mean")
    for r in R: print(f"{r[0]:46s}{r[1]:5d} |              " + " ".join(f"{a:+5.1f}/{b:4.1f}" for a, b in r[3][0]) + " |            " + " ".join(f"{a:+5.1f}/{b:4.1f}" for a, b in r[3][1]) + f" | {r[4]:4.0f} {r[5]:3.0f}% {r[6]:+5.2f}%", flush=True); OUT.setdefault(r[0], {}).update({e: [[round(x, 1) for x in p] for p in (r[3][0][i], r[3][1][i], r[3][2][i])] for i, e in enumerate(E) if e != "all"})
json.dump(OUT, open(os.path.join(W1.H, "sectors111.json"), "w"), indent=0)
