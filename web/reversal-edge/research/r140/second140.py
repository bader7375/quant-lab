"""Round 140 checked a second time with separate, plain code: the put at the price held to its end (P0e) and the share, straight from the raw quote files of the evenings needed.
R138_OPEN=1 python3 second140.py"""
import csv, gzip, json, os, pickle, statistics as st, datetime as dt
from concurrent.futures import ProcessPoolExecutor
TOP = os.path.dirname(os.environ["RE_WORK"].rstrip("/")); D8 = dt.date.fromisoformat


def look(a):
    """puts of the wanted symbols of one stamp: {sym: [(end, strike, bid)]}"""
    stamp, want = a; o = {}
    with gzip.open(f"{TOP}/r137/dolt/{stamp}.csv.gz", "rt") as f:
        for r in csv.reader(f):
            if r[1] in want and r[4][0] == "P" and r[5] and r[6] and float(r[6]) > 0 and float(r[6]) >= float(r[5]): o.setdefault(r[1], []).append((r[2], float(r[3]), float(r[5])))
    return stamp, o


if __name__ == "__main__":
    B = pickle.load(open(f"{TOP}/r140/base.pkl", "rb")); C = B["C"]; t = B["trades"]; t = t[(t.buy >= "2020-01-01") & (t.out <= "2026-12-18") & (t.out > t.buy)]; info = json.load(open(f"{TOP}/r137/days.json")); M = json.load(open(f"{TOP}/r137/match.json")); raw = pickle.load(open(f"{TOP}/r137/raw.pkl", "rb"))["close"]; px = pickle.load(open(f"{TOP}/r137/px.pkl", "rb"))["px"]; ev = {}
    for s in sorted(info):                                                    # one file for each session; of two files the evening one, else the later
        v = info[s]; noon = v["err"] > .0065 and min(x[1] for x in v["others"]) < 2 * v["err"]; d = v["day"]
        if d not in ev or ev[d][1] or not noon: ev[d] = (s, noon)
    days = sorted(ev); sess = [str(d)[:10] for d in C.index]; pos = {d: i for i, d in enumerate(sess)}; rev = {}
    for s, y in M.items(): [rev.setdefault((n, a), []).append(s) for a, n in y.items()]
    sym = lambda n, d: (lambda q: n if n in q else (q[0] if q else None))(rev.get((n, d[:4]), []))
    jobs, plan = {}, []
    for a in t.itertuples():
        b = str(a.buy)[:10]; s = sym(a.stock[3:], b); plan.append((a, s, [d for d in days if d >= b and d in pos and pos[d] <= pos[b] + 4])); [jobs.setdefault(ev[d][0], set()).add(s) for d in plan[-1][2] if s]
    with ProcessPoolExecutor(4) as ex: Z = dict(ex.map(look, list(jobs.items()), chunksize=8))
    out, own = [], []
    for a, s, E in plan:
        d = next((d for d in E if s and s in Z.get(ev[d][0], {})), None)
        if d is None or ev[d][1]: continue                                    # files taken during the day are left out here
        n = a.stock[3:]; S = raw[s].get(d) if s in raw else None
        if S is None or S != S or n not in px: continue
        c = [(abs((D8(e) - D8(d)).days - 30), (D8(e) - D8(d)).days, e, k, p) for e, k, p in Z[ev[d][0]][s] if 20 <= (D8(e) - D8(d)).days <= 45 and abs(k / S - 1) <= .025 + 1e-9 and p > 0]
        if not c: continue
        m = min(c)[:2]; _, _, e, k, p = min((x for x in c if x[:2] == m), key=lambda x: round(abs(x[3] / S - 1), 6))
        if e > sess[-1]: continue
        P = px[n]; last = P[:e].dropna().iloc[-1] / P[:d].dropna().iloc[-1] * S; out.append(float(100 * (p - .0065 - max(0., k - last)) / S)); q = [x for x in days if x >= str(a.out)[:10] and x in pos][:1]
        if q: own.append(float(100 * (C[n][:q[0]].dropna().iloc[-1] / C[n][:d].dropna().iloc[-1] * (1 - .002) - 1.002)))
    print(f"puts at the price, held to the end: {len(out)} trades, {st.mean(out):+.2f} a trade, won {100 * sum(x > 0 for x in out) / len(out):.0f}, worst {min(out):.1f} | the share on the same evenings: {st.mean(own):+.2f} a trade, won {100 * sum(x > 0 for x in own) / len(own):.0f}")
