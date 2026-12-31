# Round 151 plan (written 31 December 2026, before anything after 2019 was opened for it): walk-forward, VWAP ideas, footprints

User, 31 Dec 2026: "Let's try walk forward test. Let's try vwap ideas, I will give examples and be creative, (vwap with standard deviation, with Atr channel. Etc..)
Study saudi stock behavior. Stock by stock based on the market maker. Read books and learn new things. Read 100 books and takes what do you think is useful. Do a round"

Words. **Walk-forward** = every January the settings are chosen again from the past only, then traded for one year; only the traded years count. **VWAP** = the average price
paid, weighted by how much was traded. **ATR** = the usual daily range. **Over the average share** = result minus what the average easily traded share made on the same days.
**t** = how far from luck, about 2 or more is good. **Rank link** = does the order of the shares by the mark look like the order of their later results (0 = no, 100 = the same order).
**Practice years** = up to 2019. **Exam years** = 2020-26, with 2023-26 as a check of its own.

## What the practice years said (nothing after 2019 was read for parts B and C)
- **B, the VWAP family** (`family151.py`): 8 lines (last 20 / 60 / 250 sessions, since 1 January, since the year's low, since the year's high, since the day with the most money, the holders'
  average cost) x standard deviation or ATR bands x 3 widths x 5 behaviours (bounce, back inside the band, breakout, touch, cross) x 3 market states = 576 rules. Walk-forward in Saudi 2009-19:
  the best rule of each January had promised +4.4% a trade over the average share and paid **-1.4%** (correction of 31 December, after the exam: the promise over the average share was +2.2%; +4.4% was the promise in money); better than the average share in 4 of 11 years. Best 5, 20, 60: -1.6, -0.7, -0.7. No choosing at all: -0.6.
  US, 300 largest, 27 years: best rule -0.1%; it worked in 1993-2002 (+1.0) and stopped (-0.5, -1.2). **The practice gate failed, so no VWAP rule can become a candidate whatever 2020-26 says.**
- **Does the V in VWAP help?** The same 576 rules with plain averages: Saudi 2013-19 -0.40 plain, -0.46 with volume; US -0.22 and -0.22. No.
- **A machine that ranks shares by 40 volume and price facts**, taught anew each January: rank link +3.5 to +6.4, top ten +0.1% over the average share after costs (t 0.5). Not money.
- **C, the footprints** (`feet151.py`): the gap between VWAP and the plain average does say something, and two more signs of big money do. Three equal votes, nothing learned:
  late (VWAP above the plain average of the month: late buyers are trapped, bad), day (price above the VWAP since the biggest-money day: those buyers are winning, good), breaks (frequent false
  breaks downward, bad). Directions were fixed on Saudi 2004-19. There the mark's rank link with the next 20 sessions was +6.5 | +4.9 | +3.5 | +8.9 in four periods (all +5.8, t 5.8), and +3.0 (t 5.7)
  after eight ordinary signs were taken out. In 40 other countries, where nothing was chosen: +2.5 (t 6.0), above 0 in 35 of 40. As a book of its own (20 places): 3 to 5 points a year over
  holding every share, t 1.5: **not proven, so no trading rule**. Joined with the live stock ranker: its best tenth did not get better (-0.2 to +0.1 points): **the ranker stays**.

## Part A. The walk-forward test of the rule you trade (Strategy A)
`live151.py`. Its 2020-26 results are known, so this is a check for hindsight, not a search: **nothing in the live rule changes, whatever comes out.**
Menu, fixed now: depth of the fall 4 x how bad the market must be 4 x sessions held 4 x which share first 4 x places 3 x buys a day 2 = 1,536 settings, today's among them.
Each January from 2016 the setting with the best growth per worst fall since 2013 trades the coming year (live gates, 0.4% a round trip, idle money earns nothing).
Lines:
1. The walk makes money in 2016-26, 2020-26 and 2023-26.
2. It keeps at least half of today's rule's growth per worst fall in 2016-26 (then today's numbers are not mostly hindsight).
3. In at least 6 of the 11 Januaries the choice buys the most volatile share first, today's order, and at least 3 of the other five settings are within one step of today's.
4. The best setting of seven years picked out of fourteen falls below the middle of the menu in the other seven years in less than 40% of all 3,432 splits (about 50% = the choice is luck).
Shown too: chosen from the last five years only; chosen by a setting and its neighbours together; 0.8% costs; a day late; the price-only rule on 2004-19.

## Part B. The VWAP walk, 2020-26 opened once, for information
Same machine (`walk151.py`), live Saudi panel, choices each January 2020 to 2026. Lines (expected to fail): the best rule over the average share after 0.4% above 0 with t 2 in 2020-26 and above 0 in 2023-26;
the same for the average of the best 20. Also: with volume better than plain in at least 5 of the 7 years.

## Part C. The footprint mark, 2020-26 opened once
Saudi, live panel, easily traded shares, every fifth evening, result of the next 20 sessions from open to open.
1. Rank link above 0 with t 2 or more in 2020-26, and above 0 in 2023-26.
2. After the eight ordinary signs are taken out: above 0 with t 1.65 in 2020-26, and above 0 in 2023-26.
3. The best fifth above the average share and the worst fifth below it, in both windows.
4. 40 other countries, 2020-26: average above 0 with t 2 over the countries, above 0 in at least 24.
5. Luck: better than 95% of 200 runs in which every share carries another share's mark.
6. One evening late: above 0 with t 1.65.
All six hold: the page may show "Footprints" beside a Saudi share's VWAP picture, with its small size said in plain words. It enters no list, no map, no ranker. One line fails: it is shown as a failed idea only.
Information without a verdict: the three votes one by one, 5 / 40 / 60 sessions, beyond the live ranker, the book of 20 places at 0.4% and 0.8%.

## Checks
`check151.py`: a second, slow calculation of the lines and the mark; cutting the data at six dates changes nothing before the cut.

## Added before the exam was opened (31 December 2026)
The truncation test found one fault: when a price stood completely still for weeks (one share in 2002) the band had no width and rounding decided. Such a day now has no band (unknown), and the scale used
inside the calculation comes from a share's first price, not from its middle one. All practice numbers above were run again: not one of the 6,336 yearly results changed. `exam151.py` holds the exam as planned here.
