"""Round 135, addendum: the exam of R alone as a lean, seven lines. R131_OPEN=1 for 2020-26 (check 2023-26); without it a rehearsal on 2013-19 and 2016-19.
python3 examr135.py"""
import exam135 as X, lean135 as L, os, json, time, numpy as np
J, P, K = L.J, L.P, L.K; WIN = X.WIN; (A, a0, _), (Z, *_) = WIN


def main():
    t0 = time.time(); O = {}; D = {n: L.load(n, a0) for n in ["us200p", "us1000"] + (["us2000"] if P.OPEN else [])}; fm = lambda s: "   ".join(f"{e[0]}: {a:+.2f} (t {t:+.1f})" for e, (a, t) in zip(WIN, s)); say = lambda d, z, k=1, top=.9, key="fav": J.say(J.cells(d["ti"], z, d["Y"][:, k], top=top), d["dates"], WIN, key)
    for n, d in D.items():
        O[n] = {k: say(d, d["R"], key=k) for k in ("fav", "pick", "low", "link")}; print(f"  {n:7s} R favourites {fm(O[n]['fav'])} | picks {fm(O[n]['pick'])} | lowest tenth {fm(O[n]['low'])} | link {fm(O[n]['link'])}")
    d = D["us1000"]; parts = {k: say(d, z) for k, z in (("strength alone", d["X"][:, K("up120")]), ("dip alone", -d["X"][:, K("z3")]))}; O["parts"] = parts; print("  1-1,000: " + " | ".join(f"{k} {fm(v)}" for k, v in parts.items()))
    r, u = X.E4.luck(d, d["R"], d["Y"][:, 1], seed=136); O["luck"] = [float((u[:, k] < r[k]).mean()) for k in (0, 1)]; print("  better than", " / ".join(f"{100*x:.1f}%" for x in O["luck"]), "of 200 random marks with the same habits")
    O["abroad"] = X.abroad(); print("  other countries, one line a week: " + "   ".join(f"{e}: {v[0]:+.2f} (t {v[1]:+.1f}), above 0 in {v[2]} of {v[3]}" for e, v in O["abroad"].items())); N = {}
    for n in ("us200p", "us1000"):
        d = D[n]; V = {"highest 5%": (d["R"], 1, .95), "highest 20%": (d["R"], 1, .8), "held 5 sessions": (d["R"], 0, .9), "held 20 sessions": (d["R"], 2, .9), "bought one open later": (L.later(d, d["R"]), 1, .9), "strength of months 12 to 2": (L.rule(d, "up250"), 1, .9), "calm line -0.3": (L.rule(d, calm=-.3), 1, .9), "calm line -0.9": (L.rule(d, calm=-.9), 1, .9)}
        N[n] = {k: say(d, *v) for k, v in V.items()}; print(f"  {n:7s} neighbours: " + "; ".join(f"{k} {fm(v)}" for k, v in N[n].items()))
    O["neighbours"] = N; f = lambda n, k="fav": O[n][k]; ab = O["abroad"].get(A) or O["abroad"]["2013-19"]; az = O["abroad"].get(Z) or ab
    G = {"R1 1-1,000: favourites above 0 with t 2.5 or more, above 0 in the check years": f("us1000")[0][0] > 0 and f("us1000")[0][1] >= 2.5 and f("us1000")[1][0] > 0, "R2 the page's 200: favourites above 0 in both, lowest tenth below 0": all(x[0] > 0 for x in f("us200p")) and f("us200p", "low")[0][0] < 0}
    if P.OPEN: G["R3 never seen, ranks 1,001 to 2,000: above 0 with t 1.65 or more, above 0 in the check years"] = f("us2000")[0][0] > 0 and f("us2000")[0][1] >= 1.65 and f("us2000")[1][0] > 0
    G["R4 better than 95% of random marks with the same habits"] = O["luck"][0] >= .95; G["R5 better than strength alone and the dip alone"] = all(f("us1000")[0][0] > v[0][0] for v in parts.values()); G["R6 other countries: above 0 with t 3 or more, in three of four countries, and above 0 in the check years"] = ab[0] > 0 and ab[1] >= 3 and ab[2] >= .75 * ab[3] and az[0] > 0; G["R7 at least 7 of 8 neighbours above 0 on both lists"] = all(sum(v[0][0] > 0 for v in N[n].values()) >= 7 for n in N)
    print(); [print(f"  {'HOLDS' if v else 'FAILS'}  {k}") for k, v in G.items()]; print("  =>", "all lines hold: R is a lean for the map" if all(G.values()) else f"{sum(map(bool, G.values()))} of {len(G)} lines hold: no mark on the map", f"| {time.time()-t0:.0f} s"); O["lines"] = {k: bool(v) for k, v in G.items()}; json.dump(O, open(os.path.join(L.HERE, f"examr135{'' if P.OPEN else '_rehearsal'}.json"), "w"), indent=0, default=float)


if __name__ == "__main__": main()
