"""Patch daily/planbook.py with the decision log (2026-12-23, the user: "Build decision log"). Usage: python3 patch_planbook_log.py <planbook.py>
state_live() keeps its replay (now state_replay) and, at the last close, takes the held positions from daily/decisions.json instead."""
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:90], s.count(old)); s = s.replace(old, new)
rep('''def state_live(SET, loss=True, week_complete=True, at=None):
    """state() for the strategy periods: the same keys, plus the current strategy (S, key), positions with their size (column w),
    slots used (money held / current size) and free slots under the current strategy."""''',
'''def state_replay(SET, loss=True, week_complete=True, at=None):
    """state() for the strategy periods: the same keys, plus the current strategy (S, key), positions with their size (column w),
    slots used (money held / current size) and free slots under the current strategy. Every position comes from the replay of the data."""''')
rep('''def record_s(S_, loss=True):''', '''# ---------------------------------------------------------------- decision log (2026-12-23, the user: "Build decision log")
# Round 77 found that data revisions flip a few past signals (6004, 4321, then 6010, a real buy, dropped out on 22 Dec), so the replay
# could add positions the list never showed or drop ones it did. The log keeps one entry per buy the list showed: the buy is at the
# open after the signal close, the sale at the open `hold` sessions later. The last list before the open counts (the 06:42 morning
# list replaces the 16:41 one); after that open the entry is fixed. Held positions, free slots and the daily cap come from the log.
LOGF = os.path.join(H, "decisions.json")
def load_log(path=None):
    p = path or LOGF
    return json.load(open(p)) if os.path.exists(p) else None
def save_log(LG, path=None):
    p = path or LOGF; tmp = p + ".tmp"
    with open(tmp, "w") as fh: fh.write(json.dumps(LG, indent=1, ensure_ascii=False) + "\\n")
    os.replace(tmp, p)
def log_positions(LG, i):
    """the log's positions held into the open after close i (bought at an open up to close i, sale at a later open)."""
    n = i + 1; cix = {str(c): k for k, c in enumerate(cols)}; rows = []; miss = []
    for p in LG.get("positions", []):
        j = cix.get(str(p["sym"]))
        if j is None: miss.append(str(p["sym"])); continue
        k = int(np.searchsorted(dates.values, np.datetime64(pd.Timestamp(p["signal"])), side="right")) - 1   # the signal close (or the session before)
        d1 = k + 1; xo = d1 + int(p.get("hold", HOLD))
        if k < 0 or d1 > i or xo < n: continue
        rows.append((k, j, d1, xo, xo, 0, k, str(p.get("strat", "")), float(p["w"]), np.nan, True, "log", str(p.get("src", ""))))
    df = pd.DataFrame(rows, columns=["i", "j", "d1", "ex", "xo", "nr", "il", "strat", "w", "fill", "taken", "why", "src"])
    return df.astype({c: int for c in ("i", "j", "d1", "ex", "xo", "nr", "il")}), miss
def apply_log(ST, LG, now=None):
    """state_replay() result -> the same keys with the log's positions; this close's signals are allocated against them (money limit,
    daily cap, a held stock is not bought again) and this close's buys replace the log's earlier entries for the same close.
    LG is changed in place (the caller saves it). After a machine reset (PB_BOOT=1) the log comes from the repo copy: buys after its
    last close are unknown, so the replay's buys for those closes are added and flagged for a check."""
    i = ST["i"]; n = i + 1; key = ST["key"]; S_ = ST["S"]; SH, SIG, blocked = ST["SH"], ST["SIG"], ST["blocked"]; sig_d = str(dates[i].date())
    sz = float(S_["size"]); cap = float(S_["slots"]) * sz; pdy = int(S_.get("per_day") or 0); thr = LG.get("through"); gap = []
    if os.environ.get("PB_BOOT") == "1" and thr and pd.Timestamp(thr) < dates[i - 1]:
        have = {(str(p["sym"]), str(p["signal"])) for p in LG["positions"]}; G = ST["PLn"]; G = G[G.taken & (G.i < i)]; G = G[dates[G.i.values.astype(int)] > pd.Timestamp(thr)]
        for r in G.itertuples():
            k_ = (str(cols[int(r.j)]), str(dates[int(r.i)].date()))
            if k_ not in have: LG["positions"].append(dict(sym=k_[0], signal=k_[1], w=float(r.w), strat=str(r.strat), hold=HOLD, src="replay after a machine reset: check")); gap.append(k_[0])
    LG["positions"] = [p for p in LG["positions"] if str(p["signal"]) != sig_d]       # this close's buys are recomputed below
    pos, miss = log_positions(LG, i); due = pos[pos.xo == n]; keep = pos[pos.xo > n]
    money = float(keep.w.sum()); used = round(money / sz, 6); free = max(0, int(np.floor(int(S_["slots"]) - used + 1e-9)))
    hj = set(int(j) for j in keep.j); cnt = 0; rows = []
    for j in sorted([int(j) for j in SH[SH.i == i].j], key=lambda j: -np.nan_to_num(VOL[i, j], nan=-9e9)):
        if j in hj: a = "held"
        elif money + sz > cap + 1e-9: a = "noslot"
        elif pdy and cnt >= pdy: a = "rule"
        else: a = "buy"; money += sz; cnt += 1; hj.add(j)
        rows.append((j, a))
    stamp = now or pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M UTC")
    LG["positions"] += [dict(sym=str(cols[j]), signal=sig_d, w=sz, strat=key, hold=HOLD, src="list", listed=stamp) for j, a in rows if a == "buy"]
    LG["through"] = sig_d; hp = set(int(j) for j in pos.j)
    rep_ = [(int(j), "held" if int(j) in hp else "repeat", blocked[int(j)][0]) for j in np.where(SIG[i])[0] if int(j) in blocked]
    return dict(ST, keep=keep, due=due, free=free, used=used, new=rows, rep=rep_, log=True, log_miss=miss, log_gap=gap,
                log_check=[str(cols[int(r.j)]) for r in pos.itertuples() if str(r.src).startswith("replay")])
def state_live(SET, loss=True, week_complete=True, at=None, log=True):
    """state_replay() at the last close with the decision log (daily/decisions.json) when it exists; replays (at=...) use the data only."""
    ST = state_replay(SET, loss, week_complete, at)
    LG = load_log() if (log and at is None) else None
    if LG is None: return dict(ST, log=False)
    ST = apply_log(ST, LG); save_log(LG); return ST
def record_s(S_, loss=True):''')
open(p, "w").write(s); print("patched", p)
