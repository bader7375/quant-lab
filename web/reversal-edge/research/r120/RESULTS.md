# Round 120 results: does the picker keep its promise? (24 December 2026)

**Short answer: with the two pots of the terminal (Saudi plan and Rebound 100), yes, at every limit. With the discount book as a third pot, no: March 2020 broke it.**

"Asked for" = the largest fall the owner can bear. Each January from 2010 to 2026 the picker takes the mix that grew most since 2005 without falling more than that, and the owner follows it for the year. "Got" = what then really happened, 2010-26.

| asked for a fall of at most | two pots: growth a year / worst fall | three pots: growth a year / worst fall |
|---|---|---|
| 8% | +4.3 / 4.8 | +8.2 / **13.7** |
| 10% | +4.3 / 4.8 | +10.2 / **13.0** |
| 12% | +8.8 / 7.7 | +12.8 / **15.4** |
| 15% | +11.1 / 9.9 | +15.1 / **20.0** |
| 20% | +12.7 / 11.2 | +15.6 / 16.6 |
| 25% | +12.4 / 9.7 | +14.7 / 14.5 |

| line | | |
|---|---|---|
| 1 | two pots: worst fall at most a quarter above the limit (10, 15, 20%) | holds (4.8, 9.9, 11.2) |
| 2 | three pots: the same | **FAILS** (13.0, 20.0, 16.6) |
| 3 | three pots have more growth per point of fall than two, 2010-26 and 2020-26, in two of three limits each | **FAILS** |

**Why the two pots kept it.** The years before 2010 held the Saudi crash of 2006 and the world crash of 2008, so the picker was careful from the start; nothing later was as bad. It also chose the same mix in every single January, for every limit.
**Why the three pots did not.** The discount book fell only 9% in 2008 but 15% in 2020. Before 2020 nobody could see that in its record. In 2010-19 and since 2023 the three-pot account was better in both ways (limit 15%: +15.0 / 6.5 against +8.9 / 8.8,
and +11.6 / 4.1 against +13.1 / 7.5 with less growth but half the fall).

What to keep in mind: the pots were designed on data up to 2019, so 2010-19 tests only the choice of the mix, not the pots. In 2020-26 both are tested: two pots with a limit of 15% made +14.3 / 9.9, three pots +15.4 / 20.0.
A margin (only mixes whose past fall was at most 80% or 67% of the limit) does not repair the three pots: 12.8 / 15.4 and 10.2 / 13.0 for a limit of 15%.

A bug on the way: the first run divided the first year by the last day of 2026 and chose the same mix for every limit. It was seen at once (identical rows), fixed, and three known accounts are now checked in the output.

`PREREG.md` (pushed before the run) · `promise120.py/.out/.json`.
