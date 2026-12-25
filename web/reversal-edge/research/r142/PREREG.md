# Round 142 plan: the pure volatility trade, cheap options against dear ones (written and pushed on 25 December 2026, before any straddle price was looked at)

**The question behind the request.** "As volatility is forecastable", can it earn money by itself? So far every test (rounds 137 to 141) also contained a bet that shares rise. Here the direction is taken out on purpose. What is left is the forecast against the option's price, nothing else.

**The idea in plain words.** A *straddle* is a call and a put at today's price, bought together. It earns when the share moves far, up or down, and loses when it stands still. If my forecast says "this share will move 8%" and the market asks for 6%, the straddle is cheap: buy it. If the market asks for 12%, it is dear: sell it. Buying and selling at the same time cancels the big waves (in a crash all options get dearer together). The seller also buys two far options (*wings*), so no loss is without limit.

## What is known already
- Goyal and Saretto (2009): straddles on shares whose options are cheap against their past swings beat the dear ones by a lot in 1996-2006, before costs. Later work says that most of it is lost to the gap between bid and ask. Driessen, Maenhout and Vilkov (2009): options on the whole market are dear, options on single shares hardly; after real costs little is left for normal people.
- From this project: buyers of single-share options overpay a little (round 137, part A: 14% in logarithms, 2020-26). Puts 10% below the price, by paid / fair, 2020-26: the dearest left more for the seller in normal months (+0.44 against +0.07) and lost most in the crash of 2020 (round 137, table 5). So 2020-26 is **partly** seen for single puts. Straddles, buying, and pairs were never looked at.
- This is the sixth way tried for one request. Luck gets more chances with every try, so the bars are higher than usual (t 2.5 instead of 2).

## Data
Real bids and asks as in round 137 (DoltHub, 1,359 evenings). The rounds of round 137: the last evening of every second week, 180 rounds from January 2020 to November 2026. The busy list of 200 shares. The frozen forecast of round 136 (version A) for each share until the end date. 2019 (22 rounds) is used only to see that the machine runs. **There are no quotes before 2019, so there are no practice years: every setting is fixed here and nothing is chosen on results.**

## The trades, exactly
Evening t: for each share the straddle at the strike nearest the price (at most 2.5% away) with the end date nearest 30 days (20 to 45); both legs with a bid of at least 0.10 and a gap of at most 30% of the middle price. **Price against forecast** = middle price of the straddle / (share price x forecast swing until the end). Lowest fifth = cheap, highest fifth = dear.
Next evening with quotes (at most eight days later): the trade, at the strike nearest that evening's price, the same end date. Bought at the ask, sold at the bid, 0.65 dollars for each contract and leg. Kept to the end, settled at the last close. Wings: the put and the call nearest to 1.5 forecast swings away (between 1 and 2), bought at the ask.
Every position gets the same forecast swing in dollars, so no wild share rules the result. Results are given for each 100 dollars of forecast swing (a straddle costs about 80 of them).

| arm | bought | sold, with wings |
|---|---|---|
| **A cheap against dear** | cheapest fifth | dearest fifth |
| **B whole market against shares** | the 30 busiest shares | the S&P 500 fund (SPY), for the same money as the shares cost |
| **C whole market against cheap shares** | cheapest fifth | SPY, for the same money |

SPY's own swing for its wings is the one its straddle is priced at.

## First answer: does the forecast find cheap and dear options at all?
Five groups by price against forecast; what the buyer of each group got at middle prices (no costs); cheapest less dearest with t. Next to it what the gap between bid and ask costs.

## The exam: 2020-26 with the check on 2023-26, for each arm
| line | asked |
|---|---|
| 1 it earns | average round above 0 with t of 2.5 or more in 2020-26; above 0 with t of 1 or more in 2023-26 |
| 2 one more evening late | above 0 in both |
| 3 prices worse by a quarter of the gap | above 0 in both |
| 4 the risk | account that puts 2% of its money into the bought side each round: growth above bills for each point of worst fall at least that of the S&P 500 in 2020-26, and above 0 in 2023-26 |
| 5 no hidden bet | after taking out the S&P's move and its size: above 0 with t of 2 or more in 2020-26 |
| 6 neighbours | a tenth, a third; 14 days, 50 days; wings at 1 and at 2 swings: four of six above 0 in both windows (B has no tenth and third: 20 and 50 shares) |

t-values allow for the overlap of the rounds (lag 4). All six lines: it may be followed on paper if the user says yes. Fewer: information only.
Reported whatever comes: both sides alone, by year, the worst rounds, money needed, without wings, with and without a report of results inside the time.
Cut-data test (five evenings), made-up market test, second calculation in separate code before any verdict.

**My guess:** the forecast finds cheap and dear ones before costs (seven in ten); one of the arms passes all six lines (one in ten).

## Written on 25 December 2026, 20:15 UTC, after the quotes of 2019 were collected and before any result (of any year) was worked out
- The source changes its end dates from evening to evening: in 2019 only one in ten of the chosen end dates was quoted again on the next evening. So, as in round 137: the end date nearest to the chosen one, at most 7 days away; the forecast swing is scaled with the root of the time.
- Line 4: the account books every round when it ends; waiting money earns US bills.
- Line 5: for A the two things taken out are the S&P 500's move and the result of an S&P straddle at middle prices (the market's own price for size). B and C sell that straddle, so for them it is the S&P's move and the size of the move less its average.
- Line 3 also makes the wings dearer by a quarter of their gap.
