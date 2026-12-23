"""The Leaders (round 106) for the terminal: the tested rule (leaders.py) replayed on the live Saudi panel, written as one document.
On paper only: nothing here changes a signal, a size or the live system.

  orders(...)   what the book would do at the next open, from the stocks it holds and the arrays at one close. Following it day by day
                gives the tested trades (python3 leadersbook.py check).
Usage: RE_WORK=<work folder> python3 leadersbook.py          -> <work>/fable/lab_leaders.json (the terminal's lab/leaders)
       RE_WORK=<work folder> python3 leadersbook.py check    follow the daily orders since 2013 and compare with the tested account"""
import os, sys, json, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); R106 = os.path.join(HERE, "..", "research", "r106"); sys.path.insert(0, HERE)
import leaders as L
START = "2013-01-01"


def orders(E, t, held):
    """held: stock numbers in the book after the close of day t. -> (sales, buys) for the next open."""
    sells = [j for j in held if E["exit"][t, j]]
    if not E["regime"][t]: return sells, []
    free = E["slots"] - (len(held) - len(sells)); c = [j for j in np.where(E["cand"][t])[0] if j not in held]
    return sells, sorted(c, key=lambda j: (-E["rank"][t, j], j))[:max(free, 0)]


def follow(B, E, start=START):
    """the book followed by hand: read orders() every evening, trade at the next open. -> the set of (stock, signal day, buy day, sale day)."""
    T = B.T; s = int(np.searchsorted(B.dates.values, np.datetime64(start))); held, out = {}, set(); sells, buys, i0 = [], [], None
    for t in range(s, T):
        for j in sells: out.add((j, held[j][0], held[j][1], t)); del held[j]
        for j in buys:
            if len(held) < E["slots"] and np.isfinite(B.Cl[t, j]) and B.Of[t, j] > 0: held[j] = (i0, t)
        sells, buys = orders(E, t, set(held)); i0 = t
    return out | {(j, a, b, -1) for j, (a, b) in held.items()}


def check(B, loss):
    E = L.engine(B, loss=loss); _, _, tr, _ = L.run(B, [E], start=START); a = {(r.j, r.i, r.d1, r.xo) for r in tr.itertuples()}; b = follow(B, E)
    print(f"following the daily orders since {START[:4]}: {len(a)} trades in the test, {len(b)} by hand, {len(a ^ b)} different"); return a == b


def main():
    import strategies as ST, bookparts as BP
    B = ST.BY; T = B.T; d = B.dates; D2 = json.load(open(os.path.join(R106, "r106_d2.json"))); loss = B.LOSS if D2["leave_out_losses"] else None
    if len(sys.argv) > 1 and sys.argv[1] == "check": raise SystemExit(0 if check(B, loss) else 1)
    W1 = L.RULE["w"]; E = L.engine(B, loss=loss); eq0, inv, tr, _ = L.run(B, [E], start=START); eqi, _, _, _ = L.run(B, [E], start=START, cash=True); out = ~E["regime"]     # exactly the tested book: 10 places of 7.5%, the rest in cash
    rows = [(int(r.i), int(r.j), 1, int(r.d1), float(r.entry), int(r.xo) if r.xo >= 0 else None, float(r.exit), float(r.net), -1 if r.xo < 0 else (1 if out[r.xo - 1] else 0), W1) for r in tr.itertuples()]
    held = {int(r.j): r for r in tr[tr.xo < 0].itertuples()}; sells, buys = orders(E, T - 1, set(held)); nm = ST.nmof; R = BP.R
    pos = lambda j, r: dict(sym=str(B.cols[j]), name=nm(str(B.cols[j]))[:30], w=W1, signal=str(d[r.i].date()), bought=str(d[r.d1].date()), entry=R(r.entry, 3), last=R(B.Cf[T - 1, j], 3), ret=R(B.Cf[T - 1, j] / r.entry - 1, 4), held=int(T - r.d1))
    now = dict(held=[pos(j, r) for j, r in held.items() if j not in sells], due=[pos(j, held[j]) for j in sells], buys=[dict(sym=str(B.cols[j]), name=nm(str(B.cols[j]))[:30], w=W1, signal=str(d[T - 1].date()), close=R(B.Cl[T - 1, j], 3)) for j in buys],
               **{"in": bool(E["regime"][T - 1])}); now["invested"] = R(sum(p["w"] for p in now["held"]) + sum(p["w"] for p in now["buys"]), 4)
    pers = {k: v for k, v in ST.PER.items() if k != "2004-12"}; text = json.load(open(os.path.join(R106, "lab_text.json"))); C = json.load(open(os.path.join(R106, "r106_confirm.json"))); M = json.load(open(os.path.join(R106, "r106_mix.json")))
    sig = BP.pack(B, rows, lambda i, j: 0, Z=np.where(E["rank"] >= 0, E["rank"] * 100, np.nan)); n = len(ST.FIELDS); sig[14::n] = [0] * (len(sig) // n)
    strat = dict(key="leaders", name="The Leaders", status="research", since=text["since"], fam="trend", gated=True, share=round(E["slots"] * W1, 4), text=text["text"], note=text["note"], stand=text["stand"], zname="stock model score", exit0="its model score fell below 50",
                 exit1="the weather turned: the book sold everything", sellnote="at a weekly check when its score is below 50, or when the weather turns", periods=BP.stats(B, rows, eq0, eqi, pers), pick={}, years=BP.years(B, rows, eq0, START), curve=BP.curve(eq0, START),
                 now=dict(held=len(now["held"]), due=len(now["due"]), buys=len(now["buys"]), invested=now["invested"]))
    doc = dict(v=1, asof=str(d[-1].date()), day=str(ST.day.date()), fields=ST.FIELDS, sig=sig, now=now, strat=strat, mix=M["mix"], mixi=M["interest"], sizes=M["sizes"], passed=bool(C["PASS"]), blocks=text["blocks"])
    f = os.path.join(ST.WORK, "fable", "lab_leaders.json"); json.dump(doc, open(f, "w"), separators=(",", ":"), allow_nan=False)
    p = strat["periods"]; print(f"the Leaders: {len(rows)} buys since 2013 | " + " | ".join(f"{k} {100 * p[k]['g']:+.1f}% / {100 * p[k]['dd']:.1f}%" for k in p if p[k].get("g") is not None) + f" | now {strat['now']}, weather in: {now['in']} | {os.path.getsize(f) // 1000} KB")


if __name__ == "__main__": main()
