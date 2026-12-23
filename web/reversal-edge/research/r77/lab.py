"""Shared harness for rounds 77-79: the live Z score plan replayed on the frozen snapshot (scratchpad/snap, data to the Thu 03 Dec 2026 close).
Everything goes through the plan book's own engine (daily/planbook.py): signals -> shadow (paper trades) -> plan (slots) -> account."""
import os, sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
H77 = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(H77); SNAP = os.path.join(SP, "snap")
sys.path.insert(0, os.path.join(SNAP, "daily"))
_cwd = os.getcwd(); import planbook as PB; os.chdir(_cwd)
T_, N_, dates, cols = PB.T_, PB.N_, PB.dates, PB.cols
I13 = int(np.searchsorted(dates.values, np.datetime64("2013-01-01")))
ERAS = (("2013-19", "2013-01-01", "2019-12-31"), ("2020-26", "2020-01-01", "2026-12-31"))
t00 = time.time(); log = lambda *a: print(f"[{time.time()-t00:6.0f}s]", *a, flush=True)

def signals(ml=.5, pmbar=0.0, ms=PB.MS_GATE, PCT=None, PM=None, loss=True):
    """the live Z score signal with adjustable bars (ML rank >= ml, market model > pmbar, market momentum <= ms)."""
    PCT = PB.PCTv if PCT is None else PCT; PM = PB.PMv if PM is None else PM
    S_ = (PB.ZFIRST | PB.WFIRST) & (PM > pmbar)[:, None] & (PB.MS <= ms)[:, None] & (np.nan_to_num(PCT, nan=-1) >= ml) & PB.EL
    return S_ & ~PB.LOSS if loss else S_

def book(SIG, hold=PB.HOLD, exit_fn=None, closed=True, **kw):
    """plan trades of the Z score plan (gate = every day), from 2013, closed paper trades only (as the plan record)."""
    SH = PB.shadow(SIG, hold=hold, exit_fn=exit_fn); SH = SH[SH.i >= I13]
    if closed: SH = SH[SH.ex < T_]
    return PB.plan(SH, gate=PB.ALL, **kw)

def evaluate(PL, w=.05, label=""):
    eq = PB.account(PL, w=w); tk = PL[PL.taken]; n = PB.trade_net(tk); y = dates[tk.i.values].year; out = dict(label=label)
    for nm, a, b in ERAS:
        o = PB.perf(eq, a, b); m = (y >= int(a[:4])) & (y <= int(b[:4])); x = n[m]
        out[nm] = dict(cagr=o["cagr"], dd=o["dd"], ratio=o["ratio"], sharpe=o["sharpe"], worst_year=o["worst_year"], trades=int(m.sum()),
                       win=float((x > 0).mean()) if m.any() else np.nan, avg=float(x.mean()) if m.any() else np.nan, worst=float(x.min()) if m.any() else np.nan)
    return out, eq

def line(o):
    return " | ".join(f"{nm} {100*o[nm]['cagr']:+.2f}%/{100*o[nm]['dd']:.1f}% r{o[nm]['ratio']:.2f} n{o[nm]['trades']} w{100*o[nm]['win']:.0f}% avg{100*o[nm]['avg']:+.1f}%" for nm, *_ in ERAS)
