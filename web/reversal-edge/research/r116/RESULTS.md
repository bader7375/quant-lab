# Round 116 results: three small questions, three times no (24 December 2026)

**Short answer: nothing here goes further.** Each question had its own bar on the years up to 2019, written before the run. All three missed it, so their 2020-26 was not opened.

| Question | Bar | Got | |
|---|---|---|---|
| A. Can a fund that pays when US shares fall protect the discount rebound? | worst fall a quarter smaller AND more growth per point of fall, in 2007-12 and in 2013-19 | 2007-12 yes (1.77 against 1.29); 2013-19 no (1.99 against 2.32, worst fall 3.7 against 3.9) | **NO** |
| B. Can a learned score tell when a storm is over? | best third of the days above the worst third in 7 of 10 two-year blocks, and right on Saudi storms | 6 of 10 | **NO** |
| C. Can a learned score tell which sudden big moves go on? | best fifth at least 1.0 point above the list in 20 sessions, in each of three windows | +0.51, +0.28, +0.12 | **NO** |

## A. Crash protection (growth a year / worst fall, growth for each point of fall in brackets)
| | 2007-12 | 2013-19 | orders a year |
|---|---|---|---|
| no protection | +11.8 / 9.1 (1.29) | +9.1 / 3.9 (2.32) | |
| **the plan: slope of 120 sessions** | +10.8 / 6.1 (1.77) | +7.3 / 3.7 (1.99) | 72 |
| slope of 60 sessions | +10.6 / 6.0 (1.76) | +7.3 / 3.6 (2.03) | 75 |
| slope of 250 sessions | +10.1 / 6.3 (1.60) | +7.5 / 3.7 (2.05) | 72 |
| half of it | +11.3 / 7.5 (1.51) | +8.2 / 3.7 (2.20) | 34 |
| slope of the held funds themselves | +10.2 / 5.7 (1.78) | +6.5 / 3.6 (1.83) | 100 |
| only while the US market is in a storm | +11.6 / 6.1 (1.90) | +8.9 / 3.9 (2.28) | 12 |
| only while it is not | +10.9 / 9.0 (1.21) | +7.4 / 3.7 (2.04) | 64 |
| the full value of the funds | +7.8 / 5.5 (1.41) | +2.3 / 8.4 (0.28) | 137 |

It worked like an insurance: it paid in the autumn of 2008 and cost about 1.8 points a year in the seven good years after. "Only in a storm" is the cheapest form, but in 2013-19 it still changed nothing for the better.

## B. How long do storms last? (34 countries, 1,077 storms, up to 2019)
The score failed, but the counting is useful as plain information:
- A storm lasted 20 sessions in the middle. A quarter lasted more than 45. One in ten lasted more than 64.
- The next 40 sessions of the index, on average: from any day +1.5% (59 of 100 up). By the age of the storm: 0-10 sessions +1.2%, 10-20 +0.9%, 20-40 +0.6%, 40-60 +0.4%, 60-90 +2.0%, more than 90 +2.8%.
- By depth: at -2.53 or lower about +2%; shallower than that +0.8 to +0.9%.
- The learned score: inside a quarter-year the order was right on average (rank link +0.100, t 2.8), but the best third beat the worst third in only 6 of 10 two-year blocks. On the Saudi index (25 storms, 875 days):
  best third +3.2%, middle third +6.4%, worst third +2.3%. That is not a usable order.
- Do not read "+2.8% after day 90" as a signal: these are few storms, many of them from the same world crash.

## C. Sudden big moves of the 200 most traded US shares (7,222 events, up to 2019)
Points above the average of the list over the next 20 sessions (number of events in the file):
| | 1990-99 | 2000-07 | 2008-13 | 2014-19 | all, t by month |
|---|---|---|---|---|---|
| all jumps up | +0.59 | +0.46 | -0.02 | +0.19 | +0.31, 1.0 |
| all drops | -0.80 | +0.18 | -0.41 | -0.20 | -0.28, -2.4 |
| drops of 6 normal swings or more | -2.23 | -0.38 | -0.98 | -0.10 | -0.80, -4.0 |
| learned score, best fifth | | +0.51 | +0.28 | +0.12 | +0.28, 1.1 |
| learned score, worst fifth | | -1.28 | -1.89 | -1.23 | -1.39, -4.5 |

- The score can say what to **avoid** (its worst fifth lagged by 1.2 to 1.9 points in every window), not what to buy. Costs are 0.4, so its best fifth is not worth a trade.
- A very sudden drop of one share on heavy trading is not a rebound by itself: on average it goes on. (Rebound 100 buys other things: strong shares after a three-day dip, and deep falls while the whole market is in a storm.
  Whether this score would help it can no longer be tested cleanly, because its years are used up.)
- Weakness: only companies that still trade in 2026 are in the list. That flatters the drops, so the truth about drops is probably worse, not better.

## Files
`PREREG.md` (pushed before any run), `hedge116.py/.out`, `data116.py`, `storm116.py/.out`, `events116.py/.out` (every line that was run).
Two things differ from the plan, both for lack of data: 34 countries instead of about 40 (indexes with under 1,500 days were left out), and the Saudi index is this project's own market line, because Yahoo's price feed has none.
