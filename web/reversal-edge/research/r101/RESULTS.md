# Round 101 results: Saudi short, the relief day - FAIL (plan in PREREG.md, pushed before any judged run)

**Verdict: FAIL** (PASS checks 1, 2 and 4 failed), the same way as round 100: it made money in 2020-26 and beat random picks
there, then lost money in 2023-26. Nothing changes.

Scripts and outputs:
- explore101.py (12 families, the persistence rule), explore101b.py (the relief day split by depth, trend, storm age);
- `r101.py design`, `confirm` and `trunc`, with their .out and .json files.

Growth a year / worst fall (growth per fall), 0.4% round trip, idle money earning nothing.

## The rule
- **Relief day:** the market rose at least 1.5% at the close, there was a storm close in the last 5 sessions, and the market was
  less than 30% below its 1-year high.
- **Trade:** buy the 3 most stretched liquid stocks at the next open and sell 5 sessions later; 5% a position, at most 9.

## Design (requirements met)

| | 2004-12 | 2013-19 |
|---|---|---|
| At 0.4% costs | +1.0% / 1.9% (0.54) | +3.0% / 2.9% (1.03) |
| At 0.8% costs | +0.8% / 1.9% | +2.7% / 3.0% |
| Trades | 8.7 a year, 65% won, +2.36% a trade | 13.3 a year, 71% won, +4.57% a trade, worst -21.8% |
| Beside Swing 3 a day | +2.4% / 20.4% (0.12), against 0.07 alone | +5.5% / 6.0% (0.91), against 0.59 alone |

Every part was positive: 2004-08 +0.5% / 0.8%, 2009-12 +1.7% / 1.9%, 2013-16 +3.6% / 2.9%, 2017-19 +2.2% / 1.5%.

## Confirm (run once)

| | 2020-26 | 2023-26 |
|---|---|---|
| At 0.4% costs | +0.9% / 3.4% (0.27) | **-0.2% / 3.1% (-0.06)** |
| At 0.8% costs | +0.5% / 3.5% | **-0.5% / 3.4%** |
| Trades | 18.5 a year, 57% won, +1.01% a trade, worst -21.8% | 15.9 a year, 44% won, -0.24% a trade |
| Random picks | beats 94% of 200 draws (median +0.3% a year) | beats 26% |
| Beside Swing 3 a day | +2.1% / 5.2% (0.41), against 0.40 alone | +0.5% / 3.3% (0.15), against 0.41 alone |

| PASS check | result |
|---|---|
| 1. Growth above 0 at 0.4%, both periods | no |
| 2. Growth above 0 at 0.8%, both periods | no |
| 3. Beats 80% of random draws, 2020-26 | yes (94%) |
| 4. Beside Swing 3 a day, growth per fall at least its own, both periods | no (2023-26) |
| 5. Truncation test | PASS at all four cuts (same buys, sales and next-morning orders; curve gap 0.0) |

## Reported, not judged

| | 2020-26 | 2023-26 |
|---|---|---|
| One session late | +1.2% / 3.1% | +0.0% / 3.1% |
| Idle money at interest | +3.7% / 3.4% | +4.1% / 1.8% |
| Depth limit 25% | +0.6% / 3.4% | +0.3% / 1.6% |
| Depth limit 35% or none | +1.0% / 3.6% | -0.3% / 3.6% |
| Market rise 1.0% (36 trades a year) | +1.8% / 5.9% | -0.3% / 5.6% |
| Market rise 2.0% | +0.2% / 2.5% | -0.1% / 2.3% |
| Hold 3 sessions | +0.9% / 2.5% | -0.1% / 1.6% |
| **Hold 10 sessions** | **+2.4% / 3.7% (0.63)** | **+1.0% / 2.7% (0.37)** |
| 2 stocks | +0.7% / 2.7% | +0.0% / 1.9% |
| 4 stocks | +1.4% / 4.7% | -0.5% / 4.2% |

Calendar years, the rule (Swing 3 a day): 2014 +3.4 (+0.4), 2015 +5.6 (+5.9), 2016 +5.4 (+8.1), 2017 +0.5 (+0.3),
2018 +4.3 (+2.6), 2019 +1.8 (+0.4), 2020 +1.7 (+2.9), 2021 +2.3 (-0.1), 2022 +3.2 (+2.9), 2023 -0.3 (+0.2),
2024 -0.3 (+0.5), 2025 +2.2 (+1.5), 2026 -2.3 (+0.7).

## What it shows
1. **The relief day worked from 2009 to 2022** (every year positive from 2014 to 2022) and has been weak since 2023. 2026 lost
   2.3%: relief rallies inside this autumn's storm failed.
2. **Both short-term reversals failed the same way.** Round 100 (calm shocks) and round 101 (relief days) made money and beat
   random picks in 2020-26, then lost in 2023-26. The short bounce in Saudi stocks has not paid since 2023, whatever started it.
3. **Holding longer helped in the confirm years** (the 10-session neighbour made money in both periods). That is only known from
   the confirm years, so it cannot be chosen now; it can only be watched from here on.
4. **The swing's longer holds are where the reversal edge still pays.** Swing 3 a day stayed positive in 2023-26 (+0.7% a year,
   worst fall 1.7%).
