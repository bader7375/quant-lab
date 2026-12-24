# Round 109 results: "Rebound 100", the rebound rule with a crash cap (closed years opened once, 2026-12-24)

**Short answer: PASSED, all seven lines, on both closed sets.** It is the first plan of this search (rounds 107-109) that passes. It stays on paper until the owner decides.

**Later the same day (round 111):** the list of shares behind this report came from memory and missed some companies (14 of the 100 in 2026). The frozen rule was run again on the complete list and held all its lines, with a little less growth: 1972-2026 +5.9 / 14.5 at normal size instead of +6.2 / 14.5. The terminal and the paper list use the complete list: see `../r111/RESULTS.md`. The numbers below are kept as they were first reported.

## The rule, frozen today
Every evening, after the US market closes:
1. **The list:** the 100 most traded US-listed shares (middle of the money traded over 60 sessions; at least $20m a day; at least 250 sessions of history; no one-day move above 60% in the last 250 sessions).
2. **The weather:** the average of these 100 shares over 60 sessions, in units of its own normal swing. Above -0.59 = calm.
3. **Calm:** buy a strong share (top fifth over 120 sessions) after a sharp 3-day dip (-1.5 normal swings or more). Strongest first, at most 3 a day, **at most 8 places of 5%**.
4. **Not calm:** buy deep falls (average of the 10, 20 and 60-session stretch at -2.22 or lower). Deepest first, at most 2 a day, at most 20 places of 2.5%.
5. **Sell** at the next open after the bounce (3-day stretch above +1), or after 20 sessions. No stop-loss.

"Twice the size" = 8 places of 10% and 20 of 5%.

## The pass lines
| | Asked, in both sets | A: US 1972-79 | B: 11 other countries 1997-2000 | |
|---|---|---|---|---|
| 1 | Above 0 in both halves, +2% a year overall | +2.6, +3.5, all **+3.0%** | +9.3, +28.0, all **+18.3%** | yes |
| 2 | Worst fall 15% or less | **8.1%** (S&P 500: 48.2%) | **7.6%** | yes |
| 3 | 55% won | 67% | 67% | yes |
| 4 | Better than 95% of 200 random accounts of both kinds | better than all 400 | better than all 400 | yes |
| 5 | Above 0 at 0.8% costs, and one more day late | +1.7%, +2.6% | +14.7%, +16.6% | yes |
| 6 | 80% of 54 neighbour settings above 0 | 100% (+0.6 to +3.7) | 100% (+8.3 to +20.7) | yes |
| 7 | Followed evening by evening it makes the test's trades; cut files give the same readings | 5,781 evenings 2004-2026: 2,298 of 2,298 trades identical; 59,646 readings, 0 different | | yes |

What I guessed: A +2 to +5% with a fall of 5-12%, B +4 to +12% with a fall of 8-15%. A came in as guessed, B much better.

## 55 years as one account (US, growth a year / worst fall, 0.4% costs, idle money earns nothing)
| | 1972-79 | 1980-89 | 1990-99 | 2000-09 | 2010-19 | 2020-26 | 1972-2026 |
|---|---|---|---|---|---|---|---|
| **Rebound 100** | +3.0 / 8.1 | +4.8 / 14.5 | +8.2 / 10.8 | +7.3 / 10.7 | +4.4 / 7.7 | +10.3 / 9.4 | **+6.2 / 14.5** |
| **Twice the size** | +5.8 / 15.9 | +9.4 / 28.0 | +16.5 / 20.9 | +14.6 / 21.0 | +8.6 / 15.0 | +20.5 / 18.3 | **+12.3 / 28.0** |
| Costs 0.8% | +1.7 / 8.3 | +3.1 / 14.6 | +6.0 / 11.4 | +5.5 / 10.8 | +2.7 / 8.3 | +8.3 / 9.6 | +4.4 / 14.6 |
| Costs 0.1% (nearer to today's real costs of such shares) | +4.0 / 8.0 | +6.1 / 14.4 | +9.8 / 10.4 | +8.7 / 10.7 | +5.7 / 7.3 | +11.8 / 9.2 | +7.6 / 14.4 |
| One more day late | +2.6 / 7.8 | +2.3 / 16.0 | +6.4 / 10.5 | +4.8 / 10.1 | +3.7 / 7.6 | +8.2 / 9.7 | +4.6 / 16.0 |
| S&P 500 (no dividends before 1980) | +0.8 / 48.2 | +14.0 / 33.1 | +17.9 / 19.2 | -0.9 / 55.3 | +13.2 / 19.4 | +13.9 / 33.8 | +9.7 / 55.3 |

1972-79 and the choice of the cap: only 1972-79 is a true test for the capped rule. 1980-2003 was opened in round 108 and led to the cap; 2004-26 led to the list of 100.

What it feels like (`risk109.out`): 97 trades a year, 68% won, winners +5.4% and losers -6.1% on average, held about 9 days, 14% of the money in use on a normal day and 62% at most. **7 losing years out of 54, the worst -3.1%** (S&P 500: 11, the worst -37%). Worst 12 months -6.3% (S&P 500 -43%). Longest wait for a new top 2.1 years (S&P 500 7.1 years).

## What could break it
| | Growth a year / worst fall 1972-2026 |
|---|---|
| 1 in 100 bad-weather trades goes bankrupt | +5.5 / 14.5 |
| 2 in 100 | +4.8 / 15.1 |
| 2 in 100, and 1 in 200 calm trades too | +2.9 / 23.0 |
| Costs 1.5% a round trip | +1.4 / 18.2 |
| Without its best 1% of trades | mean trade +1.34% instead of +1.66% |

## Next to the Saudi plan (`together109.out`; arithmetic on tested accounts, shares set back every January)
| Growth a year / worst fall | 2013-19 | 2020-26 | 2023-26 | 2013-26 | Growth for each 1% of fall |
|---|---|---|---|---|---|
| Strategy A alone (the live plan) | +2.6 / 5.9 | +1.1 / 3.8 | +0.9 / 3.4 | +1.8 / 5.9 | 0.31 |
| Rebound 100, twice the size, alone | +11.2 / 12.7 | +20.5 / 18.3 | +22.0 / 15.6 | +15.7 / 18.3 | 0.86 |
| S&P 500 fund | +14.2 / 19.4 | +13.9 / 33.8 | +19.4 / 18.8 | +14.1 / 33.8 | 0.42 |
| Half Strategy A + half Rebound (2x) | +7.1 / 6.5 | +11.1 / 10.1 | +11.4 / 8.2 | +9.1 / 10.1 | 0.90 |
| Half Strategy A with Leaders (50%) + half Rebound (2x) | +10.0 / 7.4 | +14.7 / 10.8 | +13.2 / 7.9 | +12.4 / 10.8 | 1.14 |
| **Half Strategy A with Leaders (75%) + half Rebound (2x)** | **+11.5 / 7.9** | **+16.5 / 11.2** | **+14.0 / 7.9** | **+14.0 / 11.2** | **1.24** |
| the same, US costs 0.8% | +9.6 / 8.7 | +14.4 / 11.5 | +11.9 / 8.3 | +12.0 / 11.5 | 1.04 |
| the same, US one day late | +11.0 / 7.8 | +14.1 / 11.2 | +10.0 / 9.6 | +12.5 / 11.2 | 1.12 |

The Saudi and the US pot hardly move together (0.01 to 0.18 on a scale to 1). That is why the mix falls less than its parts.

## Cautions
- **A crash like October 1987 would cost the "twice the size" pot 28% with the list as it is, and up to 39% with other companies in the list** (next section). That is 14% to 20% of all the money when it holds half, plus whatever the Saudi half loses. The years 2013-26 had no such day.
- The US list was written from memory in 2026: companies that died are missing, and that flatters the growth. The comparison with random strong shares of the same list on the same days is the fair one, and the rule beat all of them in every set.
- Set A is a small list, and trading in the 1970s cost far more than 0.4%. It tests the pattern, not what a person could have earned.
- The rule does not work on Saudi shares (round 107). It needs an account that can trade US shares at low cost.
- Nothing here has been traded. The forward test on paper starts now, with the rule frozen in this folder (`rebound109.py`).

## Harder questions after the exam (24 December; opened data; nothing in the rule was changed or chosen from this)
**1. Does it hang on which companies are in the list?** (`third109.py`) The list was written from memory in 2026. So a random third of all companies was taken away, 40 times; the 100 most traded were chosen again from the rest.

| Growth a year: middle (lowest to highest) | 1980-89 | 1990-99 | 2000-03 | 2004-12 | 2013-19 | 2020-26 |
|---|---|---|---|---|---|---|
| Normal size | +4.3 (+3.2 to +5.6) | +8.4 (+6.4 to +9.8) | +10.7 (+6.9 to +14.7) | +4.6 (+3.0 to +6.3) | +4.8 (+2.9 to +6.6) | +7.4 (+4.4 to +10.1) |
| The list as it is | +4.8 | +8.2 | +10.5 | +3.8 | +5.6 | +10.3 |
| Normal size, worst fall | 16.6 (13.6 to 20.2) | 8.9 (7.2 to 13.4) | 7.6 (5.8 to 12.8) | 10.5 (6.6 to 12.6) | 6.0 (4.0 to 8.0) | 16.0 (11.1 to 19.5) |
| Twice the size, worst fall | 32.5 (26.6 to 39.2) | 17.0 (14.1 to 24.3) | 14.8 (11.4 to 24.5) | 20.6 (13.0 to 24.7) | 11.8 (7.9 to 15.7) | 30.8 (21.7 to 37.2) |

- **It made money in all 40 draws, in all six periods.** The edge does not come from a few names. Without the 100 shares that rose most it still made +4.4 / +4.2 / +6.0 a year (2004-12, 2013-19, 2020-26). Only companies that ended lower than they began: +1.5 / +2.4 / +3.1.
- **The falls were too kind.** In 2020-26 the list as it is fell 9.4% at normal size; all 40 draws fell more. The reason is the depth of the list, not the names: the 100th of a shorter list is a smaller company, and small companies fell harder in March 2020. With the 67 most traded of what is left (the same depth), 2020-26 fell 9.2% in the middle (6.8 to 11.7).
- So 2020-26 should be read as about +7% to +10% a year at normal size, not +10.3%.

**2. Does it hang on the length of the list?** With the 40, 50, 67, 80, 100, 120, 150, 200 and 300 most traded shares it made money in all six periods, every time. Lists of up to 100 shares fell 7.7% to 9.4% in 2020-26, longer ones 13.6% to 22.4%. Shorter lists trade less (53 to 88 times a year).

**3. The fall to be ready for.** The deepest October 1987 in the 40 draws: **20% at normal size, 30% at 1.5 times, 39% at twice the size.** The terminal and the plans below use these, not the 14.5 / 21.6 / 28.0 of the list as it is.

**4. The two pots through real crashes, 2004-26** (`crash109.py`). The Saudi side of 2004-12 comes from round 106's library (Strategy A by its price rules and ranker; its other two filters have no data that old). 2004-05 was a bubble whose gains will not come back.

| Growth a year / worst fall | 2004-08 | 2009-12 | 2013-19 | 2020-26 | 2004-26 | Ready for |
|---|---|---|---|---|---|---|
| Strategy A alone | +2.0 / 14.0 | +3.3 / 4.2 | +2.6 / 5.9 | +1.1 / 3.8 | +2.2 / 14.0 | 14 |
| Half A, half US 1.5 times | +4.5 / 12.0 | +4.1 / 5.5 | +5.6 / 5.1 | +8.5 / 7.8 | +6.0 / 12.0 | 15 |
| **Careful: half A with Leaders (50%), half US 1.5 times** | +15.8 / 13.3 | +10.6 / 7.7 | +8.6 / 6.3 | +12.1 / 8.6 | +11.6 / 13.3 | **15** |
| **Bold: half A with Leaders (75%), half US twice the size** | +22.9 / 18.3 | +14.2 / 10.8 | +11.5 / 7.9 | +16.5 / 11.2 | +15.9 / 18.3 | **20** |
| S&P 500 fund | -2.2 / 50.7 | +13.6 / 27.2 | +14.2 / 19.4 | +13.9 / 33.8 | +10.5 / 55.3 | 55 |

"Ready for" is the deeper of the plan's own worst fall since 2004 and what October 1987 would take through the US part with the unluckiest list. If New York 1987 and Riyadh 2006 came at the same moment: 27% (careful), 35% (bold).

**5. Is the mix chosen with hindsight?** (`walkmix109.py`) Each January from 2009 to 2026 the mix was chosen again among 99, from the past only. At a limit of 15% the choice was the careful mix all 18 times; at 20% it was the bold mix all 18 times. So the walk-forward result is the same as the table: 2009-26 +10.4 / 8.6 and +14.0 / 11.2. At some other limits (11%, 18-19%, 22% and above) the January choice was a different mix from today's.

**6. The waiting money** (`idle109.py`, `idlemix109.py`; arithmetic). On an average day only 14% of the US pot is in shares (28% at twice the size). Had the rest earned the 13-week US government rate less 0.25%:

| Growth a year / worst fall | 1972-2026 | 2013-19 | 2020-26 | 2023-26 |
|---|---|---|---|---|
| US pot, normal size | +6.2 / 14.5 becomes +10.1 / 14.2 | +5.6 becomes +6.1 | +10.3 becomes +12.8 | +10.7 becomes +14.7 |
| Careful mix | | +8.6 becomes +9.1 | +12.0 becomes +14.3 | +10.1 becomes +13.6 |
| Bold mix | | +11.5 becomes +12.0 | +16.3 becomes +18.4 | +13.7 becomes +16.8 |

(The Saudi accounts were rebuilt with today's ranker for this table; they differ from the stored ones by up to 2.8% in level.)

## The paper record (started 24 December 2026)
The rule is frozen. `fable/rebound100.py` writes each evening's list from fresh prices (3.5 years are enough) and follows two paper accounts from empty, one with the tested size and one with twice the size.
- **First list, close of 23 December 2026, for the New York open of 24 December: no orders.** Weather -1.10 (calm starts at -0.59), and no share of the 100 is at a stretch of -2.22 or lower. It is stored in `paper.json`, committed before that open.
- The producer was checked against the test (`checkpaper109.py`): the same 142 finished trades since 2 June 2025, and the same readings on each of the last 130 evenings. The first check failed on 3 of 60 trades because the producer's list held second share classes (GOOG next to GOOGL) that the test leaves out; those five were removed.
- Nothing runs by itself. A daily paper list needs the user's yes.

## Files
`PREREG.md` (plan, committed before the exam) · `exam109.py`, `exam109_us70.out`, `exam109_w90.out` (every variant) · `rebound109.py` (the daily form) · `replay109.py/.out` (line 7) · `risk109.py/.out` · `together109.py/.out` · `third109.py`, `third109_*.out` · `crash109.py/.out/.json` · `walkmix109.py/.out/.json` · `idle109.py/.out` · `idlemix109.py/.out` · `checkpaper109.py` · `paper.json` (evening by evening, as first written)
