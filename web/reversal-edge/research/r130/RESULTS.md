# Round 130 results: the January rebound does not work in single US shares (25 December 2026)

**Short answer: no. None of the four versions passed step 1, so the turns 2019/20 to 2025/26 were not computed.** The January rebound stays a trade in income funds only (round 123).

15 turns, 2004/05 to 2018/19, 40 shares each, bought at the end of December, sold at the first open of February, 0.4% costs:

| | average turn | above 0 | worst turn | over the average share of the same evening | the same choice in the other months, over the average share | difference (t) |
|---|---|---|---|---|---|---|
| L, the deepest fall of the year, wide list | +3.3% | 9 of 15 | **-19.7%** | +2.0 | +0.5 | +1.5 points (0.6) |
| L, big list | +2.7% | 11 of 15 | **-17.8%** | +1.3 | -0.1 | +1.4 (0.7) |
| M, learned score, wide list | +0.9% | 9 of 15 | -13.1% | -0.4 | +0.1 | -0.4 (-0.5) |
| M, learned score, big list | +0.9% | 9 of 15 | -11.5% | -0.5 | +0.1 | -0.6 (-0.8) |

- Before 2004 it was better (1991-2004: +7.0% and +7.6% a turn), as the books say. Since then it is a lottery: +27% in January 2012 and +30% in 2019, but -13%, -12% and -20% in 2005, 2015 and 2016.
- **The learned score learned the old Januaries well (1991-2004: +3.7 points over the average share, t 2.6) and then stopped working.** A pattern everybody knows gets used up.
- **Why funds and not shares?** For a fund we know what it is worth every evening. We buy only those whose price fell more than their worth, so there is something that must come back. A single share that lost half its price may simply be worth half.
- Weakness of the data: companies that no longer trade are missing, which makes these numbers better than they really were. It only strengthens the no.

`PREREG.md` · `lib130.py` (25 facts for 2,466 shares on 576 month-ends; the price level was thrown out before the run, because Yahoo rewrites it after later splits) · `judge130.py` · `design130.out`.
