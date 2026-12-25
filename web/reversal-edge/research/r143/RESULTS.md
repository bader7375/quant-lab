# Round 143 results: read the options instead of trading them (25 December 2026)

**In one line:** no. Option prices do not tell which shares rise. The tenth of the shares that five published signs liked most made the same as the average share in the next two weeks: **-0.01 points in 2020-26 (t -0.2), -0.10 in 2023-26 (t -1.5)**. One of six lines holds, all had to. No mark goes on the page.

Words: *points* = percentage points more or less than the average share of the same list. *Swing charged* = the yearly swing an option's price stands for. *t* = how far from luck; 2.5 was asked. 1,218 evenings in 2020-26, 616 shares with a mark on an average evening, 10 sessions from the next open.

## The five signs, each alone (ranks 1-1,000; favourites = highest tenth)
| sign | 2020-26 (t) | 2023-26 (t) | the page's 200, 2020-26 (t) |
|---|---|---|---|
| calls dear against puts | +0.07 (1.2) | +0.03 (0.5) | +0.02 (0.3) |
| cheap protection (smirk) | +0.15 (1.5) | +0.12 (0.9) | +0.10 (0.7) |
| calls got dearer in four weeks | +0.07 (1.2) | +0.03 (0.4) | -0.05 (-0.5) |
| dear against the past swing | -0.17 (-1.8) | -0.22 (-1.7) | -0.32 (-2.3) |
| steady option price | +0.09 (1.1) | +0.05 (0.5) | +0.03 (0.2) |
| **all five together (the mark)** | **-0.01 (-0.2)** | **-0.10 (-1.5)** | **-0.03 (-0.4)** |

Four of the five still point the way the papers said, at about a tenth of the size the papers found, and none is safe from luck. One points the other way. For comparison: one round trip costs 0.4 points.

## The lines
| line | | |
|---|---|---|
| 1 favourites, ranks 1-1,000 (t 2.5; since 2023 t 1) | -0.01 / -0.10 | fails |
| 2 the page's 200 | favourites -0.03 / -0.11, lowest tenth +0.03 | fails |
| 3 ranks 1,001-2,000 | 169 shares on the middle evening, 200 were asked for (-0.01 / -0.04) | not judged |
| 4 against 200 random marks with the same habits | better than 80% (95 asked) | fails |
| 5 beside strength, last 20 sessions, own swing and size | +0.02 from the lowest to the highest place (t 0.3) | fails |
| 6 four of five signs above 0 | 4 of 5 | holds |
| 7 neighbours above 0 in both windows | 0 of 7 | fails |

Neighbours, 2020-26 / 2023-26: highest 5% -0.00 / -0.12; highest 20% +0.01 / -0.05; 5 sessions +0.03 / -0.01; 20 sessions -0.06 / -0.25; one open later -0.06 / -0.14; marks a week old -0.06 / -0.15; without the dividend -0.07 / -0.14.
By year: 2020 +0.34, 2021 -0.16, 2022 +0.25, 2023 -0.19, 2024 -0.10, 2025 -0.07, 2026 -0.09.

## For information
- As a trade of their own (ten sessions, 0.4% costs): favourites +0.11% in 2020-26 and -0.05% in 2023-26 a trade; the average share without costs +0.53% and +0.46%.
- Among the buys of Rebound 100 (2020-26): 205 with a mark above the middle made +3.05% a trade, 272 below it +2.37% (t 0.7). That is no proof of anything, and the rule stays as it is.

## What this says
The signs came from years up to 2012 and were published by 2018. Then everybody could read them, and the small rest is far below the cost of a trade. This was the last way of round 137's question ("how can the forecast of swings earn money?") that I could test honestly with free data.

## Checks
- *Second calculation* (`second143.py`, plain code): the signs of 24 evenings straight from the raw files, one contract at a time: 6,994 values, the same to four digits. Mark and favourites from tables only: -0.014 / -0.103 for 2020-26 / 2023-26, the five signs the same.
- *Cut-data test:* the marks of six evenings made again with nothing later than the evening: 22,429 values, the same.
- *Rehearsal:* on invented results the exam's code gave back 2.01 of 2.00 points put in.
- *Weakness:* companies that are gone since are missing in my list, and the source has quotes on 1,277 of about 1,900 evenings.
- *My guess:* line 1 one in five, all lines one in twelve. It did not come.
