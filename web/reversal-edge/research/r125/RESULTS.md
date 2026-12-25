# Round 125 results: the January rebound in older years (25 December 2026)

**Short answer: it held there too. In the 16 turns from 1989/90 to 2004/05, which nobody here had looked at, a copy of the rule that needs prices only made +3.99% a turn after costs. All three lines hold.**
Over all 37 turns since 1989 the copy lost money three times, at worst -3.4%.

Why a copy: the daily worth of the funds only begins between 1998 and 2005. The copy buys the funds furthest below their own average price instead of the ones furthest below their usual gap. Step 1 checked it on the years already open: +4.05% a turn, the real rule made +3.68%. It is a fair copy.

| | **16 turns 1989/90-2004/05 (new)** | 21 turns 2005/06-2025/26 (known) | all 37 |
|---|---|---|---|
| average after 0.4% costs | **+3.99%** | +4.05% | +4.02% |
| above 0 | **14** (in the other 2 no fund had fallen, nothing was bought) | 18 | 32 |
| worst turn | **+0.4%** | -3.4% (2015/16) | -3.4% |
| deepest point on the way | **-1.5%** | -8.0% (January 2016) | -8.0% |
| the same choice in the other eleven months | +0.60% | +0.73% | |
| costs of 1.2% instead of 0.4% | +3.26% | +3.22% | |

| line | | |
|---|---|---|
| 1 | average +1.0% or more, above 0 in at least 11 of 16 | holds (14) |
| 2 | better than the same choice in the other months, t 2 or more | holds (+3.38 points, t 3.8) |
| 3 | after what safe bills paid (0.4% a turn then), t 2 or more | holds (+3.57%, t 4.2) |

By ten years: 1989-98 +2.9%, 1999-2008 +7.1%, 2009-18 +3.1%, 2019-25 +2.6%. The eleven turns before 2001: +3.0%, 9 above 0, none below. One day later: +4.15%. Without any payouts: +3.36%.

## What it does not show
- The two studies behind round 123 found the effect in the 1990s. So the old years are no surprise; new is that *this rule* made money after costs there, and how small its losses were.
- Yahoo has only 25 to 121 of the funds of that time. Most of the others were merged. Line 2 compares months inside the same list and is the fairest line.
- In the 1990s prices moved in steps of 0.125 dollars, about 0.9% for such a fund. Real costs were above 0.4%; at 1.2% the average is still +3.3%.
- Three losing turns in 37 do not mean that the next one cannot be worse. The basket holds bonds; a jump of interest rates in January hurts it (2021/22), a panic too (January 2016).

## Mistakes found and repaired on the way
- The first run on the known years showed +23.5% for 2025/26. One price was wrong: the fund DHY put ten shares together and Yahoo did not carry it back (+903% in a day). Repaired by a rule written down before the old years were opened (addendum A); the turn is +1.0%. `known125_first.out` is kept.
- Two old turns without a purchase had no dates for the comparison with bills, line 3 printed "nan". Now they count as 0% while bills are paid (addendum B). `old125_first.out` is kept.

The rule of round 123 is not changed. `PREREG.md` · `old125.py` · `known125.out/.json` · `old125.out/.json`.
