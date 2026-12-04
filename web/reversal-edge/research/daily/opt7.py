"""Option 7 (round 47, saved in PENDING.md): buy Z-swing signals only after the market turns.
Market = the round-47 index: equal-weight average of the liquid Saudi stocks (eligible, 60-day median value traded >= SAR 3m).
Turn = a close at least 4% above the index's lowest close of the last 20 sessions, while the index is at least 10% below its 1-year
high (the lowest drawdown of the last 20 sessions). Option 7 is on for 20 sessions from a turn. Stocks the live rule bought before the
turn stay blocked for their 40 sessions (the "shadow book" of round 49). The switch is settings.json in this folder (the user's choice)."""
import os, json, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); BD = pd.offsets.CustomBusinessDay(weekmask="Sun Mon Tue Wed Thu")
def settings():
    """The user's switches (2026-11-08): "zscore" = the live Z-swing rule's signals, "market_returned" = option 7's own signals."""
    d = {"zscore": True, "market_returned": False, "zscore_order": "volatility", "mr_size": 0.05, "z_size": 0.05, "plan": "", "plan_start": ""}   # zscore_order (round 66); mr_size, plan (round 67)
    try: f = json.load(open(os.path.join(HERE, "settings.json")))
    except Exception: f = {}
    if "option7" in f: d["market_returned"] = bool(f["option7"])
    d.update({k: bool(v) for k, v in f.items() if k in ("zscore", "market_returned")}); d["option7"] = d["market_returned"]
    if isinstance(f.get("mr_size"), (int, float)) and 0 < f["mr_size"] <= .2: d["mr_size"] = float(f["mr_size"])
    if isinstance(f.get("z_size"), (int, float)) and 0 < f["z_size"] <= .2: d["z_size"] = float(f["z_size"])   # plan Z position size (round 70)
    if isinstance(f.get("plan"), str): d["plan"] = f["plan"]
    if isinstance(f.get("plan_start"), str): d["plan_start"] = f["plan_start"]   # first signal date of the plan account (round 68)
    if f.get("zscore_order") in ("volatility", "ml"): d["zscore_order"] = f["zscore_order"]
    # 2026-12-04, the user: "Let's name the current strategy (bader strategy) and we can go back to whenever we want. ... move to A.
    # Keep the stock that we hold with their %". Named Z score strategies; "periods" = [strategy, first signal close it governs] in order.
    # Positions keep the size they were bought with until their own exit (switch.py changes strategy and adds a period).
    d["strategies"] = {k: dict(v) for k, v in STRATEGIES.items()}
    for k, v in (f.get("strategies") or {}).items():
        if isinstance(v, dict): d["strategies"].setdefault(k, {}).update({a: b for a, b in v.items() if a in ("name", "slots", "size", "per_day", "zline", "wline", "note")})
    d["strategy"] = f.get("strategy") if f.get("strategy") in d["strategies"] else "bader"
    per = [p for p in (f.get("periods") or []) if isinstance(p, (list, tuple)) and len(p) == 2 and p[0] in d["strategies"]]
    d["periods"] = sorted([(str(a), str(b)) for a, b in per], key=lambda p: p[1]) or [(d["strategy"], d["plan_start"] or "2013-01-01")]
    if d["periods"][-1][0] != d["strategy"]: d["periods"].append((d["strategy"], d["periods"][-1][1]))
    S_ = d["strategies"][d["strategy"]]; d["z_size"] = float(S_["size"])            # the current strategy's position size
    return d
# Named Z score strategies (same signal and gates: stretch-Z first touch, ML rank 50%+, market model positive, market momentum -1.18 or
# lower, profitable company, liquid; most volatile first; hold 40 sessions; no stop). Round 88 tested A as G3.
STRATEGIES = {"bader": dict(name="Bader strategy", slots=5, size=0.05, per_day=None, zline=-2.62, wline=-2.08,
                            note="the Z score plan live from 2026-11-10 to 2026-12-03: 5 positions of 5%"),
              "A": dict(name="Strategy A", slots=10, size=0.025, per_day=2, zline=-2.22, wline=-1.87,
                        note="round 88 (G3): 10 positions of 2.5%, at most 2 new buys a day, Z lines at the 3% quantile")}
def market_turn(C, VAL, elig):
    """Same numbers as r47/mk47.py measures() and zswing.g4_mask(): idx, low20, bounce, dd250, turn, gate per date."""
    C = C.where(C > 0); r = np.log(C).diff().clip(-.25, .25); el = elig & (VAL.rolling(60, min_periods=20).median() >= 3e6) & C.notna()
    rr = r.where(el); n = el.sum(1).replace(0, np.nan); thin = n < 0.6 * n.rolling(60, min_periods=10).median().shift(1)
    idx = np.exp(rr.mean(1).fillna(0).cumsum()); dd = idx / idx.rolling(250, min_periods=120).max() - 1
    idx, dd = idx.where(~thin), dd.where(~thin); low20 = idx.rolling(20, min_periods=15).min()
    bounce = idx / low20 - 1; turn = (bounce >= .04) & (dd.rolling(20, min_periods=15).min() <= -.10)
    gate = turn.astype(float).fillna(0).rolling(20, min_periods=1).max() > 0
    return pd.DataFrame({"idx": idx, "low20": low20, "bounce": bounce, "dd250": dd, "turn": turn, "gate": gate})
def status(MT):
    """State at the last close: gate open?, last turn day, last day of the window (a date after the data uses Sun-Thu sessions)."""
    t = MT.index[MT.turn.values]; last = MT.index[-1]; T = len(MT)
    lt = t[-1] if len(t) else None; end = None
    if lt is not None:
        k = MT.index.get_loc(lt) + 19; end = MT.index[k] if k < T else last + (k - (T - 1)) * BD
    g = MT.gate.values; st = None
    if g[-1]:
        k = T - 1
        while k > 0 and g[k - 1]: k -= 1
        st = MT.index[k]                     # first day of the open window (the turn that opened it)
    return dict(gate=bool(MT.gate.iloc[-1]), bounce=float(MT.bounce.iloc[-1]), dd=float(MT.dd250.iloc[-1]), window_start=str(st.date()) if st is not None else None,
                last_turn=str(lt.date()) if lt is not None else None, window_end=str(pd.Timestamp(end).date()) if end is not None and MT.gate.iloc[-1] else None)
