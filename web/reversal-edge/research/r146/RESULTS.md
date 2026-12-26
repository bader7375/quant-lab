# Round 146: how far does a Saudi share move? Failed, narrowly

Plan: `PREREG.md` (pushed before). Program `chance146.py`, numbers `exam146.json`, cut-data test `trunc146.json`, second calculation `second146.py` / `second146.json`.

The judged version: the plain mix (half the swing of the last 20 closes, half that of the last 250) with a table of what really happened. 53,840 cases on 338 evenings, 2020 to December 2026.

| Line | 2020-26 | since 2023 | |
|---|---|---|---|
| 1 promises of 80 to 98 come true at most 2 points less often than said | floors, 10 sessions: said 84.4, came 82.5 | said **84.3, came 81.7** | **fails** (one group of 36, by 0.6 of a point) |
| 2 error of the size at least 5% smaller than with the last 60 closes | -7.1 / -7.5 / -7.6% | -6.4 / -6.9 / -7.2% | holds |
| 3 smaller penalty than the last 60 closes, t of 2.5 | +0.81% (**t 2.1**) | +0.94% (t 2.8) | **fails** |
| 4 the calmest fifth breaks a 5% floor within 10 sessions at most three quarters as often | 11.2 of 100, all 19.1 | 11.0, all 19.8 | holds |

**In plain words.** It sorts calm shares from wild ones well, and most of its promises came true. But one group of floors broke a little too often in the last three years, and against the simplest opponent the lead is not sure enough. The plan said what then follows: **no chances for Saudi shares on the page.** Only what a share did in the past, written as the past.

**When the market fell hard.** Floors promised at 90, within 10 sessions: held 94 of 100 times when the average share did not fall much; 59 when it fell 5 to 10%; 20 when it fell more than 10% (5 evenings).

**What I dropped looks better now, and that must stay without effect.** The learned recipe, dropped after practice because it was not clearly better, made a smaller penalty than the plain mix in 2020-26 (+1.25%, t 2.4) and since 2023 (+0.98%, t 3.7), and all its promises were honest. Taking it up now would be choosing after the answer is known. It could only be judged on evenings from 27 December 2026 on.

**Checks.** The judged version is the same to the last digit when later prices are missing, at four dates. (The dropped recipe differs in the fourth digit: a share without a past gets the middle value of all rows as a filler.) The second calculation, from the closes alone and with a plainer table, says the same: floors of 80 to 90 fall short since 2023 (5 sessions 85.0 to 82.9; 10 sessions 84.6 to 82.0).
