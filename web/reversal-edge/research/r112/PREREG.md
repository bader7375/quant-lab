# Round 112 plan: a better way to weigh a stock (written 2026-12-24, before any result was computed)

The user: "I like the map idea. Let us improve it and things to weight the stock. Try things to weight it better without overfitting.
Like better financial, more deep, like this. But bring things useful and creative and you test it and helpful."

**The question.** The map shows every stock by how far it fell (across) and by the stock model (up). Is there a better height than the stock
model alone, made of plain facts a beginner can read (money, its look-alikes, its sector, its habits), that holds in years it was not made on?

**Not a trading rule by itself.** Nothing the user trades changes. A change of any rule would need the exam below *and* the user's yes.

## 1. What is old and what is new here
Already tested, not repeated: the F-score (59), the shape of the fall, rebound memory and heavy volume at the signal (61), a win-chance model (62),
the order of signals by volatility or model (66), a higher model bar (70), five learned pick scores (95, 96), a stock's fall without the market's (93).
New in this project: dividends raised or cut, dividend yield, years of steady dividends, new shares printed, a stock against its own look-alikes, the
sector's trend, big one-day jumps, the same-month habit, and eight simple health checks on the accounts.
Opened before: 2020-26 has been seen in earlier rounds for the stock model, momentum, nearness to the high and volatility. For everything listed as
new, 2020-26 is unopened. Nothing of 2020-26 is loaded before step 5 (the code refuses without R112_OPEN=1).

## 2. Data (real, point in time)
- Saudi: 2004-12 from the user's library (price only) with the library's walk-forward ranker of round 106; 2013-26 from the frozen live panel with ranker C.
  Stocks: the live list's own liquid mask. Dividends: Yahoo's record since 2010, so money facts are judged from 2013 on.
- US (the second market): the complete Yahoo list of round 111, the 200 most traded shares of each evening (same money lines as rounds 108-111), 1990-2026.
  Dividends come out of Yahoo's own dividend-adjusted closes. No stock model exists there; 12-month momentum stands in its place.
- Share counts: Yahoo's record (`fetch112.py`), corrected for splits and bonus shares, a 60-day middle value against glitches. US from late 2015.
- Yearly accounts: Yahoo has only the last four (from FY2022), usable 91 days after the year ends. Too short for a real exam, so they are judged apart (section 6).
- Dead companies are missing in both markets. That flatters fallen stocks. The comparison is always between stocks of the same list on the same day.

## 3. The 16 things to weigh. The good direction is fixed here, before looking
Every fact is turned into the stock's place among that day's liquid stocks (0 = lightest, 1 = heaviest). Unknown = the middle.

| | thing | heavier when | why |
|---|---|---|---|
| Money | 1 `pays` | it paid a cash dividend in the last 400 days | rounds 33, 104 |
| | 2 `raised` | its last dividend was more than 2% above the one a year earlier, or it just started; lighter when cut or stopped | drift after dividend starts and stops (Michaely, Thaler, Womack 1995) |
| | 3 `yield` | dividends of one year / price is high (15% cap) | value |
| | 4 `steady` | it paid in each of the last three years | quality |
| | 5 `shares` | it printed no new shares in 12 months (3% line); lighter when it did | share issuance in 41 countries (McLean, Pontiff, Watanabe 2009) |
| Look-alikes | 6 `alike` | its stretch is below the average stretch of its 10 look-alikes (the 10 stocks whose daily moves went most with its own over 250 sessions, re-chosen at each month's last close) | pairs: the gap tends to close |
| | 7 `alike5` | the same with the last 5 sessions' move, in its own normal swing | same, faster |
| Strength | 8 `model` | the stock model likes it (Saudi only) | rounds 31, 105, 106 |
| | 9 `mom` | its 12-month move without the last month is high | momentum |
| | 10 `high` | its close is near its 250-session high | anchoring |
| | 11 `family` | the other stocks of its sector rose over 120 sessions more than the market | industry momentum |
| | 12 `steadyprice` | its normal daily swing over 250 sessions is small | low risk |
| | 13 `nojump` | its biggest one-day rise of the last 20 sessions is small | "lottery" stocks do worse, also shown for Saudi |
| Habits | 14 `month` | over the same 30 calendar days of past years (3 to 10 years) it beat the market | same-month habit (Heston, Sadka 2008, 2010) |
| | 15 `quiet` | its volume of 20 sessions is small against its own 250 sessions | falls on quiet trading reverse |
| Depth | 16 `deep` | its stretch Z is low (it fell far) | the project's own idea |

`deep` is the map's across-axis, so it is reported but never part of the height.

## 4. How each thing is judged, on design years only
- Every fifth session, each stock: bought at the next open, sold at the open 40 sessions later (20 as information), minus the average of that day's list.
- Measure: the rank link between the thing and that result (0 = none), and heavy third minus light third in points. Weekly dates overlap, so t-values use
  Newey-West with 8 lags.
- Two weathers apart: **storm** (market momentum -1.18 or lower) and **not storm**.
- Windows, not storm: Saudi 2004-08, 2009-12, 2013-16, 2017-19 (money: the last two); US 1990-99, 2000-03, 2004-12, 2013-19 (`shares`: 2016-19 only).
- **Holds in both markets (weight 2)**: above 0 in at least 3 of the 4 Saudi windows (both, when only two exist), Saudi t of all design years 1.0 or more,
  and above 0 in at least 3 of the 4 US windows with a positive average.
  **Holds in Saudi only (weight 1)**: the Saudi part passes, the US part does not. Otherwise **weight 0**. `model` cannot be judged in the US: weight 2 if its Saudi part passes.
- Storm: the same windows are too thin, so two each: Saudi 2004-12, 2013-19; US 1990-2003, 2004-19. A thing keeps its weight in storms only if it is above 0
  in both Saudi storm windows; `steadyprice` may turn round in storms (round 66: the most volatile rebound best) if it is below 0 in both.
- **How often would nonsense pass?** 200 made-up scores that drift as slowly as real ones go through the same gate; the share that passes is reported beside the list.

## 5. The height of the map ("weight"), and the exam
Groups first, so one theme cannot shout: a group's score is the average place of its members (counted by their weights 1 or 2); the stock's weight is its place among
all stocks, 0-100. Three builds, chosen on Saudi design years only by the t-value of the rank link (2004-19, not storm):
B0 the stock model alone (today's map) · B1 the groups averaged equally · B2 half the stock model, half the other groups.
If B0 is best, today's height stays, and the other facts are shown as information only.
The US version uses the same build with momentum in the model's place.

**Exam: 2020-26 opened once, with everything above frozen and pushed.** The weight is called better only if all of these hold:
1. Saudi: the heavy third beats the light third over the next 40 sessions in 2020-26 **and** in 2023-26, with t 1.65 or more in 2020-26.
2. Saudi: its rank link is above the stock model's own in 2020-26 and in 2023-26.
3. Saudi, among stocks that fell (stretch -1 or lower): heavy beats light in both.
4. US: heavy beats light in 2020-26 and in 2023-26.
5. A day late changes no sign.
Every one of the 16 things is reported for 2020-26 and 2023-26, also the ones with weight 0.

## 6. The accounts ("better financials"), apart, because the record is under four years long
- `health`: eight yes/no checks (profit above 0; cash from the business above 0; cash at least as large as the profit; profit up on the year before; sales up; return on
  the owners' money at or above its sector's middle; debt against equity at or below its sector's middle; no new shares). Score = share of yes, at least 5 known.
- `cheap`: yearly profit / market value, compared inside its sector.
- Entries from 2023-04 to the last with a finished 40 sessions, Saudi and US. "**Young, but promising**" = heavy above light in both markets over the whole time and in at
  least 5 of the 7 half-years in each. Otherwise "not proven". Neither enters the weight in this round, whatever comes out.

## 7. Would it have made money? Only as an order or a gate inside the rules that exist
Each is compared with the current rule in the same engine (0.4% costs): U1 Strategy A, order of signals by weight instead of the most volatile first; U2 Strategy A, no
buy in the lightest third; U3 the Leaders choosing by weight instead of the model; U4 the trend book, order by weight instead of the calmest first; U5 Rebound 100 (US),
order by weight. Design years first. Only a change with growth not lower **and** worst fall not higher (or both within 0.1 point) and a better ratio in **both** design halves
goes to 2020-26, and passes there by the same line in 2020-26 and 2023-26, with 0.8% costs and a day late, and a yearly walk-forward choice between old and new.
All five are reported either way.

## 8. The ground of the map
For each patch of the map (stretch x height x weather) the past average result above the market and the share that made money, from design years; shown to the user only
where at least 200 stock-weeks exist and the two halves of the record agree on the sign; the exam years are then compared with it, patch by patch, and the share of patches
whose sign repeated is reported.

## 9. No look-ahead
All facts are rebuilt with the data cut at three dates and must be identical up to the cut.

## My guess, written before looking
The stock model alone will be hard to beat. I expect `raised`, `shares` and `nojump` to hold, `alike` to hold for short falls only, `quiet` and `month` to fail in Saudi. I give
the new height 1 chance in 3 of passing the exam, and each trading use less than 1 in 5.

---
# Frozen after the design years, before 2020-26 was opened (2026-12-24)

**What the design years gave** (`design112_things.out`, `design112_builds.out`, `design112_nonsense.out`, `ground112_design.out`, `uses112_design_*.out`):
- Weights, not storm: `raised` 2, `alike5` 2, `model` 2, `high` 2, `family` 2, `month` 2, `pays` 1, `yield` 1, `steady` 1, `steadyprice` 1, `nojump` 1; `shares`, `alike`, `mom`, `quiet` 0.
  In storms: `alike5` 2, `model` 2, `steadyprice` 1 turned round (the wilder stock is the heavier one); everything else 0.
- Build: **B2**, half the stock model, half the average of the other groups (Saudi t 6.9 against 5.7 for the model alone and 6.7 for equal groups).
- Of 200 made-up scores 14% would pass the Saudi gate and 5% both gates. So of the five "Saudi only" facts about two may be luck, and of the five "both markets" facts about one.
- Money uses: only U1 (Strategy A buys the heaviest signal first) was better in both halves, by 0.02 and 0.03 in the ratio. U2, U3, U4, U5 were not; they are reported for 2020-26 as information.
- The ground: 25 of 42 patches have 200 stock-weeks and the same sign in both halves. Those are compared with 2020-26 and 2023-26.

**Repairs made while building, all before any 2020-26 number existed:** US and Saudi share counts: a date with counts that disagree by more than 3% is dropped (Yahoo files later counts
under older dates), a stock's count is known only from its second count on, and a split is known only from its own day. The truncation test had caught the second one. With that, Saudi share counts are
known for 7% of the stocks in 2016 and 82% in 2018: too short for the design gate, so `shares` has weight 0 and is reported only.

**Details fixed now for section 6** (`health112.py`): a year's accounts are used from 91 days after its end until 18 months after it; sector middles need four known stocks; the 7 half-years start on
1 April 2023; `cheap` = profit / (price x share count), only where the accounts are in the market's own currency. All weathers together.
**Details for the exam** (`exam112.py`): all weathers together, each week with that week's weather's weights. For U1 (`uses112.py exam`): the same line as in design, in 2020-26 and in 2023-26.

---
# Attempt 2 of 2: a stock model that also reads the money and the neighbours (written 2026-12-24, after the exam above, before any number of this part)

**Why.** Attempt 1 failed on one line: the hand-made weight did not beat the stock model alone. Two of its parts (`alike5`, `month`) were worth nothing in the new years,
others (`pays`, `raised`, `yield`, `steady`, `high`, `family`) held. Dropping the losers now would be choosing after seeing. The fair way to let data choose is the stock model's own
training: it learns only from the past, again every quarter. Today it reads 42 price facts and no money fact at all.

**One comparison, no tuning.** M0 = the stock model's recipe (`r106/rank106.py`: same learner, same settings, four horizons, purged, refit every quarter, trained from 2011) trained here again.
M1 = exactly the same with nine more facts: `pays`, `raised`, `yield`, `steady`, `shares`, `alike`, `alike5`, `family`, `month`. Both are judged on the same weeks, by the link with the next 40
sessions, and the weekly difference M1 - M0 with its Newey-West t. US copy: the same recipe on the 200 most traded shares, trained from 1988 on every fifth session, refit every January, judged 1994-2026.

**It passes only if all hold:**
1. Saudi design: M1's link is above M0's in 2013-16 and in 2017-19.
2. Saudi 2020-26: above with t 1.65 or more; 2023-26: above.
3. Saudi: M1's heavy third minus light third is not smaller than M0's in 2020-26 and in 2023-26.
4. Saudi, stocks that fell (stretch -1 or lower): M1's link is not below M0's in both.
5. US: M1 above M0 in at least 2 of 1994-2003, 2004-12, 2013-19, and in 2020-26.

**How much a pass would be worth.** 2020-26 has now been seen for the single facts, and the dividend facts held there. So a Saudi pass would be "promising", not proof; the US copy and a paper record would
have to carry it. Whatever comes out, this is the last attempt of this round. **Guess before looking: 1 in 4 that all five hold.**
