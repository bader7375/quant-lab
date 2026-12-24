# Round 114 plan: the discount rebound (written and pushed before any run)

**The idea in plain words.** A closed-end fund is a basket of shares or bonds that trades on the stock exchange like one share. Once a day the
company publishes what the basket is really worth. The price people pay is usually a few percent below that worth, sometimes above. When small
investors panic, the price falls much further below the worth than normal: a box with 100 inside sells for 80 instead of the usual 92. Later the
gap tends to close. This is a reversal with something solid under it, which a fallen share does not have.

**Words.** *Worth* (NAV): the value of everything inside the fund, per share, published every evening. *Gap* (discount): price / worth - 1. *Gap Z*:
today's gap compared with the fund's own last year, in units of its normal swing; -2 or lower is rare. *Peers*: all other funds on the same day.

**Why it may be real.** Published work found it long ago (Thompson 1978, Pontiff 1995; Patro, Piccotti and Wu 2017 built a strategy on it). Who is on
the other side: households who sell at any price in a panic or for the tax year. Why it is not gone: these funds are small, big money cannot use them.

## What was looked at before this plan
Only the data itself: how many funds, from which year, whether the worth moves on the same day as the market (it does; never a day early), splits,
odd values. No return after any signal, for no year. No round has used these funds before, so **every year is closed**.

## Data (Yahoo, fetch114.py, fetch114b.py, events114.py)
About 288 US-listed closed-end funds with a daily worth, 1999-2026 (61 funds in 1999, 209 in 2009, 290 now). The list was written before any price was
seen, every such fund I know of, also closed ones, but **Yahoo has dropped nearly all funds that were merged or closed**. Most of those ended by paying
out their worth, which would have helped this rule; a few collapsed (2008), which would have hurt it. Stress lines below answer for that.
Splits are taken out of the gap (price and worth on the same footing). A fund whose worth jumps without its price is left alone for 250 sessions.
Usable on a day: 250 sessions of gaps, price of $2 or more, at least $0.5m traded a day (middle of 60 sessions).

## Trading
The worth of day t is known in the evening of day t. Decision that evening, trade at the next open, 0.4% round trip, distributions included, free money
earns nothing (bills are an extra line). No borrowing.

## Steps
1. **Design, only on 2001-2012 and 2013-2019.** Free exploration, every variant written down: how deep the gap must be, when to sell, how many places, what
   to do in a storm; and a **learned score** (trees and a straight-line model, retrained each January on the past) from new indicators: gap Z over 60,
   250 and 500 sessions, the gap itself, how fast it opened, how far the peers' gaps opened, the worth's own trend, swings of price and worth, trading
   volume shock, distributions, time of the year (tax selling), market weather. The loader refuses anything after 2019-12-31.
2. **The exam rule, its settings, neighbours and pass lines are added to this file, committed and pushed before 2020-26 is loaded.**
3. **Exam once: 2020-26 and 2023-26**, all variants reported.

## Pass lines, fixed now
1. Growth above 0 and above government bills in 2020-26 and in 2023-26 (free money earning bills on both sides).
2. Worst fall 2020-26 not above 20%, and growth per worst fall better than the S&P 500 fund's.
3. The average trade beats the average fund bought and sold on the same days, by 0.5 points or more after costs (the skill, not the market).
4. Beats 90% of 400 books that buy random funds on the same days.
5. With 0.8% costs, and a day late: growth still above 0 and trades still above their peers.
6. In the US pot beside Rebound 100 (1.5 size, bills on what is left): growth at least 1.5 points higher in 2020-26, worst fall not more than 3 points deeper.
7. Truncation (2021-06-30, 2024-06-28): same trades from cut data.
Reported too: 30% of distributions lost to tax, "graves" (2% of the trades lose 80%), yearly walk-forward choice, by type of fund, by year.

---
# Addendum: the exam rule (written after the design work, before any price after 2019 was loaded)

**Data repairs made during the design work.** Yahoo mixes share units after splits and books some distributions wrongly (one fund "earned" 180 times its money).
`lib114.mend` puts price and worth on the same units and books no distribution above 5% that the worth does not show. Funds left out: BMEZ, BSTZ (wrong worth
ticker), FXBY (not on an exchange). 267 funds up to 2019.

**What the design years showed** (every run is in explore114a-e.out, learn114.out, learn114b.out, books114.out; growth a year / worst fall):

| free money in bills | 2005-07 | 2008-12 | 2013-19 |
|---|---|---|---|
| average bond-type fund, always owned | +3.5/15.7 | +12.5/46.7 | +6.4/14.8 |
| simple rule (gap Z over 60 sessions), 20 x 5% | +5.1/11.8 | +29.7/19.4 | +9.7/13.9 |
| learned score, 20 x 5% | +6.7/6.1 | +26.8/17.8 | +18.0/7.8 |
| **learned score, 20 x 2.5% (the exam rule)** | +5.3/2.9 | +13.0/9.1 | +9.1/3.9 |
| US pot now (Rebound x1.5, rest in bills) | +5.6/7.8 | +8.2/17.9 | +7.9/10.3 |
| US pot with the exam rule in its free money | +6.2/8.8 | +18.2/20.9 | +13.6/10.6 |

The score's link with the next 20 sessions: +0.14, +0.16, +0.165 (gap Z alone +0.12, +0.135, +0.085; the Saudi ranker has 0.11-0.12). Trained on shuffled results
it falls to about zero (learn114b_shuffle.out). 22 more indicators (look-alike funds, payment cuts, tax season, night against day) added nothing: not used.
100 of 100 random books were beaten in each period. All neighbours tried work; share-type funds earn more but fall 30-40% in 2008: not bought.

## The exam rule
1. **Funds that may be bought:** US closed-end funds of bond type (bonds, municipal bonds, preferred shares; my grouping in fetch114.py), usable that day (above).
2. **The learned score** (learn114.py, version 1, 51 indicators): trees and a straight line, average of their ranks, four holding times (5, 10, 20, 40 sessions), learned
   from all usable funds, retrained each January on everything before it (results that end after New Year are left out).
3. **Buy** when a fund's score is in the best 5% of all usable funds; highest first; at most 4 buys a day; at most 20 places.
4. **Sell** when its score falls below the middle of all usable funds. No other exit, no stop.
5. **Size:** 2.5% of the account a place, so at most half the money. Reason: the average bond-type fund lost 41.7% in the worst 25 sessions of 2008.
6. Next open, 0.2% a side, free money in US bills (13-week rate less 0.25 points).

## How the lines are measured
- Lines 1, 2, 6: 2020-01-01 to 2026-12-23 and 2023-01-01 to 2026-12-23. S&P 500 = the SPY fund with dividends.
- Line 3: peers = all usable bond-type funds, equal money, bought and sold on the same days (against all usable funds: reported too).
- Line 4: 400 books that buy a random usable bond-type fund on the same day, with the same size and holding time.
- Line 5: 0.8% costs, and separately one session late: growth above 0 and the average trade above its peers after costs.
- Line 6: Rebound 100 at 1.5 size is served first (risk111.pkl, as in round 113); money moved in or out of the book costs 0.2%.
- Line 7: the whole chain (indicators, models, scores, trades) from data cut at the two dates.

## Reported too, whatever they show
Places of 3%, 4%, 5%; best 2.5% and 10%; out below 0.4 and 0.6; 15 and 25 places; 2 buys a day; ranked among bond-type funds only; all funds and share funds; line only,
tree only, simple gap Z; places sized by swing; out in the funds' own storm; filled at the next close; 0.8% and late together; 30% of distributions lost; graves;
yearly walk-forward choice among nine neighbours (best 2.5/5/10% x out below 0.4/0.5/0.6) by growth per fall of all earlier years.

**If it passes all seven lines:** a paper book beside Rebound 100, and its score on the Fable terminal. Nothing live changes. **If any line fails:** the result is written down as failed.
