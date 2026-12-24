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
