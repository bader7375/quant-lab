# Round 145: the bad month of a whole book. Stopped in practice, no exam

**The question.** Ten sold promises are not ten bets: shares fall together. Can one number (how much of a surprise all shares share) say what a book of promises loses on the worst 5 of 100 evenings?

The head of research set the condition: learn that number up to the end of 2007, then live through 2008 and 2009 (`crisis145.py wind`, numbers in `crisis145.json`). The named loss may be passed on at most 10 of 100 evenings in every kind of book, and less often than when each share stands alone.

| Kind of book | 5 sessions | 10 | 21 | 42 | average | each share alone | |
|---|---|---|---|---|---|---|---|
| 20 safest, puts at the line of 90 | 5.0 | 5.9 | 13.9 | 20.8 | **11.4** | 14.6 | **dies** |
| 10 drawn by lot, puts 10% below | 7.9 | 8.9 | 11.9 | 15.8 | **11.1** | 13.6 | **dies** |
| 10 drawn, 5 puts and 5 calls 10% away | 9.9 | 6.9 | 7.9 | 7.9 | 8.2 | 8.9 | stays |
| 3 drawn, puts 10% below | 5.9 | 5.0 | 10.9 | 11.9 | 8.4 | 8.7 | stays |
| 10 wildest, puts 20% below | 10.9 | 15.8 | 14.9 | 21.8 | **15.9** | 18.8 | **dies** |

**Why.** The number learned before 2008 was 0.23 to 0.24. In 2008-09 shares moved together far more: 0.34 at 5 sessions, 0.50 at 42. A number that was "true for ten years" was half of what the crash brought. In 2008 alone the loss "for 5 of 100 evenings" of the safest book came on 41 of 100 evenings at 42 sessions.

**So the page shows no "bad month" number.** The exam part of `wind145.py` was never run, and 2020-26 stays unopened for this question.

## What stays: the crash buttons (a sum, not a chance)
"IF the average share falls by so much, what do my promises cost?" needs no chance and no such number, only how far each share usually follows (slope of its last 250 sessions, kept between 0.6 and 2.5) and its own noise. Tested on US shares, 2000 to 2019 (`crisis145.py crash`, `crash145.json`): the loss of sold promises 5% and 10% away, in % of the money set aside.

| The average share | cases | said | came | "every share like the average" said |
|---|---|---|---|---|
| fell over 10% | 150 | 9.7 | **9.3** | 7.9 |
| fell 5 to 10% | 298 | 3.3 | **3.4** | 1.0 |
| fell 3 to 5% | 288 | 1.9 | **1.9** | 0.0 |
| rose 3 to 5% | 467 | 2.0 | **1.7** | 0.0 |
| rose 5 to 10% | 403 | 3.8 | **3.2** | 0.9 |
| rose over 10% | 108 | 10.4 | **8.5** | 5.8 |

Falls are said almost exactly; rises are said about a fifth too high, which errs on the careful side. A book of ten misses by 2.4 of 100 in the big falls (3.1 when every share is taken like the average). The cases overlap: they come from fewer market moves than the count suggests. A fall of 30% in a day has never been in the data.
