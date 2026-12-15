# Round 98 results: a strategy for the US market

**Verdict: FAIL. Nothing beat the current US swing.** The swing stays as the US view's paper strategy. Nothing US is traded, and
nothing live changes.

Plan: PREREG.md (pushed before any run). Script: r98.py (`design`, then `confirm` once, then `after`). Outputs: r98_design.out /
.json, r98_confirm.out / .json, r98_after.out / .json.

## Set-up (as planned)
- The US 200 (Yahoo; round 84's list and cleaning): 182 stocks with 3+ years of prices, 2001 to 14 Dec 2026. Weekly bars end on
  Friday.
- The same account engine as the Fable swing (fable/swingbook.py). Signals at the close, trades at the next open, 0.4% round trip,
  idle money earning nothing, at most 100% invested, the most volatile candidate first.
- One detail the plan did not spell out: like every rule in this engine, a buy signal is the **first** close in the zone. A stock
  that stays below its lower band is not bought again on the following days.
- Bollinger Bands (20, 2): the 20-session average of the close, plus and minus 2 standard deviations. Band Z = (close - average) /
  standard deviation, so the lower band is Band Z -2 and the middle band is Band Z 0.
- 2-session RSI: a 0-100 gauge of the last two days' ups against downs (Wilder's smoothing). 5 or lower means two sharp down days.

## Design years (2001-2019): growth a year / worst fall (return per drawdown)

| Rule | 2001-09 | 2010-19 | 2001-19 | Trades a year | Won | Average trade (after costs) | Eligible |
|---|---|---|---|---|---|---|---|
| U1 the swing (as in the US view) | -0.7% / 21.9% (-0.03) | +1.4% / 5.5% (0.26) | +0.4% / 21.9% (0.02) | 8.5 | 65% | +2.4% | no: lost money in 2001-09, under 10 trades a year |
| U2 Bollinger reversion in an uptrend | +5.4% / 26.8% (0.20) | +4.9% / 23.8% (0.21) | +5.2% / 27.5% (0.19) | 132.8 | 57% | +0.4% | **yes: chosen** |
| U3 2-day RSI dip in an uptrend | +7.0% / 33.6% (0.21) | +4.2% / 26.5% (0.16) | +5.6% / 33.6% (0.17) | 188.3 | 62% | +0.3% | yes |
| U4 the swing plus calm dips | -0.6% / 21.9% (-0.03) | +1.5% / 5.5% (0.26) | +0.5% / 21.9% (0.02) | 13.6 | 64% | +1.9% | no: lost money in 2001-09 |
| Owning all 200, equal weight | +16.7% / 56.6% (0.30) | +15.6% / 23.7% (0.66) | +16.2% / 56.6% (0.29) | | | | |

Chosen by the plan's rule: U2 (best 2001-19 return per drawdown among eligible rules, 0.19 against U3's 0.17).

Worst single trades were checked against the prices: they are real moves, not data errors (Take-Two after 11 September 2001; Galena,
now SLS, falling 80% in one day when its drug trial was stopped in June 2016).

## Confirm years (run once)

| Rule | 2020-26 | 2023-26 | Trades a year 2020-26 | Won | Average trade |
|---|---|---|---|---|---|
| U1 the swing | +5.8% / 7.8% (0.74) | +1.2% / 1.9% (0.64) | 11.1 | 81% | +18.7% |
| **U2 Bollinger (chosen)** | **-1.7% / 50.4% (-0.03)** | +11.4% / 23.6% (0.48) | 170.0 | 53% | +0.1% |
| U3 2-day RSI | +11.1% / 37.8% (0.29) | +26.2% / 24.4% (1.07) | 251.3 | 62% | +0.6% |
| U4 swing plus calm dips | +5.9% / 7.6% (0.78) | +1.5% / 1.9% (0.82) | 19.9 | 70% | +11.0% |
| Owning all 200 | +22.9% / 39.5% (0.58) | +31.7% / 25.3% (1.25) | | | |

### PASS checks for U2

| Check | Needed | U2 | Pass |
|---|---|---|---|
| 1. Growth above 0 in 2020-26 and 2023-26 | > 0 both | -1.7% and +11.4% | no |
| 2. Return per drawdown at least the swing's, 2020-26 | >= 0.74 | -0.03 | no |
| 3. Beats random picks (same days, sizes, holding times), 2020-26 | above 80% of 200 draws | above 30% (median draw +0.8%) | no |
| 4. US 100 check, 2020-26 (117 stocks) | > 0 | +4.6% / 26.9% | yes |

**FAIL** (3 of 4 checks failed). In 2023-26 U2 beat 68% of random draws.

### Stress and neighbouring settings for U2 (growth a year / worst fall)

| Version | 2001-19 | 2020-26 | 2023-26 |
|---|---|---|---|
| As planned | +5.2% / 27.5% | -1.7% / 50.4% | +11.4% / 23.6% |
| 0.8% round trip | -0.3% / 45.4% | -8.2% / 60.7% | +3.2% / 26.4% |
| One session late | +5.6% / 36.7% | -1.2% / 50.1% | +12.5% / 26.7% |
| Band at 1.5 deviations | +3.2% / 45.4% | -0.6% / 46.7% | +6.1% / 41.4% |
| Band at 2.5 deviations | +1.3% / 26.7% | +5.1% / 37.5% | +16.7% / 21.8% |
| Exit after 5 sessions | +0.4% / 29.0% | +0.7% / 43.0% | +8.5% / 18.2% |
| Exit after 15 sessions | +5.3% / 27.7% | +1.7% / 50.5% | +17.2% / 24.4% |
| 8 positions of 12.5% | +5.3% / 35.9% | -0.8% / 50.4% | +13.7% / 28.0% |
| 12 positions of 8.3% | +4.7% / 23.8% | -1.6% / 45.2% | +9.6% / 20.5% |
| US 100 list | +3.4% / 24.3% | +4.6% / 26.9% | +7.9% / 13.8% |

No neighbour comes near the swing's 0.74 return per drawdown in 2020-26 (the best, the band at 2.5, is 0.14). At 0.8% costs the
rule loses money in both 2001-19 and 2020-26: it trades about 130-170 times a year, so costs eat it.

## After the verdict (information only; it cannot change the verdict)

Growth by calendar year (2026 to the 14 Dec close):

| | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|
| U1 the swing | +26.2% | +0.0% | +11.5% | +3.4% | +0.0% | +1.7% | -0.2% |
| U2 Bollinger | -22.3% | -0.2% | -25.4% | -0.3% | +33.5% | +31.7% | -12.4% |
| U3 2-day RSI | +0.1% | +6.0% | -21.6% | +9.4% | +66.6% | +27.7% | +7.3% |
| U4 swing plus calm dips | +25.3% | +0.4% | +11.5% | +3.2% | +0.3% | +2.8% | -0.1% |
| Owning all 200 | +53.3% | +23.8% | -24.7% | +50.5% | +33.5% | +42.0% | +3.8% |

Why U2 failed: it buys dips while the stock is still above its 200-day average, fully invested in 10 positions. In the 2020 crash
and the 2022 fall those dips kept falling (-22% and -25%). The swing buys only in storms, 2.1% a position (4.2% in deep storms), so
those same two years were its best.

The two rules that were not chosen:
- U3 (2-day RSI) made +11.1% a year in 2020-26 and beat 94% of random draws (99% in 2023-26). But the design years did not choose
  it. At 0.8% costs it lost money in 2001-19 (-2.1% a year, worst fall 56%) and made +0.4% in 2020-26. One year, 2024 (+66.6%),
  makes most of its 2023-26 number. Choosing it now, after seeing 2020-26, is exactly the mistake this plan exists to stop.
- U4 (the swing plus calm dips) beat 97% of random draws in 2020-26 and held at 0.8% costs (+5.7% / 7.7%) and a day late (+5.7% /
  7.2%). But it lost money in 2001-09, like the swing, and its yearly numbers are within about 1 point of the swing's.

Truncation test (no look-ahead): the prices were cut at 27 Jun 2008, 26 Jun 2015, 27 Mar 2020 and 26 Jun 2026. For all four rules,
the buys, sales and next-morning orders up to each cut were the same as with the full history, and the account curve differed by
0.0. **PASS at every cut.**

## What this means, in plain words
- Buying US stocks that close below their lower Bollinger band while in an uptrend made money in 2001-19, lost money in 2020-26,
  and did no better than random picks. It is not a strategy to use.
- The US swing stays. In 2020-26 it made +5.8% a year with a worst fall of 7.8%, about 11 trades a year.
- Owning all 200 stocks made +22.9% a year in 2020-26. That number is flattered: the list was picked in 2026 from stocks that went
  up a lot. Every rule here holds cash most of the time, so none comes close to it.
- The four rules go into the strategy book as US research, so their signals can be watched on paper from now on. That forward
  record is the only honest new evidence for U3 or U4.
