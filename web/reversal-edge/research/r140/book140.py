"""Round 140: the books. practice() = 1990-2019 by formula, every version; exam(V) = 2020-26 with real quotes. Called through turn140.py."""
from turn140 import *
VER = {"H": None, "P0": dict(x=1.), "P5": dict(x=.95), "P0e": dict(x=1., end=1), "P5e": dict(x=.95, end=1), "L0": dict(x=1., low=.10), "L0e": dict(x=1., low=.10, end=1)}


def account(pos, idx, cash, size=1.):
    """pos: dicts t (session in), v (worth of the position on the evenings from t on, for each 1 of the share's price at t), a0, a1 (money in or out at the start and the end), w. The share's price at t x number = w x the account. Waiting money in bills. -> daily value, money promised or used."""
    T = len(idx); inn, out = {}, {}; [inn.setdefault(p["t"], []).append(k) for k, p in enumerate(pos)]; [out.setdefault(p["t"] + len(p["v"]), []).append(k) for k, p in enumerate(pos)]; C, E, U, live, M, i = 1., np.ones(T), np.zeros(T), set(), {}, cash.values
    for t in range(T):
        C *= 1 + i[t]
        for k in out.get(t, ()):
            if k in live: C += M[k] * pos[k]["a1"]; live.remove(k)
        e = C + sum(M[k] * pos[k]["v"][t - pos[k]["t"]] for k in live)
        for k in inn.get(t, ()): M[k] = size * pos[k]["w"] * e; C += M[k] * pos[k]["a0"]; live.add(k)
        E[t] = C + sum(M[k] * pos[k]["v"][t - pos[k]["t"]] for k in live); U[t] = sum(M[k] for k in live) / E[t]
    return pd.Series(E, idx), pd.Series(U, idx)


def flat(tr, last): n = last - tr.t.values; r = np.repeat(np.arange(len(tr)), n); return r, tr.t.values[r] + np.arange(len(r)) - np.repeat(np.cumsum(n) - n, n), n


def share(tr, C):
    """H: the share itself, from the evening of the buy to the evening of the sale."""
    c = C.ffill().values; L = []
    for a in tr.itertuples(): s = c[a.t:a.u + 1, a.j] / c[a.t, a.j]; L.append(dict(t=a.t, v=s[:-1], a0=-1 - COST / 2, a1=float(s[-1]) * (1 - COST / 2), w=a.w, k=a.k))
    return L


def by_formula(tr, C, F, P, rate, x=1., low=0., end=0, days=30, fee=FEE / 60, bill=True, dear=1):
    """puts sold at the formula's bid on the evening t; strike x times the price; bought back at the formula's ask on the evening u, or held to the end."""
    c = C.ffill().values; idx = C.index; stop = np.array([int(idx.searchsorted(idx[t] + pd.Timedelta(days=days), side="right")) - 1 for t in tr.t]); u = np.minimum(np.where(end, len(idx), tr.u.values), stop); r, s, n = flat(tr, u); j = tr.j.values; S0 = c[tr.t.values, j]; day = idx.values.astype("datetime64[D]").astype(int); ends = day[tr.t.values] + days
    def leg(K, sold):
        a, b = (0, 1) if sold else (1, 0); v0 = P.swing(F[tr.t.values, j], S0, K, days, a); v0m = np.sqrt(P.swing(F[tr.t.values, j], S0, K, days, 0) * P.swing(F[tr.t.values, j], S0, K, days, 1)); p0 = bs(S0, K, v0m + (v0 - v0m) * dear, days / 365, rate[tr.t.values]); left = ends[r] - day[s]; f = F[s, j[r]]; S = c[s, j[r]]; vm = np.sqrt(P.swing(f, S, K[r], left, 0) * P.swing(f, S, K[r], left, 1)); w = bs(S, K[r], vm, left / 365, rate[s])
        Su = c[u, j]; lu = ends - day[u]; vb = P.swing(F[u, j], Su, K, lu, b); vm2 = np.sqrt(P.swing(F[u, j], Su, K, lu, 0) * P.swing(F[u, j], Su, K, lu, 1)); p1 = np.where(u >= stop, np.maximum(K - Su, 0.), bs(Su, K, vm2 + (vb - vm2) * dear, np.maximum(lu, 0) / 365, rate[u])); return p0 / S0, w / S0[r], p1 / S0, u >= stop
    p0, w, p1, e = leg(x * S0, True); a0, v, a1 = p0 - fee * dear, -w, -(p1 + np.where(e, 0., fee * dear))
    if low: q0, y, q1, e = leg((x - low) * S0, False); a0, v, a1 = a0 - q0 - fee * dear, v + y, a1 + q1 - np.where(e, 0., fee * dear)
    cut = np.r_[0, np.cumsum(n)]; ok = np.isfinite(a0 + a1) & np.array([np.isfinite(v[cut[i]:cut[i + 1]]).all() for i in range(len(tr))]) & (a0 > 0); return [dict(t=int(a.t), v=v[cut[i]:cut[i + 1]], a0=float(a0[i]), a1=float(a1[i]), w=a.w, k=a.k, j=a.j) if ok[i] else None for i, a in enumerate(tr.itertuples())]


def gains(pos, idx): return pd.DataFrame(dict(day=[idx[p["t"]] for p in pos], g=[100 * (p["a0"] + p["a1"]) for p in pos], w=[p["w"] for p in pos], k=[p["k"] for p in pos]))


def many(G, a, b):
    """gain a trade; t over the evenings on which something was sold (a day counts once)."""
    q = G[(G.day >= a) & (G.day <= b)]
    if len(q) < 10: return dict(n=len(q))
    d = q.groupby("day").g.mean(); return dict(n=len(q), mean=round(float(q.g.mean()), 2), t=round(nw(d.values, 5), 1), won=round(100 * float((q.g > 0).mean())), worst=round(float(q.g.min()), 1), best=round(float(q.g.max()), 1))


def judged(pos, idx, cash, sp, W, size=1.):
    E, U = account(pos, idx, cash, size); R = E.pct_change().fillna(0); G = gains(pos, idx); return {n: judge(R, cash, *w) | dict(sp=same_fall(R, cash, sp, *w), trades=many(G, *w), used=round(100 * float(U[w[0]:w[1]].mean()), 1)) for n, w in W.items()}, E


def show(nm, o): print(f"{nm:30s} " + " | ".join(f"{n}: {q['growth']:+5.1f}/{q['fall']:4.1f} above bills {q['above']:+5.2f} (t {q['t']}) per point {q['ratio']:+.2f}, S&P same fall {q['sp']['growth']:+.1f}; a trade {q['trades'].get('mean')} ({q['trades'].get('t')}), won {q['trades'].get('won')}, worst {q['trades'].get('worst')}, {q['trades']['n']} trades" for n, q in o.items()))


def table(B, a, b):
    """the rule's buys between two days: session in, session out, share, size."""
    idx = B["C"].index; t = B["trades"]; t = t[(t.buy >= a) & (t.out <= b) & t.out.notna()]; q = pd.DataFrame(dict(t=idx.searchsorted(t.buy), u=idx.searchsorted(t.out), j=t.j.values, w=t.w.values, k=t.k.values)); return q[q.u > q.t].reset_index(drop=True)


def practice():
    B = load(); C = B["C"][:"2019-12-31"]; idx = C.index; F = facts(C); P = Price(); cash = bills(idx); cash[:"1990-01-31"] = 0; sp = market(rd("_GSPC").c.reindex(idx).ffill(), rd("_SP500TR").c); rate = np.maximum(rd("_IRX").c.reindex(idx, method="ffill").fillna(0).values, 0) / 100; tr = table(B, "1990-02-01", "2019-12-31"); O = dict(trades=len(tr)); po = {}
    mk = lambda **q: by_formula(tr, C, F, P, rate, **q)
    A = {n: (share(tr, C) if v is None else mk(**v)) for n, v in VER.items()}; ok = [i for i in range(len(tr)) if all(A[n][i] for n in A)]; print(len(tr), "buys of the rule 1990-2019;", len(ok), "with everything known")
    for n in A: pos = [A[n][i] for i in ok]; O[n], _ = judged(pos, idx, cash, sp, WIN); show(n, O[n]); O[n]["score"] = round(min(O[n][w]["ratio"] for w in WIN), 3)
    print("scores (the lowest of the three windows):", {n: O[n]["score"] for n in A}); best = max((n for n in A if n != "H"), key=lambda n: O[n]["score"]); wins = [w for w in WIN if O[best][w]["ratio"] > O["H"][w]["ratio"]]; gate = all(O[best][w]["above"] > 0 for w in WIN) and len(wins) >= 2; O["best"], O["better than the share in"], O["gate"] = best, wins, bool(gate); print("best:", best, "| more for each point of fall than the share in", wins, "| gate", "passed" if gate else "NOT passed")
    # for information: halves, costs, size by the swing, the VIX
    x = VER[best]
    for nm, p in (("H", A["H"]), (best, A[best]), (best + ", double cost", mk(**x, dear=2))):
        for h, hn in ((None, ""), (0, " calm buys"), (1, " bad-weather buys")):
            if h is None and nm in ("H", best): continue
            pos = [p[i] for i in ok if p[i] and (h is None or tr.k[i] == h)]; O[nm + hn], _ = judged(pos, idx, cash, sp, WIN); show(nm + hn, O[nm + hn])
    s = np.exp(F[..., 1:4].mean(-1)); med = np.array([np.nanmedian(s[t][B["el"].values[t]]) for t in range(len(idx))]); med = pd.Series(med).rolling(750, min_periods=250).median().values
    for nm in ("H", best): pos = [dict(A[nm][i], w=A[nm][i]["w"] * float(np.clip(med[tr.t[i]] / s[tr.t[i], tr.j[i]], .33, 1.5))) for i in ok if np.isfinite(med[tr.t[i]])]; O[nm + ", equal risk"], _ = judged(pos, idx, cash, sp, WIN); show(nm + ", equal risk", O[nm + ", equal risk"])
    v = rd("_VIX").c.reindex(idx).ffill().values; O["by VIX"] = {}
    for lo, hi in ((0, 15), (15, 20), (20, 30), (30, 99)): m = [i for i in ok if lo <= v[max(tr.t[i] - 1, 0)] < hi]; O["by VIX"][f"{lo}-{hi}"] = {n: many(gains([A[n][i] for i in m], idx), "1990", "2019-12-31") for n in ("H", "P0", best)}; print("VIX", lo, "to", hi, O["by VIX"][f"{lo}-{hi}"])
    json.dump(O, open(f"{HERE}/practice140.json", "w"), indent=0, default=float)


# ---- 2020-26 with real quotes. The practice years said "buy the share", so this is a picture for information, not an exam.
class Quotes:
    def __init__(s, B, file="puts.pkl"):
        import world137 as W; s.B = B; D = pd.read_pickle(f"{OUT}/{file}"); D["code"] = D.sym.cat.codes.astype(int); D = D.sort_values(["day", "code"], kind="stable").reset_index(drop=True); idx = B["C"].index; t = idx.searchsorted(D.day.values); s.cats = list(D.sym.cat.categories); key = t * 1000 + D.code.values; u, a = np.unique(key, return_index=True); s.at = dict(zip(u.tolist(), zip(a.tolist(), np.r_[a[1:], len(D)].tolist())))
        s.days, s.k, s.bid, s.ask, s.S = (D[c].values.astype(float) for c in ("days", "k", "bid", "ask", "S")); s.nights = {}; [s.nights.setdefault(k % 1000, []).append(k // 1000) for k in u.tolist()]; s.sp = W.splits(); s.idx = idx; s.names = names_of(B); s.num = idx.values.astype("datetime64[D]").astype(int); s.fc = {}
        px = pickle.load(open(f"{TOP}/r137/px.pkl", "rb"))["px"]; s.px = px.reindex(idx)
        import world111 as W1; a, b = W1.files(); s.files = {**a, **b}; s.read = W1.read
    def price(s, n):
        if n not in s.px: s.px[n] = s.read((n, s.files[n]))[1].close.reindex(s.idx)
        return s.px[n].ffill(limit=10).values
    def fac(s, c, t):
        if (c, t) not in s.fc: s.fc[c, t] = float(np.prod([r for d, r in s.sp.get(s.cats[c], []) if d > s.idx[t]]))
        return s.fc[c, t]
    def code(s, n, t): q = s.names.get((n, str(s.idx[t].year))); return s.cats.index(q) if q in s.cats else None
    def after(s, c, t, most, late=0): e = [x for x in s.nights.get(c, []) if t <= x <= t + most]; return e[late] if len(e) > late else None
    def get(s, c, t): a, b = s.at[t * 1000 + c]; f = s.fac(c, t); return s.days[a:b], s.k[a:b] / f, s.bid[a:b] / f, s.ask[a:b] / f, s.S[a] / f


def real(Q, tr, F, P, rate, x=1., low=0., end=0, near=(30, 20, 45), late=0, dear=1):
    """the same trades at real bids and asks. -> positions (None where the source has no fitting quote), the evenings used, why others are missing."""
    L, when, why = [], [], {}; names = list(Q.B["C"].columns); no = lambda w: (why.__setitem__(w, why.get(w, 0) + 1), L.append(None), when.append(None))
    for a in tr.itertuples():
        c = Q.code(names[a.j], a.t); e0 = None if c is None else Q.after(c, a.t, 4, late)
        if e0 is None: no("no quotes at the buy"); continue
        d, k, b, q, S0 = Q.get(c, e0); px = Q.price(names[a.j]); g = (d >= near[1]) & (d <= near[2]) & (np.abs(k / S0 - x) <= .025 + 1e-9) & (b > 0)
        if not g.any(): no("no such put"); continue
        dd = min(set(d[g]), key=lambda v: (abs(v - near[0]), v)); g &= d == dd; i = np.flatnonzero(g)[int(np.argmin(np.abs(k[g] / S0 - x).round(6)))]; K, pin = k[i], b[i] - (dear - 1) * (q[i] - b[i]) / 2 - FEE * dear / Q.fac(c, e0); mid = (b[i] + q[i]) / 2; K2 = None
        if low:
            h = (d == dd) & (np.abs(k / S0 - (K / S0 - low)) <= .025 + 1e-9) & (q > 0)
            if not h.any(): no("no second put"); continue
            m = np.flatnonzero(h)[int(np.argmin(np.abs(k[h] - (K - low * S0)).round(6)))]; K2, q2 = k[m], q[m] + (dear - 1) * (q[m] - b[m]) / 2 + FEE * dear / Q.fac(c, e0); mid2 = (b[m] + q[m]) / 2
        num = Q.num; stop = num[e0] + int(dd); T_ = int(np.searchsorted(num, stop, side="right")) - 1; T_ = min(T_, len(num) - 1)
        if stop > num[-1] and end: no("not ended yet"); continue
        e1 = None if end else Q.after(c, max(a.u, e0 + 1), 7, late); scale = S0 / px[e0]
        if not np.isfinite(scale): no("no price"); continue
        def out(K, side):
            """money to pay (side 1, ask) or got (side 0, bid) for the contract on the evening e1."""
            d1, k1, b1, a1, S1 = Q.get(c, e1); left = stop - num[e1]; same = (d1 == left) & (np.abs(k1 / K - 1) < 1e-4); z = (a1 if side else b1) + (dear - 1) * (1 if side else -1) * (a1 - b1) / 2
            if same.any(): return max(float(z[same][0]), 0.) + (1 if side else -1) * FEE * dear / Q.fac(c, e1), S1, 1
            near_ = np.abs(d1 - left) == np.abs(d1 - left).min(); o = np.argsort(k1[near_]); kk, zz, dn = k1[near_][o], z[near_][o], float(d1[near_][0]); r = rate[e1]; iv = swing(np.maximum(zz, .005), S1, kk, dn / 365, r); return float(bs(S1, K, np.interp(np.log(K / S1), np.log(kk / S1), iv), left / 365, r)) + (1 if side else -1) * FEE * dear / Q.fac(c, e1), S1, 0
        if e1 is not None and num[e1] < stop and e1 < T_ + 1: pay, S1, same = out(K, 1); got = out(K2, 0)[0] if low else 0.; te = e1
        else: ST = px[T_] * scale; pay, got, S1, same, te = max(K - ST, 0.), (max(K2 - ST, 0.) if low else 0.), ST, 1, T_
        ts = np.arange(e0, te); f = F[ts, a.j]; St = px[ts] * scale; lf = stop - num[ts]
        def worth(K, mid): m = np.sqrt(P.swing(f, St, K, lf, 0) * P.swing(f, St, K, lf, 1)); v0 = float(swing(np.array(mid), S0, K, dd / 365, rate[e0])); return bs(St, K, m * v0 / m[0], lf / 365, rate[ts])
        v = -worth(K, mid) + (worth(K2, mid2) if low else 0.); a0 = pin - (q2 if low else 0.)
        if a0 <= 0 or not np.isfinite(v).all(): no("nothing to earn" if a0 <= 0 else "no price on the way"); continue
        L.append(dict(t=e0, v=v / S0, a0=a0 / S0, a1=(got - pay) / S0, w=a.w, k=a.k, j=a.j, same=same, dollars=K * Q.fac(c, e0) * 100, paid=(pin / S0))); when.append((e0, te if end else (e1 if e1 is not None else a.u)))
    return L, when, why


def held(tr, when, C):
    """H on the same evenings."""
    c = C.ffill().values; L = []
    for a, w in zip(tr.itertuples(), when):
        if w is None: L.append(None); continue
        s = c[w[0]:w[1] + 1, a.j] / c[w[0], a.j]; L.append(dict(t=w[0], v=s[:-1], a0=-1 - COST / 2, a1=float(s[-1]) * (1 - COST / 2), w=a.w, k=a.k))
    return L


def info():
    B = load(); C = B["C"]; idx = C.index; F = facts(C); P = Price(); cash = bills(idx); cash[:"2019-12-31"] = 0; sp = market(rd("_GSPC").c.reindex(idx).ffill(), rd("_SP500TR").c); rate = np.maximum(rd("_IRX").c.reindex(idx, method="ffill").fillna(0).values, 0) / 100; tr = table(B, "2020-01-01", "2026-12-18"); Q = Quotes(B); O = dict(buys=len(tr)); A, when = {}, {}; t0 = time.time()
    for n, v in VER.items():
        if v is None: continue
        A[n], when[n], why = real(Q, tr, F, P, rate, **v); O[n + " missing"] = why; print(n, sum(p is not None for p in A[n]), "of", len(tr), "buys; missing:", why, "| the very same contract at the end:", round(100 * np.mean([p["same"] for p in A[n] if p])), "of 100", f"| {time.time()-t0:.0f} s")
    ok = [i for i in range(len(tr)) if all(A[n][i] for n in A)]; print(len(ok), "buys with every version"); H = held(tr, when["P0"], C); full_ = share(tr, C); O["same buys"] = len(ok)
    for n, p in (("H, all buys", full_), ("H", H), *A.items()): pos = [p[i] for i in (range(len(tr)) if n == "H, all buys" else ok)]; O[n], _ = judged(pos, idx, cash, sp, NEW); show(n, O[n])
    for n in ("P0, late", "P0, double cost"): p, w, _ = real(Q, tr, F, P, rate, x=1., **(dict(late=1) if "late" in n else dict(dear=2))); O[n], _ = judged([p[i] for i in ok if p[i]], idx, cash, sp, NEW); show(n, O[n])
    for h, hn in ((0, "calm buys"), (1, "bad-weather buys")):
        for n, p in (("H", H), ("P0", A["P0"])): O[f"{n} {hn}"], _ = judged([p[i] for i in ok if tr.k[i] == h], idx, cash, sp, NEW); show(f"{n} {hn}", O[f"{n} {hn}"])
    G = gains([A["P0"][i] for i in ok], idx); GH = gains([H[i] for i in ok], idx); O["years"] = {int(y): [len(g), round(float(g.g.mean()), 2), round(float(GH.g[g.index].mean()), 2)] for y, g in G.groupby(G.day.dt.year)}; print("a trade by year: puts at the price, the share", O["years"]); O["dollars"] = [round(float(np.percentile([A["P0"][i]["dollars"] for i in ok], q))) for q in (10, 50, 90)]; O["paid"] = round(100 * float(np.median([A["P0"][i]["paid"] for i in ok])), 2); print("dollars set aside for one contract (10th, middle, 90th)", O["dollars"], "| paid for the put, middle, % of the price", O["paid"])
    q = by_formula(tr.loc[ok].reset_index(drop=True), C, F, P, rate, x=1.); g1 = np.array([100 * (p["a0"] + p["a1"]) if p else np.nan for p in q]); g2 = G.g.values; m = np.isfinite(g1); O["formula"] = dict(formula=round(float(g1[m].mean()), 2), real=round(float(g2[m].mean()), 2), link=round(float(np.corrcoef(g1[m], g2[m])[0, 1]), 2)); print("the same trades by formula and by real quotes, a trade:", O["formula"]); json.dump(O, open(f"{HERE}/info140.json", "w"), indent=0, default=float)
