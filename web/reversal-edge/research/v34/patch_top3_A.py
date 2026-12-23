"""Patch daily/top3.py for the named Z score strategies (2026-12-04: Bader strategy saved, Strategy A live). Usage: python3 patch_top3_A.py <top3.py>
Works on the live copy (no Hold Edge column) and on the repo copy (with the Hold Edge column of commit 0ecef1b)."""
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:100], s.count(old)); s = s.replace(old, new)

rep('''    PLAN = SET["plan"]; KIND = "Z" if PLAN == "Z" else "A"
    msv = float(MS[i])''', '''    PLAN = SET["plan"]; KIND = "Z" if PLAN == "Z" else "A"
    STR = SET["strategies"][SET["strategy"]] if KIND == "Z" else None             # 2026-12-04: named Z score strategies (Bader strategy, Strategy A)
    NSL = int(STR["slots"]) if STR else PB_SLOTS; PDAY = (STR or {}).get("per_day")
    msv = float(MS[i])''')
rep('''    psz = SET["z_size"] if KIND == "Z" else SET["mr_size"]; mrsz = f"{100 * psz:.0f}%"; lab = "Z score" if KIND == "Z" else "Market returned"
    ST = PB.state(loss=True, week_complete=bool(wk_ok), start=SET["plan_start"] or None, kind=KIND)
    REC = PB.record(kind=KIND, w=psz) if PLAN in ("A", "Z") else None             # round 71: the record recomputed from the data on every run''',
'''    psz = SET["z_size"] if KIND == "Z" else SET["mr_size"]; mrsz = f"{100 * psz:g}%"; lab = "Z score" if KIND == "Z" else "Market returned"
    ST = (PB.state_live(SET, loss=True, week_complete=bool(wk_ok)) if KIND == "Z" else
          PB.state(loss=True, week_complete=bool(wk_ok), start=SET["plan_start"] or None, kind=KIND))   # Z: the strategy periods (positions keep their size)
    REC = (PB.record_s(STR) if KIND == "Z" else PB.record(kind=KIND, w=psz)) if PLAN in ("A", "Z") else None   # round 71: the record recomputed from the data on every run
    ZFS = PB.touches(STR["zline"], STR["wline"])[0] if KIND == "Z" else ZFIRST    # daily touches at the current strategy's line (weekly otherwise)
    SNAMES = {k: v["name"] for k, v in SET["strategies"].items()}
    sdesc = lambda S_: (f"{int(S_['slots'])} positions of {100 * float(S_['size']):g}%" + (f", at most {S_['per_day']} new buys a day" if S_.get("per_day") else "")
                        + f", stretch-Z lines {S_['zline']:.2f} daily / {S_['wline']:.2f} weekly")''')
rep('''    L = [f"**Saudi {dict(A='plan A list', Z='Z score list').get(PLAN, 'top 3')} for''', '''    L = [f"**Saudi {dict(A='plan A list', Z='Z score list · ' + STR['name'] if STR else 'Z score list').get(PLAN, 'top 3')} for''')
rep('''    elif PLAN == "Z":
        L += ["", f"**Your plan: Z score** (stretch Z with ML): buy the **Z score** signals, **{mrsz} of the account each**, at most 5 at once (most volatile first), "
                  "hold 40 sessions, no stop. Keep idle money in a SAR money-market fund. ML leaders and breakouts are shown at the end for reference only. "
                  f"Tested on the whole account (idle money at T-bill interest, recomputed today): {REC['acct']}."]''',
'''    elif PLAN == "Z":
        L += ["", f"**Your plan: {STR['name']}** (Z score: stretch Z with ML): buy the **Z score** signals, **{mrsz} of the account each**, at most {NSL} at once"
                  + (f" and at most {PDAY} new buys a day" if PDAY else "") + " (most volatile first), "
                  "hold 40 sessions, no stop. Keep idle money in a SAR money-market fund. ML leaders and breakouts are shown at the end for reference only. "
                  f"Tested on the whole account (idle money at T-bill interest, recomputed today): {REC['acct']}."]
        _per = SET["periods"]
        if len(_per) > 1:
            _f = pd.Timestamp(_per[-1][1]); _prev = SNAMES.get(_per[-2][0], _per[-2][0])
            L += ["", f"**{STR['name']} since the {fmt_d(_f)} close** (first buys at the {fmt_d(_f + BD)} open); before that the {_prev}. "
                      "Positions bought before the switch keep their size until their own sale."]
        L += ["", "Saved strategies (switch back any time): " + " · ".join(f"**{v['name']}**{' (live)' if k == SET['strategy'] else ''}: {sdesc(v)}" for k, v in SET["strategies"].items()) + "."]''')
rep('''        else: L += ["", "**Z score signals** (first close at stretch Z -2.62 daily / -2.08 weekly, ML rank 50%+, market model positive, market momentum -1.18 or lower, "
                    "profitable company; at most 5 positions, most volatile first)"] + (["", turn + " For the Z score plan this is context only."] if turn else [])''',
'''        else: L += ["", f"**Z score signals** (first close at stretch Z {STR['zline']:.2f} daily / {STR['wline']:.2f} weekly, ML rank 50%+, market model positive, market momentum -1.18 or lower, "
                    f"profitable company; at most {NSL} positions" + (f", at most {PDAY} new buys a day" if PDAY else "") + ", most volatile first)"] + (["", turn + " For the Z score plan this is context only."] if turn else [])''')
rep('''        L += ["", f"Plan book: **{len(keep)} of {PB.SLOTS} slots in use**, {ST['free']} free" + (f" (your plan started on {fdt(SET['plan_start'])})" if SET["plan_start"] else "") + "."]''',
'''        _used = ST.get("used", len(keep)); _old = [r for r in keep.itertuples() if abs(getattr(r, "w", psz) - psz) > 1e-9]
        L += ["", f"Plan book: **{_used:g} of {NSL} slots in use**, {ST['free']} free" + (f" (your plan started on {fdt(SET['plan_start'])})" if SET["plan_start"] else "") + "."
              + ("".join(f" {cols[r.j]} was bought at {100 * r.w:g}% ({SNAMES.get(r.strat, r.strat)}), so it counts as {r.w / psz:g} slots." for r in _old) if _old else "")]''')
# the Held table: a Size column (live copy, then the repo copy with Hold Edge)
if '| Held | Bought at the open of | Entry | Last close | So far | Hold Edge | Sell at the open of |' in s:
    rep('''            L += ["", "| Held | Bought at the open of | Entry | Last close | So far | Hold Edge | Sell at the open of |", "|---|---|---|---|---|---|---|"]''',
        '''            L += ["", "| Held | Size | Bought at the open of | Entry | Last close | So far | Hold Edge | Sell at the open of |", "|---|---|---|---|---|---|---|---|"]''')
    rep('''                e = Of[r.d1, r.j]; L.append(f"| **{cols[r.j]}** {nm.get(cols[r.j], '')[:24]} | {fmt_d(dates[r.d1])} | {e:.2f} | {Cl[i, r.j]:.2f} | {pc(Cl[i, r.j] / e - 1)} | {_hc(r)} | {fmt_d(day + (r.xo - T_) * BD)} |")''',
        '''                e = Of[r.d1, r.j]; L.append(f"| **{cols[r.j]}** {nm.get(cols[r.j], '')[:24]} | {_szc(r)} | {fmt_d(dates[r.d1])} | {e:.2f} | {Cl[i, r.j]:.2f} | {pc(Cl[i, r.j] / e - 1)} | {_hc(r)} | {fmt_d(day + (r.xo - T_) * BD)} |")''')
else:
    rep('''            L += ["", "| Held | Bought at the open of | Entry | Last close | So far | Sell at the open of |", "|---|---|---|---|---|---|"]''',
        '''            L += ["", "| Held | Size | Bought at the open of | Entry | Last close | So far | Sell at the open of |", "|---|---|---|---|---|---|---|"]''')
    rep('''                e = Of[r.d1, r.j]; L.append(f"| **{cols[r.j]}** {nm.get(cols[r.j], '')[:24]} | {fmt_d(dates[r.d1])} | {e:.2f} | {Cl[i, r.j]:.2f} | {pc(Cl[i, r.j] / e - 1)} | {fmt_d(day + (r.xo - T_) * BD)} |")''',
        '''                e = Of[r.d1, r.j]; L.append(f"| **{cols[r.j]}** {nm.get(cols[r.j], '')[:24]} | {_szc(r)} | {fmt_d(dates[r.d1])} | {e:.2f} | {Cl[i, r.j]:.2f} | {pc(Cl[i, r.j] / e - 1)} | {fmt_d(day + (r.xo - T_) * BD)} |")''')
rep('''        keep, due_p = ST["keep"], ST["due"]; tierk = 1 if KIND == "Z" else 4''',
'''        keep, due_p = ST["keep"], ST["due"]; tierk = 1 if KIND == "Z" else 4
        _szc = lambda r: f"{100 * getattr(r, 'w', psz):g}%" + (f" ({SNAMES.get(r.strat, r.strat)})" if KIND == "Z" and getattr(r, "strat", SET.get("strategy")) != SET.get("strategy") else "")''')
rep('''        buys = [j for j, a in ST["new"] if a == "buy"]; nos = [j for j, a in ST["new"] if a == "noslot"]; wait = [j for j, a in ST["new"] if a == "wait"]; held_back = [j for j, a in ST["new"] if a == "rule"]''',
'''        buys = [j for j, a in ST["new"] if a == "buy"]; nos = [j for j, a in ST["new"] if a == "noslot"]; wait = [j for j, a in ST["new"] if a == "wait"]; held_back = [j for j, a in ST["new"] if a == "rule"]
        held_new = [j for j, a in ST["new"] if a == "held"]                           # a new signal in a stock still held from before the switch''')
rep('''                s_ = cols[j]; wk_ = not ZFIRST[i, j]''', '''                s_ = cols[j]; wk_ = not ZFS[i, j]''')
rep('''        if nos: L += ["", f"Not bought, no free slot ({PB.SLOTS} positions is the tested limit): " + ", ".join(nmj(j) for j in nos) + "."]
        if held_back: L += ["", "Not bought, held back by the plan's own limits: " + ", ".join(nmj(j) for j in held_back) + "."]''',
'''        if nos: L += ["", f"Not bought, no free slot ({NSL} positions is the tested limit): " + ", ".join(nmj(j) for j in nos) + "."]
        if held_back: L += ["", (f"Not bought, at most {PDAY} new buys a day ({STR['name']}; the most volatile were taken): " if KIND == "Z" and PDAY else
                                 "Not bought, held back by the plan's own limits: ") + ", ".join(nmj(j) for j in held_back) + "."]
        if held_new: L += ["", "Signal in a stock you already hold: keep it, no second buy: " + ", ".join(nmj(j) for j in held_new) + "."]''')
rep('''            L += ["", f"Plan record as traded (5 slots, most volatile first): {REC['trades']}. Trades in every year since 2014 (1 to 10 a year). About 3 in 10 trades lose. "
                  "Round 71 tested 8 more stretch-style indicators (own, sector, overnight, panic, liquidity shock, limit-down, breadth, oil): none improved the plan."]''',
'''            L += ["", f"Plan record as traded ({NSL} slots of {mrsz}" + (f", at most {PDAY} new buys a day" if PDAY else "") + f", most volatile first): {REC['trades']}. "
                  + ("Trades in every year since 2014 (1 to 10 a year). About 3 in 10 trades lose. Round 71 tested 8 more stretch-style indicators (own, sector, "
                     "overnight, panic, liquidity shock, limit-down, breadth, oil): none improved the plan." if SET["strategy"] == "bader" else
                     "Round 88 compared it with the Bader strategy: a lower worst drawdown in 2013-19, 2020-26 and 2004-12 and about twice the trades, "
                     "for about 0.6 points a year less growth in 2020-26 (fast rebounds favour buying everything on the first day).")]''')
rep('''          + (f"; your plan: at most 5 {lab} positions of {mrsz} (at most {5 * 100 * psz:.0f}% of the account in stocks), the rest in the money-market fund." if PLAN in ("A", "Z") else''',
'''          + (f"; your plan: at most {NSL} {lab} positions of {mrsz} (at most {NSL * 100 * psz:g}% of the account in stocks), the rest in the money-market fund." if PLAN in ("A", "Z") else''')
# PB is imported inside live(); the slot count for plan A comes from the plan book module
rep('''from opt7 import settings as _o7s''', '''from opt7 import settings as _o7s
PB_SLOTS = 5                                                                  # plan A (Market returned): 5 slots''')
open(p, "w").write(s); print("patched", p)
