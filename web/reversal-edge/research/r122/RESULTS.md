# Round 122 results: your own plan in Kuwait, Qatar and Dubai (24 December 2026)

**Short answer: stopped at step 1.** The plan, taken exactly as it is, made money there in 2013-19 and chose better shares than chance, but it lost a little in 2006-12 (the crash of 2008 in Kuwait). The plan said both must hold, so 2020-26 was **not** computed and nothing is proposed.

| 0.8% costs, idle money earns nothing | 2006-12 | 2013-16 | 2017-19 | 2013-19 |
|---|---|---|---|---|
| growth a year / worst fall | **-0.7 / 19.8** | +3.4 / 4.3 | +0.6 / 3.3 | +2.2 / 4.3 |
| buys | 60 | 54 | 26 | 80 |
| won | 47% | 70% | 62% | 68% |
| average buy after costs | -3.1% | +10.0% | +2.8% | **+7.7%** |
| random shares bought the same evening | -5.2% | +6.2% | +0.9% | +4.5% |
| better than random by | +2.1 points | +3.8 | +1.9 | **+3.2** |
| random accounts beaten | 76% | 98% | 88% | 98% |

- Step 1 (a), 2013-19 above 0 and 0.5 points better than random shares: **holds**. (b), the account grows in 2006-12 and in 2013-19: **fails** (2006-12).
- What it says about your plan: the choice of shares helped in all four windows, in markets it was never made for. That speaks for the rule. The money it makes still depends on whether the market recovers within 40 sessions, and in 2008 it did not.
- Neighbours (other lines, 20 or 60 sessions, dearer costs, a day late) say the same: all lost in 2006-12 except "held 60 sessions" (+0.5% a year), and all gained in 2013-19.

**A mistake I made and corrected:** the first run gave the weekly line and the size of a place the same name, so the two rows with other lines were nonsense (empty). The main rows were not touched by it; the rerun changed only those two rows.

`PREREG.md` · `gulf122.py` · `design122.out/.json`. 2020-26 of this rule in these markets stays closed.

## Addendum (25 December 2026): run again with the right payouts, same verdict
Yahoo's "dividends included" prices hold Kuwait's payouts 1000 times too small, and some payouts of Dubai and Qatar on the wrong day or in the wrong size (found in rounds 128 and 129). So the whole step was run again on prices built from the
plain closes and the payout list, each payout exactly once (`../r121/payouts121.py`; `R121_FIX=1`; all lines in `repaired/design122.out`).

| 0.8% costs | 2006-12 | 2013-16 | 2017-19 | 2013-19 |
|---|---|---|---|---|
| growth a year / worst fall, first run | -0.7 / 19.8 | +3.4 / 4.3 | +0.6 / 3.3 | +2.2 / 4.3 |
| **repaired** | **-0.32 / 18.7** | +2.95 / 5.3 | +0.41 / 3.3 | **+1.85 / 5.3** |
| buys, won | 60, 50% | 51, 73% | 24, 54% | 75, 67% |
| average buy after costs | -1.10% | +9.32% | +2.03% | +6.99% |
| better than random shares by | +3.46 points | +2.98 | +1.85 | +2.62 |
| random accounts beaten | 90% | 98% | 88% | 100% |

(a) holds, (b) fails: the account still lost a little in 2006-12. 2020-26 stays closed.
