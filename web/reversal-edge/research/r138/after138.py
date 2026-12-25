"""Round 138, after the exam, for information (promised in the plan): a choice made anew each January, and the strategies together in one account.
R138_OPEN=1 python3 after138.py   -> after138.json"""
from fear138 import *; from steer138 import share, run, market; from exam138 import account_a, fund, W
assert OPEN; D = dials(); o, c = fund("SVXY"); cash_all = bills(D.index); G = {}; idx = D["2006-07-17":"2019-12-31"].index; si = short_index(idx); half = .5 * si + .5 * bills(idx) - FEE / 252; opp = -.5 * si + .5 * bills(idx) - FEE / 252
for v in SIMPLE:                                            # one long record a version: the index of short fear futures to 2019 (as in the practice years), the real fund from 2020 (as in the exam); A6 without its opposite side in the exam years
    old, *_ = account(W * wish(D, v).reindex(idx), half, bills(idx), opposite=opp); new, _, _ = account_a(wish(D, v).clip(lower=0), o, c, bills(c.index), "2020-01-01"); G[v] = pd.concat([old, new["2020":]])
G = pd.DataFrame(G); cash = bills(G.index); O = {"january": {}}; R = []
for y in range(2020, 2027):
    s = {v: judge(G[v], cash, "2006-07-17", f"{y - 1}-12-31")["ratio"] for v in SIMPLE}; best = max(s.values()); p = next(v for v in SIMPLE if s[v] >= .9 * best); O["january"][y] = p; R.append(G[p][str(y)])
R = pd.concat(R); O["january result"] = {n: judge(R, cash, *w) for n, w in E_A.items()}; print("chosen anew each January:", O["january"], O["january result"])
sp = market(D.sp, rd("_SP500TR").c)["2020":]; cs = cash_all["2020":]; B, held, _ = run(share(D.sp, D.f, "B2")["2020":], sp, cs); A = G["A10"]["2020":].reindex(sp.index).fillna(0); mean = float(held.iloc[2:].mean()); C, *_ = run(None, sp, cs, hold=mean)
T = {"S&P 500 alone": sp, "steered S&P 500 (B2)": B, "constant share of the same size": C, "80% S&P 500, 20% bills": .8 * sp + .2 * cs, "80% S&P 500, 20% insurance seller (A10)": .8 * sp + (A - cs) + .2 * cs, "80% steered, 20% insurance seller": .8 * B + (A - cs) + .2 * cs}
O["together"] = {k: {n: judge(v, cs, *w) for n, w in E_A.items()} for k, v in T.items()}; [print(f"{k:44s}", {n: (float(j['growth']), j['fall'], float(j['ratio'])) for n, j in v.items()}) for k, v in O["together"].items()]
z = pd.DataFrame(dict(a=A - cs, s=sp - cs)); print("A10 and the S&P 500 move together:", round(z.a.corr(z.s), 2)); O["link"] = round(float(z.a.corr(z.s)), 2); json.dump(O, open(f"{HERE}/after138.json", "w"), indent=1, default=float)
# is it the insurance or only the market? all the hours the fund was held: on a day of entry only from the opening price on, on a day of exit only up to it; the S&P 500 fund (SPY) over the very same hours
_, X, T = account_a(wish(D, "A10"), o, c, bills(c.index), "2020-01-01"); R, X, T = account_a(wish(D, "A10"), o, c, bills(c.index), "2020-01-01"); q = rd("SPY"); q = q.reindex(R.index); part = {R.index[t]: (1 if u > 0 else -1) for t, u, _ in T}; was = X.shift(1).fillna(0) > 0; Z = []
for d in R.index[1:]:
    p = q.c.shift(1)[d]; new = d in part and part[d] > 0 and not was[d]; out = d in part and X[d] == 0
    if not was[d] and not new: continue
    Z.append((d, R[d] - cash_all.reindex(R.index)[d], q.c[d] / q.o[d] - 1 if new else (q.o[d] / p - 1 if out else q.c[d] / p - 1)))
Z = pd.DataFrame(Z, columns=["d", "a", "s"]).set_index("d"); O["insurance or market"] = {}
for n, (a, b) in E_A.items():
    z = Z[a:b]; b1, b0 = np.polyfit(z.s, z.a, 1); e = z.a - b1 * z.s; k = 25200 * len(z) / len(R[a:b]); O["insurance or market"][n] = dict(evenings=len(z), all_a_year=round(k * float(z.a.mean()), 2), market_part=round(k * b1 * float(z.s.mean()), 2), left=round(k * float(e.mean()), 2), t=round(nw(e.values), 1), beta=round(float(b1), 2)); print("insurance or market", n, O["insurance or market"][n])
json.dump(O, open(f"{HERE}/after138.json", "w"), indent=1, default=float)
