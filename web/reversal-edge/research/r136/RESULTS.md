# Round 136 results: how far will a US share move? (25 December 2026)

**In one line:** the *size* of a share's moves can be forecast well, its *direction* cannot. The forecast sorts the shares very well and is good enough for a page, but its raw promises were up to 3 points too kind, so the page shows the lower figure that really came true.

Words: *floor X%* = the price X% below tonight's close; it *holds* when the share does not end below it on the date. *Ceiling* the same above. *Mark* = loss for wrong or over-confident chances, divided by the loss of always saying the long-term average; lower is better. *t* = how far from luck, 2 or more is good.

## The choice (2013-19)
| version | mark | |
|---|---|---|
| H the share's own last 500 windows | 0.931 | yardstick |
| B 60 closes and the bell curve | 0.900 | yardstick |
| L ladder of five averages | 0.858 | |
| LR + days of results | 0.850 | |
| **A + ten more facts, a plain formula** | **0.845** | chosen (simplest within 0.005 of the best) |
| M decision trees on the same facts | 0.846 | the learning machine adds nothing |
| AM average of A and M | 0.844 | |
| A + VIX, for information | 0.844 | |
| A taught with shuffled results | 1.038 | worse than saying nothing, as it must be |

## First exam, 2020-26: failed
| line | result |
|---|---|
| 1 honest within 2 points | fails: promises of 85 came true 83 times; ceilings since 2023: 82 |
| 2 better than both yardsticks | fails by a hair: floors against the bell curve +0.061 with t 1.9 (asked: 2); the other three hold |
| 3 it sorts (10%, 21 sessions) | holds: the 20 safest broke 3.5 of 100 at the floor (all shares 16.0) and 6.5 at the ceiling (19.5) |
| 4 with a report of results inside | fails: ceilings 85.0 -> 81.9 |
| 5 other times, percentages, shares | fails: ceilings since 2023 85.1 -> 82.2 |
| 6 41 other countries | holds: better than the bell curve in 41 of 41 |

Why: the size of the moves came within 5% of the forecast in every year but 2020 (+10%). The errors of single years come from the direction of the market: floors came 6 to 8 points short in 2022, ceilings 5 to 6 points short in 2010, 2013 and 2020, and the other side then held more than promised.

## Second attempt: one repair of the tail table, a fresh exam on 1994-2004
Chosen on 2010-19: four levels of wildness, made anew every quarter from all earlier years of the busy list (`choose136.json`).
| line | 1994-2004, never used before | 2020-26, already seen | 2013-19 |
|---|---|---|---|
| 1 floors | fails (85.3 -> 82.9 in 2000-04) | fails (85.3 -> 83.1) | holds |
| 1 ceilings | holds | fails (92.6 -> 90.3 since 2023) | holds |
| 2 better than both | **holds** (t 2.5, 5.0, 5.0, 4.4) | above 0 everywhere, t 1.8 for one of four | holds |
| 3 it sorts | **holds** (5.1 of 12.9; 6.8 of 17.5) | holds (3.5 of 16.0; 6.5 of 19.5) | holds (1.1 of 7.5; 1.5 of 10.5) |
| 5 floors, ceilings | fails, holds | holds, fails | holds, holds |

**Decision by the plan:** the third class gets the forecast (lines 2 and 3 hold in the fresh years, better than both yardsticks since 2020). The raw promise may not stand on the page, neither for floors nor for ceilings. The page shows the lowest figure that came true for such a promise in 1994-2004, 2013-19, 2020-26 and 2023-26:

| promised | 66 | 75 | 85 | 93 | 97 | 99.4 |
|---|---|---|---|---|---|---|
| floor, shown | 62 | 72 | 83 | 92 | 96 | 99.1 |
| ceiling, shown | 61 (of 63) | 73 | 83 | 90 | 95 | 99.2 |

## What a seller of options must know
- **Breaks come together.** In February 2020 the 20 safest shares broke their 10% floor 72 times in 100 (all shares 80). The next worst months: March 2025 19, March 2020 15, April 2022 14. In a normal month 0 to 5.
- When a floor of 10% broke within 21 sessions, the share ended on average 10% below it (2020-26). When a ceiling of 10% broke, on average 10% above.
- A forecast of the size earns nothing by itself: the option's price already holds the market's forecast. That is round 137.

## Limits
Dead companies are missing from the prices. Report dates are expected from last year's (within 5 sessions in 79 of 100 cases, more than 10 away in 15); 30 of the 198 shares have none, most of them foreign. The four taught times are 5, 10, 21 and 42 sessions, others lie on straight lines between them.
Cut-data test: 175,000 facts on five evenings, 0 different. No third attempt: whatever is shown later is this formula with this table.
