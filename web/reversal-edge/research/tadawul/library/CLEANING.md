# The 2001-2020 Tadawul library: what was cleaned

Source: the user's upload of 2026-12-13, `Tadawul_stcks.csv.zip` (SHA-256 f3fddf4c...dc5ee1; the CSV inside e6d7cc92...a156a,
74.6 MB). 593,819 rows, 199 stocks, 2001-12-31 to 2020-04-16 (most stocks end 2020-03-05; 8 run to 2020-04-16).
Made by `../clean_library.py`; loaded by `../library.py`. Every count is in `cleaning.json`.

## It is the same data the old rounds used
Rounds 27-40 used a copy of this file that was never saved in the repo (the old `eng/tad` folder). Check: with the old copy's 193
stocks and the round 27 rules, the market momentum this file gives for 2003-2012 equals the history saved from the old copy
(`daily/restore/ms_hist_pre2013.json`) on all 2,661 days (largest difference 0.00). The 6 extra stocks were listed in 2019.

## What was changed (nothing is invented)
| rule | rows | why |
|---|---|---|
| a row with no close, or a close of zero | 1,165 dropped | placeholders for days without trading (1,164 of them have no volume either) |
| a one-day spike: close more than 25% away from both the day before and the day after, which agree within 10% | 2 dropped | bad prints: 2180 on 2002-03-04 (5.40 between 13.15 and 13.15, 100 shares) and 8030 on 2017-07-26 (24.76 while the day traded 34.32-34.98) |
| an open of zero, or outside the day's low-high range by more than 1% | 248 opens set to missing (2 in 2001, 246 in 2002) | impossible values; the engine then uses the close as that day's open, the fallback the live pipeline uses for the 5,291 opens the file itself leaves empty |

Left as they are (counted only): 5,531 rows without a high or low; 115 closes outside the day's high-low by more than 2% (113 of
them in 2016-2018, mostly thin stocks, when the close could come from a closing auction outside the continuous-trading range; 2
in 2005-2006); 2,838 rows with no
volume (the test panel treats those days as "no trade").

## Known breaks (`events.csv`; the loader handles them)
- **4180, 2005-01-09: +42.5% overnight** and **4180, 2005-10-09: -26.0% overnight**. Both far beyond the 10% daily limit, with the
  open already at the new level and no return the next day. Their sizes match a 30% capital cut (17.05 x 10/7 = 24.36) and a
  1-for-3 bonus issue (46.10 x 3/4 = 34.58), which the file did not adjust for. The cause is inferred from the size; the file does
  not say. The loader cuts 4180 into three separate pieces at these dates by default, so no return or trade spans either jump.
- 53 holes of more than 20 days without a row for one stock (mostly thin trading in 2002-2003; 4061 from 2007-01 to 2008-02, 7040
  from 2011-05 to 2012-03, 4130 from 2013-04 to 2014-04; 6 stocks from 2020-01-23 to 2020-03-08, 1213 from 2019-12-12 to 2020-01-26). The price change across a hole is
  kept; the engine leaves it out of every stretch and market reading.
- No other move beyond 25% that stays. The 2006 market-wide split is adjusted (no jump there). Moves above the 10% limit that
  stay (398 in 2002-2020, 333 of them in 2002-2006) are tick-size steps on low-priced stocks and real limit moves in the 2004 and 2006 crashes;
  only the two 4180 events look like unadjusted company events in 2003 to mid-2013.

## Earlier numbers corrected
Before cleaning I reported "384 one-day moves beyond 25% in 22 stocks". Most of those were the zero-price placeholder rows. The
true count is 11 moves in 8 stocks, listed above.

## Limits that cleaning cannot fix
- **Survivorship**: only companies still listed in 2020 are in the file. Companies that left the market earlier, for example
  after a collapse, are missing. That flatters any rule that buys falling stocks. How many are missing is unknown from this file.
- A bonus issue smaller than 1-for-9 drops the price by less than the 10% daily limit and cannot be told apart from a real fall
  in this file. After 2012 the file agrees with Yahoo (which adjusts for bonus shares) on 97.8% of daily moves for the median stock,
  so such events look adjusted, but before 2012 there is no second source to check against.
- The value traded divided by the volume equals the close on almost every row (the median ratio is 1.000 to 1.002 in every year), so prices and
  volumes were adjusted together, which is the consistent way.
