# Round 150: before the index funds must buy. Failed, although the push is real

**In one sentence.** Shares that join an index beat the average Saudi share by 2.4 points in the week before the funds must buy them, and that held on years never looked at before. But the market itself fell in 18 of these 31 weeks, so the money a buyer keeps is +1.05% a time and could still be luck.

**What was tested.** MSCI and FTSE say weeks ahead which shares join their lists. On the index day the funds that copy these lists must buy at the close. The rule buys five sessions earlier at the open and sells to them at that close. The lists were made by search before any price was opened: 28 of 28 MSCI reviews and 16 of 28 FTSE reviews are proven complete (`list150.csv`, `indexdays150.csv`).

| | trades | index days | after 0.4%, average day | t | over the average share, before costs | t | won |
|---|---|---|---|---|---|---|---|
| **exam 2020-26** | 97 | 31 | **+1.05%** | 1.2 | **+2.40** | 3.0 | 58 of 100 |
| **exam since 2023** | 58 | 19 | **+0.94%** | 0.8 | **+2.52** | 2.3 | 53 |

There are no practice years: Saudi Arabia joined these indexes in 2019.

| Line of the plan | Came | |
|---|---|---|
| 0. At least 80 trades on 30 index days | 97 on 31 | holds |
| 1. Earns after costs, t of 2.5 | +1.05% (t 1.2), since 2023 +0.94%; at 0.8% +0.65 and +0.53% | **fails** (t) |
| 2. Beats the average share, t of 2 | +2.40 (t 3.0), since 2023 +2.52; after costs +2.00 and +2.12 | holds |
| 3. Better than luck (97.5 and 80 of 100) | 100.0 and 99.6 | holds |
| 4. One session late | +0.64%, since 2023 +0.85% | holds |
| 5. Not a few lucky ones | without the best three +0.68%, but one day (31 May 2022, 11 shares) brings 33% of the profit; a quarter was allowed | **fails** |
| 6. The account | +2.0% a year, worst fall 6.6; since 2023 +1.5% | holds |
| 7. Without 2024 | +0.59%, since 2023 +0.04% | holds, barely |

By year, average day after costs (over the average share): 2020 +7.95 (+5.27), 2021 -1.89 (-1.48), 2022 +1.68 (+4.68), 2023 +1.04 (+1.64), 2024 +3.44 (+3.94), 2025 -1.96 (+0.34), 2026 +3.38 (+6.41).

**Everything else that was announced** (after 0.4%, in brackets over the average share before costs):

| | 2020-26 | since 2023 |
|---|---|---|
| bought 3 sessions before | +0.41 (+1.20) | +0.82 (+1.52) |
| bought 7 sessions before | +0.59 (+2.35) | +1.87 (+3.52) |
| bought 10 sessions before | +2.22 (+3.47) | +3.93 (+5.26) |
| bought at the first open after the notice | +2.87 (+4.45) | +3.41 (+5.54) |
| sold at the open of the index day | +0.89 (+2.36) | +0.38 (+2.14) |
| sold at the next open after it | +0.91 (+2.31) | +0.49 (+2.30) |
| the five sessions after | **-1.64 (-1.76)** | -1.01 (-1.17) |
| easily traded shares only | +3.04 (+3.97) | +3.11 (+4.65) |
| MSCI | +0.78 (+1.43) | -0.35 (+0.77) |
| FTSE | +1.55 (+4.17) | +3.72 (+6.32) |
| standard, large or mid | +1.99 (+3.14) | +0.93 (+2.52) |
| small cap | +0.58 (+0.99) | +0.39 (+1.26) |
| new names | +0.59 (+1.84) | +0.65 (+2.11) |
| moved up (10 trades, since 2023 only 3) | +2.70 (+3.15) | +1.21 (+2.10) |
| while the average share rose | +2.93 (+1.68) | +3.10 (+2.22) |
| while the average share fell | -0.31 (+2.92) | -0.33 (+2.70) |
| moved down | -2.87 (-2.73) | -3.43 (-2.98) |
| deleted, the five sessions before | **-3.65 (-2.71)** | -3.37 (-2.37) |
| deleted, the five sessions after | -0.47 (+0.70) | +0.64 (+1.28) |
| all reviews, complete or not (131 trades) | +0.74 (+1.71) | +0.62 (+1.79) |
| early entries | none to judge | |

**Two rows look better than the rule** (bought right after the notice; easily traded shares only). They were seen after the exam, among 23 such rows. They are hints and no evidence, and the plan forbids a second version on 2020-26. Only new index days could judge them, from February 2027 on, with a rule written down before.

## Part B: buy what the funds dumped. Failed on every money line
| | trades | index days | after 0.4%, average day | t | over the average share | won |
|---|---|---|---|---|---|---|
| 2020-26 | 251 | 47 | **-0.98%** | -1.7 | -0.67 | 40 of 100 |
| since 2023 | 122 | 23 | -0.65% | -0.7 | -0.48 | 34 |

Only 0.6 of 100 sets drawn by chance did worse. The account lost 1.1% a year with a worst fall of 21.5. A share that is dumped at the index close does not bounce within a week.

## What is worth knowing, and is no rule
- **Do not buy a share on or right after the day it joins an index.** In the five sessions after, it fell behind the average share by 1.8 points (t -2.3); 62 of 100 fell, 73 of 100 did worse than the average share. The push of the week before was given back. Since 2023 it was weaker: 1.2 points, 59 of 100 fell.
- **A share that leaves an index falls before the funds sell, and at their close.** 2.7 points behind the average share in the five sessions up to the close of the index day (t -3.7), 78 of 100 fell. Most of it came on the index day itself: 2.2 points. In the five sessions after, no clear direction.
- The picture (`path150.json`; counts in `facts150.json`): the added shares climb 2.2 points over the average share until the index day and are back at zero six sessions later.

## Checks and faults, so that nobody has to guess
- Second calculation (`second150.py`, no shared code): every line of the rule the same. In part B it counts one trade more (252): share 4070 on 28 February 2022 had no close the evening before; one program skips it, the other uses its last price. Cut-data test: the same trades at four dates.
- The exam program stopped twice, after the result of the rule was printed: once at an empty side table (no early entry can be judged), once because a comment of mine had swallowed the end of a line. Both were repaired; the printed results before that point are the same to the letter, and nothing else was changed.
- 18 added shares could not be judged, because the price file has holes on 30 November 2022 and 30 May 2024 (the plan says so). They might have changed the average, in either direction.
- The FTSE list maker found that about five large or middle entries between October 2021 and the end of 2023 are missing from the search results. Most likely they lie in the reviews that are not counted. But the numbers that prove a list complete are numbers of new names; a share that only moved up could still be missing in a counted review.

**Closed.** 2020-26 is opened for index days. No second version, no early or late variant, no part of it.
