# Round 103 plan: an improved relief day that stays a short trade (written 2026-12-17, before any judged run)

## Why
Round 102's design years found two changes that helped the 10-session relief day (W1) in both eras:
- D25: wait for a market less than 25% below its high;
- X20: hold 20 sessions.

Every combination needed up to 90% of the account. Round 102's only way to fit was fewer positions, so it chose no W2. Smaller
positions keep the same trades and change growth and fall almost in proportion, so growth per fall barely moves.

## Two choices made now
- **A short trade is held at most 10 sessions** (two weeks), as the user's "Saudi short" asks. So X20, a 4-week hold close to
  Swing 3 a day's own, is not a candidate here. It is noted in the results.
- **Position size is the lever for fitting the account:** at most 50% invested, beside Swing 3 a day's 50%.

## W2 (watch-only, if the checks hold)
- **Rule:** W1 with D25, at the largest position size of 2.5%, 3%, 4% and 5% that keeps it at most 50% invested.
- **Book:** 3 buys a day, at most 18 positions, sold at the open 10 sessions after the buy.

Checks, on the design years only (2004-12 library; 2013-19 frozen live panel cut at 2019-12-31), all run anew in r103.py:
1. Growth per fall at least 1.05 times W1's in both eras.
2. The result per relief day is above 0 in each part (2004-08, 2009-12, 2013-16, 2017-19).
3. Growth above 0 at 0.8% costs in both eras.
4. At most 50% invested in both eras.
5. The truncation test passes at four cut dates (W1 and W2).

If a check fails, there is no W2 and only W1 is watched.

## Reported, not judged
- 2020-26 and 2023-26 for W1 and W2: already seen for this family, so information and not evidence.

## The forward review
As in round 102:
- **When:** at 30 closed watch-period trades or on 2027-12-31, whichever is later.
- **To become a paper candidate,** over its watch period:
  1. growth is above 0 at 0.8% costs;
  2. its trades beat 80% of random draws;
  3. its worst fall is no bigger than Swing 3 a day's.
- Live only with the user's yes.
