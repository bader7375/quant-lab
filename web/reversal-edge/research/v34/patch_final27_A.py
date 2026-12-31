"""Patch r27/final27.py (the export behind the terminal) for the named Z score strategies (2026-12-04). Usage: python3 patch_final27_A.py <final27.py>
The stretch-Z lines, the fresh touches, the Z bands and the plan book follow the current strategy (daily/settings.json); positions keep their size."""
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:100], s.count(old)); s = s.replace(old, new)
rep('''F = pd.read_pickle("F27y.pkl"); fl = F["zc"].index[-1]; assert pd.Timestamp(fl) == pd.Timestamp(last), (fl, last)
dm = F["divmonth"].loc[fl]; zc = F["zc"].loc[fl]; zc0 = F["zc"].iloc[-2]; zcx = (zc <= -2.62) & (zc0 > -2.62)''',
'''F = pd.read_pickle("F27y.pkl"); fl = F["zc"].index[-1]; assert pd.Timestamp(fl) == pd.Timestamp(last), (fl, last)
try:   # 2026-12-04: the current named Z score strategy (daily/settings.json) sets the stretch-Z lines (Bader strategy -2.62 / -2.08, Strategy A -2.22 / -1.87)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../daily")); from opt7 import settings as _o7s0
    _S0 = _o7s0(); _STR = dict(_S0["strategies"][_S0["strategy"]], key=_S0["strategy"]); ZL, WLINE = float(_STR["zline"]), float(_STR["wline"])
except Exception as ex:
    print("strategy lines failed:", ex); _STR = None; ZL, WLINE = -2.62, -2.08
dm = F["divmonth"].loc[fl]; zc = F["zc"].loc[fl]; zc0 = F["zc"].iloc[-2]; zcx = (zc <= ZL) & (zc0 > ZL)''')
rep('''# round 33: weekly stretch Z (same formula on weekly bars ending Thursday); weekly Z swing = first weekly close <= -2.08 + the Z-swing filters
WLINE = -2.08''', '''# round 33: weekly stretch Z (same formula on weekly bars ending Thursday); weekly Z swing = first weekly close at or below the weekly line (WLINE above) + the Z-swing filters''')
rep('''    _set = o7settings(); _kind = "Z" if _set["plan"] == "Z" else "A"; ST = PB.state(loss=True, week_complete=bool(wk_done), start=_set["plan_start"] or None, kind=_kind); _T = PB.T_; _i = _T - 1; _ds = PB.dates; _c = PB.cols''',
'''    _set = o7settings(); _kind = "Z" if _set["plan"] == "Z" else "A"; _T = PB.T_; _i = _T - 1; _ds = PB.dates; _c = PB.cols
    ST = (PB.state_live(_set, loss=True, week_complete=bool(wk_done)) if _kind == "Z" else
          PB.state(loss=True, week_complete=bool(wk_done), start=_set["plan_start"] or None, kind=_kind))   # Z: the strategy periods (positions keep their size)
    _ZFS = PB.touches(ZL, WLINE)[0] if _kind == "Z" else PB.ZFIRST''')
rep('''                 left=int(r.ex - _T + 1), ml=round(float(PB.PCTv[r.i, r.j]), 3), g=bool(PB.GATE[r.i]), plan=int(r.j) in _held, **({} if PB.ZFIRST[r.i, r.j] else {"tf": "W"}))''',
'''                 left=int(r.ex - _T + 1), ml=round(float(PB.PCTv[r.i, r.j]), 3), g=bool(PB.GATE[r.i]), plan=int(r.j) in _held, **({} if _ZFS[r.i, r.j] else {"tf": "W"}))''')
rep('''    _pos = lambda r: dict(sym=_c[r.j], signal=str(_ds[r.i].date()), bought=str(_ds[r.d1].date()), entry=round(float(PB.Of[r.d1, r.j]), 3), ret=round(float(PB.Cl[_i, r.j] / PB.Of[r.d1, r.j] - 1), 4), left=int(r.xo - _T))
    BOOK = dict(kind=_kind, size=_set["z_size"] if _kind == "Z" else _set["mr_size"], slots=PB.SLOTS, free=int(ST["free"]), start=_set["plan_start"], held=[_pos(r) for r in ST["keep"].sort_values("d1").itertuples()], due=[_pos(r) for r in ST["due"].itertuples()],''',
'''    _psz = _set["z_size"] if _kind == "Z" else _set["mr_size"]
    _pos = lambda r: dict(sym=_c[r.j], signal=str(_ds[r.i].date()), bought=str(_ds[r.d1].date()), entry=round(float(PB.Of[r.d1, r.j]), 3), ret=round(float(PB.Cl[_i, r.j] / PB.Of[r.d1, r.j] - 1), 4), left=int(r.xo - _T),
                          w=float(getattr(r, "w", _psz)), **({"strat": _set["strategies"][r.strat]["name"]} if hasattr(r, "strat") and r.strat != _set.get("strategy") else {}))
    _SD = _set["strategies"][_set["strategy"]] if _kind == "Z" else None
    BOOK = dict(kind=_kind, size=_psz, slots=int(_SD["slots"]) if _SD else PB.SLOTS, free=int(ST["free"]), start=_set["plan_start"], held=[_pos(r) for r in ST["keep"].sort_values("d1").itertuples()], due=[_pos(r) for r in ST["due"].itertuples()],
                **({"strategy": _SD["name"], "key": _set["strategy"], "per_day": _SD.get("per_day"), "zline": float(_SD["zline"]), "wline": float(_SD["wline"]), "used": round(float(ST["used"]), 3),
                    "since": _set["periods"][-1][1], "saved": [dict(key=k, name=v["name"], slots=int(v["slots"]), size=float(v["size"]), per_day=v.get("per_day"), zline=float(v["zline"]), wline=float(v["wline"]))
                                                             for k, v in _set["strategies"].items()]} if _SD else {}),''')
rep('''    _Cd = _P["C"]; BD = band_next(_Cd, -2.62).iloc[-1]; B0 = band_next(_Cd, 0.0).iloc[-1]''', '''    _Cd = _P["C"]; BD = band_next(_Cd, ZL).iloc[-1]; B0 = band_next(_Cd, 0.0).iloc[-1]''')
rep('''    fresh = [s_ for s_, z_ in order.items() if (z_ <= -2.62 and zc0.get(s_, np.nan) > -2.62) or (wk_done and wfl.get(s_, False))]''',
'''    fresh = [s_ for s_, z_ in order.items() if (z_ <= ZL and zc0.get(s_, np.nan) > ZL) or (wk_done and wfl.get(s_, False))]''')
rep('''        r = tv.loc[s_]; first_d = bool(z_ <= -2.62 and zc0.get(s_, np.nan) > -2.62); first_w = bool(wk_done and wfl.get(s_, False))''',
'''        r = tv.loc[s_]; first_d = bool(z_ <= ZL and zc0.get(s_, np.nan) > ZL); first_w = bool(wk_done and wfl.get(s_, False))''')
rep('''            zscan[-1].update(bd=f_(BD.get(s_, np.nan)) if z_ > -2.62 else None, b0=f_(B0.get(s_, np.nan)),''',
'''            zscan[-1].update(bd=f_(BD.get(s_, np.nan)) if z_ > ZL else None, b0=f_(B0.get(s_, np.nan)),''')
rep('''"zx": zx, "zline": -2.62, "zactive": zact,''', '''"zx": zx, "zline": ZL, "zactive": zact,''')
rep('''"wk_done": bool(wk_done), "fin": FIN, "zscan": zscan, "opt7": OPT7, "zorder": ZORDER}''', '''"wk_done": bool(wk_done), "fin": FIN, "zscan": zscan, "opt7": OPT7, "zorder": ZORDER, "strategy": _STR}''')
assert "-2.62" not in s.split("_STR = None; ZL, WLINE = -2.62, -2.08")[1], "a hard-coded -2.62 is left"
open(p, "w").write(s); print("patched", p)
