# Round 127 results: the fear gauge does not make a safe trade (25 December 2026)

**Short answer: no. It ends at step 1.** Buying the whole basket of income funds whenever all of them are unusually cheap made too little money for its falls. The years 2020-26 were not computed.

44 versions were tried on the practice years 2005-12 and 2013-19 (`design127.out`). Only 3 made money in both periods in at least 60% of the trades, about twice a year. The best of them (in when the gauge is at -1 or lower, out after 40 sessions):

| | growth a year | worst fall | trades a year | above 0 | average trade |
|---|---|---|---|---|---|
| 2005-12 | +3.8% | **40.4%** | 1.8 | 71% | +2.7% |
| 2013-19 | +2.1% | 13.4% | 2.4 | 65% | +0.9% |

Its neighbours fail (after 20 sessions, after 60 sessions, or in at -1.5), and the plan asked for good neighbours. So no rule was chosen.

**Why it fails.** The gauge says how frightened savers are, not when they stop. In September 2008 it was at -1.1 and the basket lost another 38% before it turned. A deeper line (-2, -2.5) comes too seldom, and 2008 is still in it.

**What it teaches.** The trades that began in November and December were the good ones (+5.2, +3.2, +10.4, +0.5, +0.7, +4.8, +3.6, +3.0, +3.7, +6.0%). The money is in the *date* (the end of the tax selling, round 123) and in the *choice* among funds (round 114), not in the average gap. The two-order way that works is the January one.

`PREREG.md` · `gauge127.py` · `design127.out`.
