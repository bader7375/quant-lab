# Round 153, results (31 December 2026): eleven rules from the books that had not been tried here. None passed the gate; 2020-26 stays closed for all

Result over the average easily traded share after 0.4% a round trip, practice years 2004-19. Gate: above 0 with t 2 in Saudi **and** in 40 other countries (above 0 in at least 60 of 100).

| rule | book | Saudi, points over | t | trades | 40 countries, points over | t | above 0 in | gate |
|---|---|---|---|---|---|---|---|---|
| nr7 | Crabel | -0.35 | -11.5 | 27,677 | -0.40 | -24.4 | 1 of 40 | no |
| oops | L. Williams | -0.34 | -5.4 | 11,339 | -0.38 | -24.4 | 0 of 40 | no |
| stopvol | Wyckoff, T. Williams | -0.42 | -1.1 | 1,006 | -0.38 | -3.9 | 10 of 40 | no |
| nosupply | Weis | -0.50 | -1.3 | 623 | -0.39 | -3.8 | 11 of 39 | no |
| stage2 | Weinstein | +1.40 | +0.8 | 160 | -0.77 | -1.9 | 9 of 31 | no |
| vcp | Minervini | -0.29 | -1.2 | 3,260 | -0.16 | -2.1 | 13 of 40 | no |
| flag | Edwards and Magee | -1.36 | -2.4 | 811 | +0.03 | +0.2 | 16 of 40 | no |
| losers | De Bondt and Thaler, Dreman | -0.85 | -0.4 | 62 choices | -0.38 | -0.6 | 16 of 39 | no |
| calm | Haugen, Ang | -1.34 | -1.3 | 68 choices | -0.86 | -6.9 | 5 of 39 | no |
| dual | Antonacci | -0.52 | -1.3 | 130 choices | **+0.31** | **+5.3** | **32 of 39** | no (Saudi) |

In plain words:
- Most of the loss of the two quick rules (nr7, oops) is the cost: they return about what the average share returns, and 0.4% goes to the broker.
- Being strong for twelve months (dual) pays abroad, +0.31 points a month after costs, but not in Saudi before 2020. This is the trend effect of rounds 104-106, already followed on paper by the Leaders.
- calm: the calmest fifth of the Saudi shares grew +4.0% a year with a worst fall of 65%, every share together +7.1% with 73% (counted every 60 sessions). Less risk, yes, but also less money. Its authors promise the same money with less risk; not here.
- stage2: the only rule above 0 in Saudi, on 160 trades, too few to tell from luck, and below 0 abroad.

`check153.py`: signals do not change when later days are cut away; five rules agree with plain loops on made-up prices. The first run of `nosupply` asked only two of the three days for less money than the day before; the plan says all three. Repaired and run again (Saudi -0.36 became -0.50, abroad -0.33 became -0.39); nothing else changed. Kuwait does not load.
Nothing was tuned, nothing goes to the exam, nothing live changes.

## The eleventh rule: the ladder of 1901 ("it has never failed to win")

Read in the original: a New York broker's booklet of 1901 that promises 25 to 50% a year. Buy one lot when a good share falls under its average price, one more after every further fall of 1% (21 lots at most), sell all when the price is back. The same idea is sold today as a "grid" robot.

| practice years 2004-19 | Saudi | 40 other countries |
|---|---|---|
| ladders | 3,180 | 49,804 |
| ended with a gain | **86 of 100** | 86 of 100 |
| average gain of those, on the money set aside | +4.08% | |
| average loss of the others | **-19.81%** | |
| of every 100 won, the losers take back | **82** | |
| deepest paper loss of one ladder | -91.02% | not told: single old foreign prices may be wrong |
| all ladders together | +0.64% | +1.4% |
| the average share over the same days | +0.79% | +2.32% |
| difference | -0.14 (t -0.4) | **-0.92** (t -14.0), above 0 in 2 of 40 | 

What I had expected ("nine of ten win and the whole is worse than holding") came: 86 of 100. 15 of 100 ladders used all 21 lots; of those 64 of 100 won, after 384 sessions on average, and on average they gave -5.28% on the money set aside. Shares that never come back hold all the lots; that is where the loss sits.
A ladder does not lower the risk. It moves it out of sight, into a few very large losses. **Fails the gate; Livermore's "never average losses" stands.**
`second153.py` (plain loops, nothing shared but the prices) gives the same: 86 of 100, +4.08%, -19.81%, +0.64%, 82.

