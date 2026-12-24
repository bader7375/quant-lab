# Round 116 plan: three small questions (written and pushed on 24 December 2026, before any run)

The user, 24 December: "Find something help the system to make money. Try to make ml to make score based on data that learn from. Try to make advanced indicators etc.."
Nothing traded changes. Each question has its own bar on the design years (up to 2019). A question that misses its bar stops there: its 2020-26 stays closed and it is reported as failed.
Not repeated because it was done before: more facts in the Saudi stock model (r112, two attempts), a longer training history for it (r106), a learner for dips (r107), a market model that steers money (r105).

## A. The crash protection of the discount rebound
Why: its failed line came from one crash (20 February to 18 March 2020: -14.8%), when bond-type funds fell together with US shares. Shares that pay when the S&P 500 falls exist as an ordinary fund (SH, since
June 2006, minus one times the day's move, about 0.9% cost a year), so the owner could buy the protection without short selling.
- The rule of round 114 is untouched. At each close the pot also wants to hold SH worth `b` x the value of its funds. `b` = slope of the average bond-type fund's daily move on the S&P 500's over the last
  120 sessions (between 0 and 1). SH is traded at the next open, only when the wish is more than 1% of the pot away from what is held; 0.1% cost a side; SH is paid from the waiting money. Before July 2006: no protection.
- Neighbours, all reported: slope over 60 and 250 sessions; half and full `b`; the slope of the held funds themselves; protection only while the US market is in a storm; protection only while it is not.
- **Bar (2007-12 and 2013-19, both):** the worst fall at least a quarter smaller, and growth per point of fall higher than without protection.
- 2020-26 is already opened for this rule, so whatever it shows there is information, not proof. If the bar holds, the protected version may only be proposed for paper.

## B. Is the storm over? A score for the whole market, learned from about 40 countries
Why: the Saudi market has been in a storm since 27 September 2026. The live plan buys only in storms, so it matters whether the worst is usually behind at such a point.
- Data: the main share index of about 40 countries (Yahoo, prices only), 1980-2026. Storm as in the terminal: the last 60 sessions' move in units of the index's own normal swing is -1.18 or lower; it lasts until the
  measure is above -0.59.
- **B1, description:** how long storms lasted, how deep they went, and what the index did in the next 40 sessions from a storm day, by how old and how deep the storm was. Shown with the number of separate storms.
- **B2, score:** for every storm day, a small tree model and a straight line (their average place, as in round 114) guess the next 40 sessions' move in normal swings. About 18 facts: the measure now and 5, 10, 20 sessions
  ago, depth below the year's high, age of the storm, sessions since its lowest close, bounce from it, moves of 5, 10, 20 sessions, short against long swings, the worst day of the last ten, the year's and three years' move, the
  average measure of the other countries and its change, the share of countries in a storm. Trained each January on all earlier years of every country but Saudi Arabia, first year judged 2000.
- **Bar (design, years 2000-2019, Saudi left out):** the rank link inside each quarter-year is above 0 with t 2 or more, counted once per quarter; and days in the best third did better than the worst third in at least 7 of the 10
  two-year blocks. And on the Saudi index alone, 2000-2019: the best third above the worst third.
- Only if it holds: Saudi and the others in 2020-26, once; then whether Strategy A's own signals (2013-26) did better on good-score days. A change of the plan is not on the table: at most an extra line of information.

## C. After a sudden big move in a US share: does it go on or fade? A learned score for events
- The 200 most traded US shares of each evening (round 111's list). Event: a day whose move against the average of the list is at least 4 of the share's own normal daily swings (60 sessions) on at least twice its usual volume.
  Bought at the next open, sold at the open 20 sessions later (10 and 40 as information), minus the average of the list over the same days.
- First without learning: all jumps up, all drops. Then a learner (trees and line, as above; trained each January on earlier events since 1990, judged from 2000): size, volume, share of the move that was a gap, where in the day's range it
  closed, moves of 5, 20, 60, 120, 250 sessions before, distance from the year's high, the market's move, the number of events that day, usual swing, sessions since the last event (four a year = results days), the weather.
- **Bar (2000-07, 2008-13, 2014-19, each):** the best fifth of the events beats the list by at least 1.0 point in 20 sessions (costs are 0.4), t 2 or more over all of them. Otherwise it stops.
- Known weakness: only companies that still trade in 2026 are in the list. That flatters drops more than jumps.
