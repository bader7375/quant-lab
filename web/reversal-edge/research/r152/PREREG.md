# Round 152 plan (written 31 December 2026, before anything after 2019 was opened for it): every Saudi share's character

User: "Study saudi stock behavior. Stock by stock based on the market maker."
"Market maker" has two meanings and both are studied: the hidden big player who, people say, moves a share (seen only through what he leaves behind: false breaks, closing pushes, shakeouts, jumps
that hold or fail), and the official market makers the exchange has licensed since the end of 2022 (named firms that must keep a buying and a selling price in a share).

Words: *habit* = something measured on one share over a year. *Lasts* = the order of the shares by that habit looks the same in the next years (rank correlation; 0 = no memory, 1 = the same order).
*Dip* = a close two standard deviations or more under the share's own 20-session VWAP. *Own dip record* = what the share's own dips of the last five years made over the average share, pulled toward the average of all shares.

## What the practice years said (nothing after 2019 was read, except part C, which is about 2023-26 by its nature)
- **19 habits** (`habits152.py`). Next year's order looks like this year's for 13: size of a trade 0.83, moves with the market 0.68, gap between buyer and seller 0.68, price moved per riyal 0.66, calm 0.64,
  limit days 0.55, closing push 0.55, lower shadows 0.52, goes its own way 0.45, wild days 0.37, night moves 0.34, gaps closed 0.28, money in bursts 0.23.
  **The famous tricks do not last:** false breaks down 0.10, false breaks up 0.09, winning back falls 0.12, keeping jumps -0.04, holding up on bad days 0.00. A share that shook out weak holders last year does not do it more often this year.
- **Own dip record** (`own152.py`, `dips152.py`): it lasts. Dips of the best third did 0.8 points better than those of the worst third the next year, in 10 of 11 years; sorted by the share's other records: nothing;
  with the names mixed, the real names won against 100 of 100 mixes. US: 23 of 27 years (there a part of it is simply the better share: 0.27 of 0.47). 40 other countries: 39 of 40, +0.6 points (t 7.6), and it is about dips,
  not about the share in general (random buying days sorted by the same record: nothing).
- **It is smaller than the cost of a trade in Saudi:** best third -0.18% over the average share after 0.4%. A mark that joins it with 15 other facts, taught on the other countries: best tenth of Saudi dips +0.6% (t 1.6). Under the bar of 2: **no trading rule goes to the exam.**
- **As a chooser among Strategy A's kind of signals it is worse than today's order:** 2.2 points under the day's average candidate; the most volatile first 2.9 points above it. **Stopped.**

## Part A. Which habits last, 2020-26 opened once
Three windows: 2017-19, 2020-22, 2023-26 (live panel; the number of trades ends in April 2020, so the size of a trade cannot be judged).
A habit lasts if its rank correlation is 0.25 or more from 2017-19 to 2020-22 and from 2020-22 to 2023-26.
Line 1: at least 9 of the 12 habits that lasted in practice last again. Line 2: at least 4 of the 5 tricks stay below 0.25 in at least one of the two steps.
The page's character card shows only habits that last, and says of the tricks that they do not.

## Part B. The own dip record, 2020-26 opened once
1. Saudi: dips of the best third minus dips of the worst third above 0 with t 2 or more in 2020-26 (months as groups), and above 0 in 2023-26.
2. Better in at least 5 of the 7 years.
3. Sorted by the share's other records: less than half of that difference.
4. The real names beat at least 95 of 100 mixes.
5. 40 other countries, 2020-26: average difference above 0 with t 2 over the countries, above 0 in at least 27.
All five hold: the character card shows the record and says what it was worth. It stays a description: the money line failed in practice.
Shown too: after 0.4% and 0.8%, dips of 1.5 and 2.5, records of 3 and 10 years, a day late.

## Part C. The official market makers (description, no verdict)
129 main-market shares with a known start date (March 2024 to July 2026), 100 sessions before against 100 after, compared with the 15 most similar shares that had none; the same with made-up start dates 110 sessions earlier.

## Checks
`check152.py`: cutting the data changes no habit, record or dip before the cut; records worked out by hand on a small made-up table.
