# Round 153 plan (written 31 December 2026 before any of these rules was run): ten rules from the books that nobody had tried here

User: "Read books and learn new things. Read 100 books and takes what do you think is useful. Do a round"

The shelf of 100 books (`fable/books.py`) says for each book what our own tests found. Most of their rules were tested in rounds 27-152. Ten were not. Each is taken as its author states it, one setting, no tuning.
All: long only, seen at the close, bought at the next open, 0.4% a round trip, result **over the average easily traded share** on the same days.

| name | book | rule | held |
|---|---|---|---|
| nr7 | Crabel 1990 | the day with the narrowest range of seven; within three sessions the first close above that day's high | 5 sessions |
| oops | L. Williams 1999 | opens under yesterday's low and closes back above it | 5 |
| stopvol | Wyckoff 1910, T. Williams 2005 | a new 20-session low on 2.5 times the usual money, closing in the upper half of the day | 20 |
| nosupply | Weis 2013 | above its rising 60-session average, three lower closes in a row, each on less than the usual money and less than the day before | 10 |
| stage2 | Weinstein 1988 | first close above the 150-session average after at least 50 of 60 closes under it, the average no longer falling, on twice the usual money | 60 |
| vcp | Minervini 2013 | above a rising 200-session average, within 15% of the one-year high, the range of the last 10 sessions at most half that of the 40 before; then a close above the 10-session high on 1.5 times the money | 20 |
| flag | Edwards and Magee 1948 | up 25% in 20 sessions, then 5 to 15 sessions that give back at most 10%, then a close above that pause | 20 |
| losers | De Bondt and Thaler 1985, Dreman 1998 | the fifth of the shares with the worst three years (last month left out) | 250, chosen every 60 |
| calm | Haugen 1995, Ang 2014 | the calmest fifth by the daily moves of the last year | 60 |
| dual | Antonacci 2014 | the strongest fifth over 12 months (last month left out), only when it and the average share are above 0 | 20 |

Gate on the practice years (nothing after 2019 is loaded): Saudi 2004-19 above 0 with t 2 or more **and** in 40 other countries (41 with Kuwait where it loads) the average above 0 with t 2 over the countries and above 0 in at least 60 of 100.
Months count as groups for the single trades; for the three fifths every choosing day is one observation, overlapping ones grouped.
A rule that passes both goes to one exam on 2020-26 with the same lines (t 2 in 2020-26, above 0 in 2023-26). All others stop here and go on the shelf with their numbers.
`calm` is also shown as growth a year and worst fall against holding every share, because its author promises less risk, not more profit; that is a description.
Ten rules are ten tries: with t 2 as the line about one in forty of them passes in Saudi by luck alone, and the second list of 40 countries is there for that.

## Added on 31 December 2026, before it was run: an eleventh rule, the ladder of 1901

Source, read in the original: Henry Voorce Brandenburg & Co., "Profitable Stock Exchange Investments", New York 1901 (free of copyright; text from the PG-19 library). The broker promises 25 to 50% a year, "it has never failed to win":
buy a small lot of a good share, one more lot after every further fall of 1%, never sell at a loss, sell all when the price is back at its average. His table goes from 90 down to 70. Trading robots sell the same idea today as a "grid".

One setting, his own: average price = the plain average of the last 250 sessions on the day the price first closes under it; 21 lots at most (1% of that average apart); every order at the next open; everything sold at the first open after a close at or above that average price.
A ladder that has not come back after 750 sessions is closed at the market and counted. 0.4% a round trip. The money for all 21 lots is set aside from the first day (as his booklet says), idle money earns nothing.
Told: how many ladders ended with a gain, the average gain, what the others lost, the deepest paper loss, and the result on the money set aside **against the average share held over the same days** (gate as for the others: above 0 with t 2 in Saudi and abroad).
What I expect: nine of ten ladders win and the whole is still worse than simply holding, because the few that never come back hold all their lots.
