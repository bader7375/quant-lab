"""The sums of the tab "My risk" (js/498-usorisk.js) against a second calculation written from the description alone, on made-up shares.
python3 test_usorisk.py             prices of options, the way back from a price to the swing, a whole list of promises at many moves of the market, the broker's minimum, the fall from which the broker may close everything, how far a share follows
python3 test_usorisk.py <store>     also the hundred endings (js/499-usoland.js) on the terminal's own documents: beyond every line there must be exactly 100 minus the printed figure"""
import json, math, os, subprocess, sys, tempfile, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); BAD = 0
N = lambda x: .5 * math.erfc(-x / math.sqrt(2))


def price(S, K, v, days, put):
    """what a promise is worth without interest: the average of what it costs on the last day when the share spreads by v a year"""
    if days <= 0: return max(K - S, 0) if put else max(S - K, 0)
    w = v * math.sqrt(days / 365); a = (math.log(S / K) + w * w / 2) / w; b = a - w; return K * N(-b) - S * N(-a) if put else S * N(a) - K * N(b)


def dearer(m): return float(np.interp(-m, [0, .05, .1, .2, .3], [1, 1.23, 1.61, 2.62, 3.81]))


def after(q, m):
    S = q["S"] * (1 + m) ** q["beta"]; now = price(S, q["K"], q["v"] * dearer(m), q["days"], q["put"]); end = price(S, q["K"], 1, 0, q["put"]); own = 0 if q["put"] else S - q["S"]; u = 100 * q["n"]
    need = u * (now + max(.2 * S - max(S - q["K"], 0), .1 * q["K"])) if q["put"] else 0; return u * (own + q["pay"] - now), u * (own + q["pay"] - end), need, int(S < q["K"] if q["put"] else S > q["K"])


def book(B, m): return np.array([after(q, m) for q in B]).sum(0)


def same(name, a, b, tol):
    global BAD; d = float(np.abs(np.asarray(a, float) - np.asarray(b, float)).max()); BAD += not d <= tol; print(f"  {'same ' if d <= tol else 'WRONG'} {name}: largest difference {d:.2g} (allowed {tol:g})")


r = np.random.default_rng(12); P = []
for _ in range(400): S = float(r.uniform(5, 600)); put = bool(r.integers(2)); P.append([S, S * float(1 - r.uniform(0, .3) if put else 1 + r.uniform(0, .3)), float(r.uniform(.12, 1.4)), int(r.integers(2, 90)), put])
def share(S, K, swing, beta, n, put=True, days=28): v = 1.1 * swing * math.sqrt(252); return dict(S=S, K=K, v=v, days=days, n=n, put=put, beta=beta, pay=round(price(S, K, v, days, put), 2))
B = [[share(100, 94, .012, .7, 2), share(60, 55, .017, 1.1, 3), share(180, 155, .032, 1.8, 1), share(220, 245, .02, 1.3, 1, False)]]
for _ in range(6): B.append([share(float(S := r.uniform(10, 400)), float(S * (1 - r.uniform(.02, .25))), float(r.uniform(.008, .04)), float(r.uniform(.6, 2.5)), int(r.integers(1, 5)), True, int(r.integers(3, 70))) for _ in range(int(r.integers(1, 12)))])
M = [-.4, -.3, -.22, -.2, -.13, -.1, -.05, -.02, 0, .05, .1, .2]; cash = [20000] + [float(100 * sum(q["K"] * q["n"] for q in b) * r.uniform(.15, .6)) for b in B[1:]]; av = r.normal(0, .012, 300); rc = 1.35 * av + r.normal(0, .01, 300)
with tempfile.TemporaryDirectory() as d:
    f = os.path.join(d, "q.json"); json.dump(dict(price=P, book=B, m=M, cash=cash, av=av.tolist(), rc=rc.tolist()), open(f, "w")); R = json.loads(subprocess.run(["node", os.path.join(HERE, "test_usorisk.cjs"), f] + sys.argv[1:2], capture_output=True, text=True, check=True).stdout)
print("Promises on made-up shares:"); same("400 option prices, in parts of the share's price", np.array(R["price"]) / [p[0] for p in P], [price(*p) / p[0] for p in P], 2e-7); k = [i for i, p in enumerate(P) if R["price"][i] > .002 * p[0]]; same(f"back from the price to the swing ({len(k)} prices)", [R["back"][i] for i in k], [P[i][2] for i in k], 2e-3)
W = np.array([[book(b, m) for m in M] for b in B]); G = np.array(R["book"]); [same(f"{len(B)} lists at {len(M)} moves, {n}", G[:, :, j], W[:, :, j], t) for j, (n, t) in enumerate([("result when all is closed at once, dollars", .1), ("result on the last day, dollars", .01), ("what the broker wants, dollars", .1), ("broken lines", 0)])]
same("money to buy all shares", R["full"], [sum(100 * q["n"] * q["K"] for q in b if q["put"]) for b in B], .01)
for b, c, f in zip(B, cash, R["forced"]):
    need = lambda x: book(b, -x)[2]
    if f is None: BAD += need(.6) > c
    elif f == 0: BAD += need(0) <= c
    else: BAD += abs(need(f) - c) > 5
print("  the fall from which the broker may close everything:", ["never" if f is None else round(100 * f, 1) for f in R["forced"]]); same("how far a share follows (last 250 sessions)", R["beta"], np.polyfit(av[50:], rc[50:], 1)[0], 1e-9)
if "dots" in R: D = R["dots"]; good = D["off"] <= .002 * D["n"] and D["worst"] <= 1 and not D["order"] and not D["more"] and not D["fall"]; BAD += not good; print(f"  {'same ' if good else 'WRONG'} the hundred endings of {D['shares']} shares: {D['n']} lines, {D['off']} with another count than the printed figure (largest difference {D['worst']}), {D['order']} out of order; in a hard fall {D['nf']} lines, {D['fall']} wrong")
print("ALL THE SAME" if not BAD else f"{BAD} DIFFERENT"); sys.exit(bool(BAD))
