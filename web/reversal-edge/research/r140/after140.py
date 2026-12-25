"""Round 140, after the verdict, for information only: the other side of the same trades. Instead of buying the share, BUY A CALL (the right to buy it at a fixed price): the most one can lose is the price paid.
By put-call parity the result follows almost entirely from numbers already seen (share less sold put), so this is no exam and nothing is chosen here.
python3 after140.py calls | practice | real      -> after140.json"""
from book140 import *
import chain137 as CH
KINDS = {"C0 at the price, 30 days": dict(x=1., near=(30, 20, 45)), "C0e the same, to its end": dict(x=1., near=(30, 20, 45), end=1), "C5 5% above, 30 days": dict(x=1.05, near=(30, 20, 45)), "C0L at the price, 60 days": dict(x=1., near=(60, 46, 75)), "C10L 10% in the money, 60 days": dict(x=.9, near=(60, 46, 75))}
FJ = f"{HERE}/after140.json"; put = lambda k, v: json.dump((json.load(open(FJ)) if os.path.exists(FJ) else {}) | {k: v}, open(FJ, "w"), indent=0, default=float)
par = lambda S, K, r, t: S - K * np.exp(-r * np.maximum(t, 0))              # call = put + this


def one_c(a):
    from partb137 import daytime
    day, st, want, raw = a; q = CH.quotes(st); q = q[q.sym.isin(set(want)) & (q.ask > 0) & (q.ask >= q.bid)]; noon = daytime(st); im = CH.implied(q, day) if len(q) else {}; p = q[~q.put]; e = (pd.to_datetime(p.exp) - pd.Timestamp(day)).dt.days.values; S = p.sym.map({s: float(im[s]) if s in im and (noon or not np.isfinite(raw.get(s, np.nan))) else raw.get(s, np.nan) for s in want}).values.astype(float)
    ok = (e >= 5) & (e <= 75) & (p.k.values / S > .7) & (p.k.values / S < 1.3); fit = p.sym.map({s: s in im and np.isfinite(raw.get(s, np.nan)) and abs(np.log(im[s] / raw[s])) < (.15 if noon else .03) for s in want}).values.astype(bool); g = ok & fit; return pd.DataFrame(dict(day=day, sym=p.sym.values[g], days=e[g].astype("int16"), k=p.k.values[g], bid=p.bid.values[g], ask=p.ask.values[g], S=S[g], noon=noon))


def calls():
    """only the shares and evenings the rule needs (buy to 60 days after the sale)."""
    from spread138 import evenings
    B = load(); M = names_of(B); ev = evenings(); C = CH.raw()["close"]; idx = B["C"].index; J = []; tr = B["trades"]; held = {}
    for a in tr[tr.out >= "2019-12-01"].itertuples(): [held.setdefault(d, set()).add(a.stock[3:]) for d in idx[(idx >= a.buy) & (idx <= a.out + pd.Timedelta(days=60))]]
    for d, st in ev.items():
        t = pd.Timestamp(d)
        if t not in held or t not in C.index: continue
        c = C.loc[t]; w = [M[n, str(t.year)] for n in held[t] if (n, str(t.year)) in M]; J.append((d, st, w, {s: float(c[s]) for s in w if s in c and np.isfinite(c[s])}))
    with ProcessPoolExecutor(4) as ex: D = pd.concat(ex.map(one_c, J, chunksize=10), ignore_index=True)
    D["sym"] = D.sym.astype("category"); D["day"] = pd.to_datetime(D.day); D.to_pickle(f"{OUT}/calls.pkl"); print(len(J), "evenings,", len(D), "calls,", D.sym.nunique(), "symbols")


def formula(tr, C, F, P, rate, x, near, end=0, fee=FEE / 60, dear=1):
    days = near[0]; c = C.ffill().values; idx = C.index; stop = np.array([int(idx.searchsorted(idx[t] + pd.Timedelta(days=days), side="right")) - 1 for t in tr.t]); u = np.minimum(np.where(end, len(idx), tr.u.values), stop); r, s, n = flat(tr, u); j = tr.j.values; t0 = tr.t.values; S0 = c[t0, j]; K = x * S0; day = idx.values.astype("datetime64[D]").astype(int); ends = day[t0] + days
    def two(f, S, K, d): a, b = P.swing(f, S, K, d, 0), P.swing(f, S, K, d, 1); return a, np.sqrt(a * b), b
    def call(S, K, v, d, i): return bs(S, K, v, np.maximum(d, 0) / 365, rate[i]) + par(S, K, rate[i], d / 365)
    _, m, b = two(F[t0, j], S0, K, days); p0 = call(S0, K, m + (b - m) * dear, days, t0); left = ends[r] - day[s]; S = c[s, j[r]]; w = call(S, K[r], two(F[s, j[r]], S, K[r], left)[1], left, s); Su = c[u, j]; lu = ends - day[u]; a, m, _ = two(F[u, j], Su, K, lu); e = u >= stop; p1 = np.where(e, np.maximum(Su - K, 0), call(Su, K, m - (m - a) * dear, lu, u)); a0, a1, v = -(p0 / S0 + fee * dear), p1 / S0 - np.where(e, 0, fee * dear), w / S0[r]; cut = np.r_[0, np.cumsum(n)]
    return [dict(t=int(q.t), v=v[cut[i]:cut[i + 1]], a0=float(a0[i]), a1=float(a1[i]), w=q.w, k=q.k, j=q.j) if np.isfinite(a0[i] + a1[i]) and np.isfinite(v[cut[i]:cut[i + 1]]).all() else None for i, q in enumerate(tr.itertuples())]


def real_c(Q, tr, F, P, rate, x, near, end=0, dear=1):
    L, when = [], []; names = list(Q.B["C"].columns); num = Q.num
    for a in tr.itertuples():
        L.append(None); when.append(None); c = Q.code(names[a.j], a.t); e0 = None if c is None else Q.after(c, a.t, 4)
        if e0 is None: continue
        d, k, b, q, S0 = Q.get(c, e0); px = Q.price(names[a.j]); g = (d >= near[1]) & (d <= near[2]) & (np.abs(k / S0 - x) <= .025 + 1e-9) & (b > 0)
        if not g.any(): continue
        dd = min(set(d[g]), key=lambda v: (abs(v - near[0]), v)); g &= d == dd; i = np.flatnonzero(g)[int(np.argmin(np.abs(k[g] / S0 - x).round(6)))]; K = k[i]; pin = q[i] + (dear - 1) * (q[i] - b[i]) / 2 + FEE * dear / Q.fac(c, e0); mid = (b[i] + q[i]) / 2; stop = num[e0] + int(dd); T_ = min(int(np.searchsorted(num, stop, side="right")) - 1, len(num) - 1)
        if stop > num[-1] and end: continue
        e1 = None if end else Q.after(c, max(a.u, e0 + 1), 7); scale = S0 / px[e0]
        if not np.isfinite(scale): continue
        if e1 is not None and num[e1] < stop:
            d1, k1, b1, q1, S1 = Q.get(c, e1); left = stop - num[e1]; same = (d1 == left) & (np.abs(k1 / K - 1) < 1e-4); z = b1 - (dear - 1) * (q1 - b1) / 2; te = e1; r = rate[e1]; f1 = FEE * dear / Q.fac(c, e1)
            if same.any(): got, ex = max(float(z[same][0]), 0.) - f1, 1
            else: n = np.abs(d1 - left) == np.abs(d1 - left).min(); o = np.argsort(k1[n]); kk, zz, dn = k1[n][o], z[n][o], float(d1[n][0]); iv = swing(np.maximum(zz - par(S1, kk, r, dn / 365), .005), S1, kk, dn / 365, r); got, ex = max(float(bs(S1, K, np.interp(np.log(K / S1), np.log(kk / S1), iv), left / 365, r) + par(S1, K, r, left / 365)), 0.) - f1, 0
        else: got, ex, te = max(px[T_] * scale - K, 0.), 1, T_
        ts = np.arange(e0, te); f = F[ts, a.j]; St = px[ts] * scale; lf = stop - num[ts]; m = np.sqrt(P.swing(f, St, K, lf, 0) * P.swing(f, St, K, lf, 1)); v0 = float(swing(np.maximum(np.array(mid - par(S0, K, rate[e0], dd / 365)), .005), S0, K, dd / 365, rate[e0])); v = bs(St, K, m * v0 / m[0], lf / 365, rate[ts]) + par(St, K, rate[ts], lf / 365)
        if not np.isfinite(v).all() or not len(v): continue
        L[-1] = dict(t=e0, v=v / S0, a0=-pin / S0, a1=got / S0, w=a.w, k=a.k, j=a.j, same=ex, paid=pin / S0, dollars=pin * Q.fac(c, e0) * 100); when[-1] = (e0, te)
    return L, when


def common(B, end): C = B["C"][:end]; idx = C.index; return C, idx, facts(C), Price(), bills(idx), market(rd("_GSPC").c.reindex(idx).ffill(), rd("_SP500TR").c), np.maximum(rd("_IRX").c.reindex(idx, method="ffill").fillna(0).values, 0) / 100


def practice_c():
    B = load(); C, idx, F, P, cash, sp, rate = common(B, "2019-12-31"); cash[:"1990-01-31"] = 0; tr = table(B, "1990-02-01", "2019-12-31"); A = {"H the share": share(tr, C)} | {n: formula(tr, C, F, P, rate, **v) for n, v in KINDS.items()}; ok = [i for i in range(len(tr)) if all(p[i] for p in A.values())]; O = dict(buys=len(ok))
    for n, p in A.items(): O[n], _ = judged([p[i] for i in ok], idx, cash, sp, WIN); show(n, O[n])
    put("practice by formula", O)


def real_():
    B = load(); C, idx, F, P, cash, sp, rate = common(B, None); cash[:"2019-12-31"] = 0; tr = table(B, "2020-01-01", "2026-12-18"); Q = Quotes(B, "calls.pkl"); O = {}
    for n, v in KINDS.items():
        p, w = real_c(Q, tr, F, P, rate, **v); ok = [i for i in range(len(tr)) if p[i]]; H = held(tr, w, C); o, _ = judged([p[i] for i in ok], idx, cash, sp, NEW); h, _ = judged([H[i] for i in ok], idx, cash, sp, NEW); show(n, o); show("   the share, same evenings", h); d, _ = judged([q for q in real_c(Q, tr, F, P, rate, **v, dear=2)[0] if q], idx, cash, sp, NEW); G = gains([p[i] for i in ok], idx); GH = gains([H[i] for i in ok], idx); pd_ = np.array([p[i]["paid"] for i in ok]); O[n] = dict(call=o, share=h, double=d, buys=len(ok), paid=round(100 * float(np.median(pd_)), 2), dollars=[round(float(np.percentile([p[i]["dollars"] for i in ok], z))) for z in (10, 50, 90)], on_paid=round(100 * float(np.mean(G.g.values / 100 / pd_)), 1), years={int(y): [len(g), round(float(g.g.mean()), 2), round(float(GH.g[g.index].mean()), 2)] for y, g in G.groupby(G.day.dt.year)}); print("     paid, middle, % of the price", O[n]["paid"], "| dollars a contract", O[n]["dollars"], "| average result on the money paid, %", O[n]["on_paid"], "| double cost: a trade", d["2020-26"]["trades"]["mean"], "| by year (buys, call, share)", O[n]["years"])
    put("2020-26 real quotes", O)


if __name__ == "__main__": t0 = time.time(); dict(calls=calls, practice=practice_c, real=real_)[sys.argv[1]](); print(f"{time.time()-t0:.0f} s")
