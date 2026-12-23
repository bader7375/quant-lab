"""Round 106: every table of RESULTS.md, printed from the result files so that no number is typed by hand.
Usage: python3 tables106.py [folder] > tables.md"""
import os, sys, json
H = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)); F = lambda f: os.path.join(H, f); J = lambda f: json.load(open(F(f))) if os.path.exists(F(f)) else None
g = lambda v: f"{100 * v:+.1f}%"; d = lambda v: f"{100 * v:.1f}%"; gd = lambda r: f"{g(r['g'])} / {d(r['dd'])}"; row = lambda *c: print("| " + " | ".join(str(x) for x in c) + " |")
def head(*c): row(*c); print("|" + "---|" * len(c))
def table(R, ps, skip=()):
    head("growth a year / worst fall", *ps, "buys a year", "won", "average")
    for k, v in R.items():
        if k in skip or not isinstance(v, dict) or ps[0] not in v or "dd" not in v[ps[0]]: continue
        t = v.get("trades") or {}; row(k, *[gd(v[p]) for p in ps], f"{t['per_year']:.0f}" if t else "", f"{100 * t.get('won', t.get('win', 0)):.0f}%" if t else "", g(t.get("avg", t.get("average", 0))) if t else "")
DS, D2, C, M, W = J("r106_design.json"), J("r106_d2.json"), J("r106_confirm.json"), J("r106_mix.json"), J("r106_world.json"); P1 = ["2004-08", "2009-12", "2013-16", "2017-19"]; P2 = ["2013-19", "2020-22", "2020-26", "2023-26"]
print("### Design years (Tadawul library), every variant\n"); table(DS, P1, ("random", "rechoice")); print("\nRandom books beaten by the Leaders alone:", ", ".join(f"{p} {100 * DS['random'][p]['beats']:.0f}%" for p in P1))
if D2:
    print("\n### Data check on the live panel, 2013-19 only\n"); print("```\n" + json.dumps({k: v for k, v in D2.items() if k not in ("loss", "trades", "book")}, default=str)[:1500] + "\n```")
if C:
    print("\n### The exam (live panel), every variant\n"); table(C, P2, ("random", "rechoice", "trunc", "tests")); print("\nRandom books (the same rule, stocks picked blindly), the Leaders alone:\n"); head("", *P2)
    row("random books beaten", *[f"{100 * C['random'][p]['beats']:.0f}%" for p in P2]); row("the middle random book's growth", *[g(C["random"][p]["median"]) for p in P2])
    print("\nSettings chosen again every January:", ", ".join(f"{p} {gd(v)}" for p, v in C["rechoice"]["perf"].items())); print("\nThe seven tests:\n"); head("test", "held")
    for k, v in C["tests"].items(): row(k, "yes" if v else "**no**")
    print("\nPASS:", "yes" if C["PASS"] else "no"); print("\nYear by year, A + Leaders 75%:", ", ".join(f"{y} {g(v)}" for y, v in C["by_year"].items() if int(y) >= 2013))
if M:
    for key, nm in (("mix", "idle money earning nothing"), ("interest", "idle money earning the US T-bill rate")):
        print(f"\n### Strategy A with a second engine, {nm}\n"); ps = ["2013-19", "2020-26", "2023-26"]; head("share for the second engine", *[f"Leaders {p}" for p in ps], *[f"trend + model {p}" for p in ps], *[f"half of each {p}" for p in ps]); cel = lambda c: f"{g(c[0])} / {d(c[1])}"
        for s in ("0", "10", "25", "50", "75"): row(s + "%", *[cel(M[key][e][s][p]) for e in ("leaders", "trendR", "both") for p in ps])
YR = J("r106_years.json")
if YR:
    BK = [k for k in YR if k != "calm_share_of_days"]; print("\n### Year by year, the whole account\n"); head("year", *BK)
    for y in YR[BK[0]]["by_year"]: row(y, *[g(YR[k]["by_year"][y]) for k in BK])
    row("losing years since 2013", *[YR[k]["losing_years"] for k in BK]); row("longest wait below an old high, months", *[f"{YR[k]['longest_wait_months']:.0f}" for k in BK]); row("below its high on 2026-12-23", *[d(YR[k]["below_high_now"]) for k in BK])
    for p in ("2013-19", "2020-26", "2023-26"): row(f"money at work, {p}", *[f"{100 * YR[k]['invested'][p]:.0f}%" for k in BK])
    print("\nShare of days on which the Leaders' weather was IN: " + ", ".join(f"{p} {100 * v:.0f}%" for p, v in YR["calm_share_of_days"].items()))
if W:
    print("\n### Other markets (information only)\n"); ps = ["2007-12", "2013-19", "2020-26"]; head("market", "stocks", "places", *[f"{p}: link / Leaders / middle random / beats" for p in ps])
    for o in sorted(W["markets"], key=lambda o: -o["2020-26"]["ic"]): row(o["market"], o["stocks"], o["places"], *["no data" if o[p]["ic"] is None else f"{o[p]['ic']:+.3f} / {g(o[p]['g'])} / {g(o[p]['random'])} / {100 * o[p]['beats']:.0f}%" for p in ps])
    print("\nIn short:\n"); head("", *ps); Q = lambda k, f=str: [f(W["summary"][p][k]) for p in ps]; wd = lambda p: [o[p]["g"] - o[p]["random"] for o in W["markets"] if o[p]["days"]]
    row("markets with data", *Q("with_data")); row("rank link above 0 (18 needed in 2020-26)", *Q("link_above_0")); row("the Leaders beat the middle random book (17 needed in 2020-26)", *Q("beats_middle_random"))
    row("average rank link", *Q("mean_link", lambda v: f"{v:+.3f}")); row("average gain over the middle random book, points a year", *[f"{100 * sum(wd(p)) / len(wd(p)):+.1f}" for p in ps]); print("\nWorks abroad (as defined before the run):", "yes" if W["works_abroad"] else "no")
