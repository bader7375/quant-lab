# Round 121 results: the Saudi score and its Gulf neighbours (24 December 2026)

**Short answer.** 1. A score taught by Saudi and Gulf shares together really does order the shares of Kuwait, Qatar and Dubai, also in years it had never seen. **But a book that buys its best shares was no better than random picks in 2020-26. Not passed, nothing proposed.**
2. The other way round, the **Saudi** score gets a little better when it also learns from the Gulf: its order was better in all four windows. **But the money measure did not improve, and for fallen stocks, the ones your live plan buys, it got worse. Not passed, the live score stays.**

**Read the addendum at the end first:** the prices of this first run missed Kuwait's payouts. Everything was run again on 25 December; some numbers rose, no verdict changed.

## 1. Gulf Leaders
Data: 237 shares found on Yahoo (Kuwait 128, Qatar 55 with two funds, Dubai 54); Abu Dhabi is not there. The files had wrong units (days in dinars instead of fils, weeks 10 or 1000 times too large); `clean()` in `lib121.py` repairs them and a made-up file tests it.

Rank link x 100 with the next 40 sessions (t-value). Taken on the years up to 2019: the school that learns from both.
| learns from | 2013-16 | 2017-19 | **2020-26** | **2023-26** |
|---|---|---|---|---|
| Saudi shares only | +6.2 (3.8) | +2.7 (1.3) | not computed | |
| Gulf shares only | +5.9 (2.3) | +12.7 (6.4) | not computed | |
| **both** | +10.5 (4.8) | +13.2 (6.8) | **+9.0 (5.3)** | **+7.9 (3.3)** |

The book, growth a year / worst fall, 0.8% costs a round trip, idle money earns nothing:
| | 2013-19 (design) | 2020-26 | 2023-26 |
|---|---|---|---|
| **the rule** | +8.7 / 12.4 | **+4.9 / 17.0** | +6.4 / 13.7 |
| costs 1.2% and a day late | +5.8 / 15.9 | +2.7 / 20.1 | +5.3 / 14.9 |
| Kuwait / Qatar / Dubai alone | +2.5, +6.0, +5.9 | +10.7, -0.9, +1.3 | +11.0, -1.6, 0.0 |
| mean of five decision days | +8.3 / 13.0 | +7.8 / 14.1 | +9.8 / 12.9 |
| all these shares, always held, no costs | +6.7 / 42.7 | +13.9 / 28.5 | +15.3 / 12.6 |
| middle one of 200 random books | +3.0 | +5.4 | +5.4 |

| line | | |
|---|---|---|
| 1 | link 0.04 or more with t 2 in 2020-26, above 0 in 2023-26 | holds |
| 2 | growth 5% or more in 2020-26, above 0 in 2023-26 | **FAILS** (+4.9%) |
| 3 | worst fall at most 20% | holds (17.0%) |
| 4 | better than 95% of 200 random books in 2020-26 | **FAILS** (better than 44%) |
| 5 | above 0 at 1.2% costs and a day late together | holds |
| 6 | a fifth in this book makes the whole account better, both periods | **FAILS** (known before opening) |
| 7 | 80% of the neighbours above 0 | holds (all 12); the cut-data part was not run, because the book had already failed |

**A flaw I found after opening.** Yahoo has no Friday prices for Dubai, so since Dubai moved to a Monday-to-Friday week in 2022 there are four sessions a week in the files, and "the fifth session of the week" never came: the book could not buy in Dubai any more.
With Dubai deciding on its last session of the week (`after121.py`): +6.9 / 15.3 in 2020-26 and +9.5 / 14.0 in 2023-26, better than only 41% and 56% of the random books. So the flaw does not explain the failure.

**Why a good order and no extra money?** The score sorts the many quiet shares well. The big gains of these years came from a few wild ones, which random books also held.

## 2. The Saudi score with Gulf lessons (`PREREG_B.md`, written before the run)
Link x 100 / heavy third minus light third over 40 sessions, both learned again each January:
| all Saudi stocks | 2013-16 | 2017-19 | 2020-26 | 2023-26 |
|---|---|---|---|---|
| Saudi rows only | +15.10 / +3.12 | +16.66 / +2.38 | +12.81 / +2.54 | +10.34 / +1.74 |
| **Saudi and Gulf rows** | +16.38 / +3.37 | +18.28 / +2.84 | +13.35 / +2.54 | +11.07 / +1.74 |
| difference in link (t) | +1.27 (2.0) | +1.62 (2.9) | **+0.54 (2.5)** | **+0.72 (3.2)** |
| the same for stocks that fell | +2.28 (2.9) | +1.01 (0.8) | -0.60 (-0.7) | -0.55 (-0.5) |
| (the live recipe, learned again each quarter) | +13.98 / +2.86 | +16.14 / +2.23 | +13.15 / +2.55 | +10.94 / +1.80 |

Line 1 holds (better order), lines 2 (heavy minus light not smaller) and 3 (stocks that fell) fail. The Leaders book with it, for information (`leaders121.out`, mean of five weekdays): 2013-19 +11.7 / 10.6 against +10.7 / 10.4, 2020-26 +10.0 / 13.4 against +8.9 / 14.3,
2023-26 +2.6 / 13.4 against +2.2 / 14.3; the live recipe made +10.2, +10.1 and +3.7. That is inside the noise of a retraining (0.7 points).
It is the first change in four rounds (106, 112, 119, 121) that improved the order of the Saudi score in every window, so it is the first thing to try again when there are new years.

`PREREG.md` (with the addendum pushed before opening) · `PREREG_B.md` · `fetch121.py` · `lib121.py` · `learn121.py` · `judge121.py/.out` · `explore121.py/.out`, `explore121b.py/.out` (60 variants, design years only) · `exam121.py/.out/.json` · `after121.py/.out` · `saudi121.py`, `saudi121*.out/.json` · `leaders121.py/.out`.

## Addendum (25 December 2026): run again with the right payouts, same verdicts
Yahoo's "dividends included" prices hold Kuwait's payouts 1000 times too small, and some payouts of Dubai and Qatar on the wrong day or in the wrong size (found in rounds 128 and 129). The prices were built again from the plain closes
and the payout list, each payout exactly once (`payouts121.py`; every script with `R121_FIX=1`; all outputs in `repaired/`). Learned again from the first year on. The choice on the design years was the same (both markets together).

**1. Gulf Leaders** (growth a year / worst fall, 0.8% costs; "luck" = the middle one of 200 random books)
| | 2013-19 | 2020-26 | 2023-26 |
|---|---|---|---|
| link x 100 (t), first run | +11.8 (7.7) | +9.0 (5.3) | +7.9 (3.3) |
| **link x 100 (t), repaired** | +12.2 (7.9) | **+9.8 (5.8)** (0.098 as a plain link) | **+8.7 (3.6)** |
| the book, first run | +8.7 / 12.4 | +4.9 / 17.0 | +6.4 / 13.7 |
| **the book, repaired** | +9.2 / 12.3 | **+7.3 / 16.7** | +9.2 / 8.2 |
| luck | +3.0 | +6.5 | +6.8 |
| random books beaten | 100% | **60%** (first run 44%) | 68% |
| costs 1.2% and a day late | +6.7 / 14.3 | +6.8 / 18.9 | +9.0 / 9.3 |
| Dubai deciding on its last session of the week | +8.3 / 12.3 | +9.1 / 12.9 (beats 62%) | +11.6 / 10.3 (66%) |

Line 2 (5% a year or more) now holds. **Line 4 (better than 95% of the random books) and line 6 (the whole account) still fail: not passed.**

**2. The Saudi score with Gulf lessons, repaired** (`repaired/saudi121*.out`; link x 100 / heavy third minus light third)
| all Saudi stocks | 2013-16 | 2017-19 | 2020-26 | 2023-26 |
|---|---|---|---|---|
| Saudi rows only | +15.10 / +3.12 | +16.66 / +2.38 | +12.81 / +2.54 (0.128 as a plain link) | +10.34 / +1.74 |
| **Saudi and Gulf rows** | +16.31 / +3.28 | +18.33 / +2.78 | +13.34 / +2.53 (0.133 as a plain link) | +11.07 / +1.75 |
| difference in link (t) | +1.21 (2.0) | +1.68 (3.1) | **+0.53 (2.5)** | **+0.72 (3.1)** |
| the same for stocks that fell | +2.11 (3.0) | +2.03 (2.1) | -0.58 (-0.7) | -0.42 (-0.5) |

The same picture: line 1 holds, lines 2 (heavy minus light not smaller: +2.53 against +2.54) and 3 (stocks that fell) fail. **Not passed, the live score stays.**

For information, the Leaders book with each score (`repaired/leaders121.out`, 75% of the account, mean of five weekdays, growth a year / worst fall):
| | 2013-19 | 2020-26 | 2023-26 |
|---|---|---|---|
| Saudi rows only | +10.7 / 10.4 | +8.9 / 14.3 | +2.2 / 14.3 |
| **Saudi and Gulf rows** | +11.7 / 10.3 | **+10.9 / 12.6** | +3.7 / 12.6 |
| the live recipe, learned again each quarter | +10.2 / 10.3 | +10.1 / 14.9 | +3.7 / 14.9 |

With the right payouts this looks better than in the first run (+10.0 / 13.4 in 2020-26). It was not a line of the exam, it is one path of weekly choices, and 2020-26 is now used for this question. So it is a lead, not a result: if anybody wants to change the
Saudi score one day, this is the first thing to follow on paper beside it.

