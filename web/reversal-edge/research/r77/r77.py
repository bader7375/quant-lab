"""Round 77 (PREREG.md): fragility of the live Z score plan. A threshold surfaces, B knife-edge census, C noise test, D live drift."""
import os, sys, json, numpy as np, pandas as pd, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab import *
W = .05
def run(args):
    kind, a, b, c = args
    if kind == "surf": o, _ = evaluate(book(signals(ml=a, pmbar=b)), w=W)
    elif kind == "ms": o, _ = evaluate(book(signals(ms=a)), w=W)
    else:                                                           # noise replay: a = ML sd, b = market model sd, c = seed
        rng = np.random.default_rng(c); P2 = PB.PCTv + rng.normal(0, a, PB.PCTv.shape); M2 = PB.PMv + rng.normal(0, b, PB.PMv.shape)
        o, _ = evaluate(book(signals(PCT=P2, PM=M2)), w=W)
    return args, {k: v for k, v in o.items() if k != "label"}
if __name__ == "__main__":
    out = {}
    base, eq = evaluate(book(signals()), w=W); log("live:", line(dict(base)))
    jobs = [("surf", ml, pb, 0) for ml in (.40, .45, .50, .55, .60) for pb in (-.005, -.0025, 0.0, .0025, .005)] + [("ms", m, 0, 0) for m in (-.8, -1.0, -1.18, -1.4, -1.6)]
    with mp.Pool(8) as pool: res = pool.map(run, jobs)
    out["surface"] = [dict(ml=a[1], pmbar=a[2], **r) for a, r in res if a[0] == "surf"]; out["ms"] = [dict(ms=a[1], **r) for a, r in res if a[0] == "ms"]
    log("A. surfaces (growth / drawdown per era):")
    for r in out["surface"]: log(f"   ML>={r['ml']:.2f} PM>{100*r['pmbar']:+.2f}%: " + line(r))
    for r in out["ms"]: log(f"   ms<={r['ms']:+.2f}: " + line(r))
    # B. knife-edge census on the live plan's trades
    PL = book(signals()); tk = PL[PL.taken].copy(); tk["pct"] = PB.PCTv[tk.i.values, tk.j.values]; tk["pm"] = PB.PMv[tk.i.values]; tk["net"] = PB.trade_net(tk)
    tk["edge_ml"] = tk.pct < .53; tk["edge_pm"] = tk.pm < .0025; tk["edge"] = tk.edge_ml | tk.edge_pm
    B = dict(n=len(tk), n_edge_ml=int(tk.edge_ml.sum()), n_edge_pm=int(tk.edge_pm.sum()), n_edge=int(tk.edge.sum()),
             net_edge=float(tk[tk.edge].net.mean()), net_rest=float(tk[~tk.edge].net.mean()), win_edge=float((tk[tk.edge].net > 0).mean()), win_rest=float((tk[~tk.edge].net > 0).mean()))
    out["census"] = B; log("B. knife-edge census:", B)
    tk.assign(date=dates[tk.i.values].date, sym=cols[tk.j.values]).to_csv("r77_trades.csv", index=False)
    # C. noise replays
    jobs = [("noise", s * .03, s * .0015, 1000 * k + int(10 * s)) for s in (.5, 1.0, 2.0) for k in range(200)]
    with mp.Pool(8) as pool: res = pool.map(run, jobs)
    NZ = []
    for a, r in res: NZ.append(dict(scale=a[1] / .03, **{f"{nm}_{k}": r[nm][k] for nm, *_ in ERAS for k in ("cagr", "dd", "ratio", "trades")}))
    NZ = pd.DataFrame(NZ); NZ.to_csv("r77_noise.csv", index=False); C = {}
    for s, g in NZ.groupby("scale"):
        C[f"{s:.1f}"] = {nm: dict(cagr_p5=float(g[f"{nm}_cagr"].quantile(.05)), cagr_p50=float(g[f"{nm}_cagr"].median()), cagr_p95=float(g[f"{nm}_cagr"].quantile(.95)),
                                  dd_p5=float(g[f"{nm}_dd"].quantile(.05)), dd_p50=float(g[f"{nm}_dd"].median()), dd_p95=float(g[f"{nm}_dd"].quantile(.95)),
                                  live_cagr_pctile=float((g[f"{nm}_cagr"] < base[nm]["cagr"]).mean()), trades_p5=float(g[f"{nm}_trades"].quantile(.05)), trades_p95=float(g[f"{nm}_trades"].quantile(.95)))
                         for nm, *_ in ERAS}
        log(f"C. noise x{s:.1f}: " + " | ".join(f"{nm} growth {100*C[f'{s:.1f}'][nm]['cagr_p5']:+.2f}..{100*C[f'{s:.1f}'][nm]['cagr_p95']:+.2f}% (median {100*C[f'{s:.1f}'][nm]['cagr_p50']:+.2f}%, live at pctile {100*C[f'{s:.1f}'][nm]['live_cagr_pctile']:.0f}), dd {100*C[f'{s:.1f}'][nm]['dd_p5']:.1f}..{100*C[f'{s:.1f}'][nm]['dd_p95']:.1f}%" for nm, *_ in ERAS))
    out["noise"] = C
    # D. live drift cases
    D = {}
    for sym, day, said in (("6004", "2026-11-19", "ML 0.50 at the 24 Nov morning run (in), out again on 25 Nov, in on 26 Nov ..."), ("4321", "2026-11-26", "ML 0.53 and market model +0.16% on 26 Nov evening; ML 0.482 and -0.00% on 29 Nov morning")):
        i = int(np.searchsorted(dates.values, np.datetime64(day))); j = list(cols).index(sym)
        D[sym] = dict(day=day, ml_now=float(PB.PCTv[i, j]), pm_now=float(PB.PMv[i]), said=said, signal_now=bool(signals()[i, j]))
    out["drift"] = D; log("D. live drift:", D)
    out["base"] = base; json.dump(out, open("r77_results.json", "w"), indent=1, default=float); log("done")
