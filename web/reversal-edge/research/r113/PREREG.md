# Round 113 plan: put the waiting money to work (written and pushed before any run)

**Why.** Strategy A uses at most a quarter of the account and Rebound 100 is often empty. Most of the money waits. Round 75 looked for a
listed Saudi fund for it, rounds 104-106 built calm engines on Saudi shares (they fall together with Saudi shares). Nothing outside shares
was ever tested. This round asks one thing: can a slow, wide book of bonds, gold, property, commodities and world shares, or a book of the
strongest US sector funds, earn clearly more than a government-bill fund on the waiting money, without a deep fall?

**Words.** *Government bill (T-bill)*: a three-month loan to the US government, the safest interest there is. *Fund / ETF*: one share that
holds a whole basket (an index, bonds, gold). *Trend*: is the price above its own long average, or up over the last months? *Worst fall*:
the deepest drop of the account from a high.

## What was looked at before this plan
Prices only for quality: first and last dates, gaps, one-day jumps. No return of any rule, no table of growth. The 2020-26 years of these
funds have not been used for a trend or a rotation rule in any round (rounds 107-111 used the ETFs for *dips* only).

## Data (Yahoo, dividends included; decisions at a close, never later information)
- **F, long-lived funds, 1990-2026**, one per asset class. Rule for the pick: the first on the list in fetch113.py, unless another on the
  list starts five or more years earlier: VFINX (US large shares), NAESX (US small), VWIGX (other rich countries), VEIEX (emerging markets,
  from 1994), FRESX (property), VUSTX (long government bonds), FGOVX (middle government bonds), VWESX (company bonds), VWEHX (high-interest
  bonds), GC=F (gold, from 2000, less 0.4% a year for a fund), PCRIX (commodities, from 2002), VIPSX (inflation-linked bonds, from 2000),
  RPIBX (world bonds), FNMIX (emerging bonds, from 1993). Before 1990 old dividend records have holes, so those years are not used.
- **E, the ETFs one can buy today**, same classes: SPY IWM EFA EEM VNQ TLT IEF LQD HYG GLD DBC TIP BWX EMB (each from its first year).
- **FS, sector funds**: the Fidelity Select funds of fetch113.py (31 with data), 1990-2026. **ES, sector ETFs**: the lists us_sector and
  us_industry of round 107 (written then), one of each pair that moves alike (0.95).
- Bill rate: ^IRX less 0.25% a year. An old high-interest bond fund is priced slowly, which flatters a trend rule on F; E shows the truth.

## Trading
Decision at the close of the first session of each month. E and ES trade at the next open, F and FS at the next close (a fund's own
price). 0.4% round trip (0.2% of every trade). A trade smaller than 1% of the account is skipped unless it closes the position. No
borrowing, no short selling. Free money earns the bill rate ("earns nothing" is a stress line).

## W: the wide book (14 classes). Seven versions, fixed now
| | rule |
|---|---|
| W1 | equal share per class; a class below its 200-session average leaves its share in bills |
| W2 | the same, shares sized so that each class swings the account equally (1 / 60-session volatility) |
| W3 | sized as W2, times how many of its 3, 6 and 12-month returns beat the bill (0, 1/3, 2/3, 1) |
| W4 | only the stronger half of the classes by the average of 3, 6, 12-month returns, if above the bill, sized as W2 |
| W5 | the three strongest by that average divided by volatility, one third each, if above the bill |
| W6 | learned, a straight-line model: next month's return per unit of swing from 14 price facts, retrained each January on the past; W2's size, held when the model expects more than the bill |
| W7 | learned, small decision trees on the same facts, used the same way |

## S: the strongest sectors (US sector funds). Five versions, fixed now
| | rule |
|---|---|
| S1 | the 5 strongest by the average of 3, 6, 12-month returns, 20% each, only if above their own 200-session average |
| S2 | S1, and only while the US weather is not a storm (the average fund's 60-session move above -0.59 of its normal swing) |
| S3 | the 5 strongest by the return of months 12 to 2, else as S1 |
| S4 | the 5 strongest by return divided by volatility, else as S1 |
| S5 | the 5 the learned trees put first, else as S1 |

The learned models use F, FS and the region funds of fetch113.py as their school: features are 1, 3, 6, 9, 12-month returns and 12-2 in
units of own swing, distance from the 50 and 200-session averages, volatility and its change, distance from the one-year high, link with US
shares, US shares' own 3 and 12-month returns, and the change of the bill rate over a year. Settings fixed now: ridge strength 10 per
1,000 rows after scaling; trees: 7 leaves, 200 rounds, step 0.03, at least 200 rows a leaf. One attempt.

## Steps
1. **Design**: F and FS on 1991-2012 and 2013-19, E and ES on 2008-12 and 2013-19. One version of W and one of S are chosen: the highest
   *smaller* value, over the two design periods of the long funds, of (growth above the bill) / worst fall; it must also beat the bill on
   the ETFs in 2013-19. If none beats the bill in both periods, that book stops here.
2. **Exam, opened once: 2020-26 and 2023-26** on the ETFs (E, ES), the long funds as the second look. All versions are printed.

## Pass lines (exam, ETFs)
1. Growth in 2020-26 at least 2 points a year above the bill, and above the bill in 2023-26.
2. Worst fall 2020-26 at most 15% (W) or 25% (S).
3. Growth above the bill per worst fall better than the S&P 500 fund's, 2020-26.
4. Still above the bill with 0.8% costs and one day late.
5. Beats 80% of 400 random books with the same number of places, sizes and holding pattern (the facts shifted to random funds).
6. In the US pot: Rebound 100 (1.5 size) first, this book in the free money. Growth at least 2 points above the same pot with bills, worst
   fall not more than 3 points deeper.
A book passes with all six.

## Also reported, not judged
Neighbours (average 150/250 sessions, 3/7 places, weekly instead of monthly), a version without any bonds or bills (free money earns
nothing), 30% of all dividends lost to US tax (what a foreign holder pays), a yearly walk-forward choice among all versions, truncation
(decisions rebuilt from cut data must match), and the whole-account table against Strategy A alone, the careful and the bold plan.

# Addendum B (written after part A failed, before any run of this part)
Part A failed: bills were as good as the wide book, and the sector book was worse than random sectors. One simpler thing is left for the US
pot's waiting money, and it needs no new setting: **own the plain S&P 500 fund while the weather is calm, bills otherwise.** The weather rule is
taken unchanged from the Leaders (fable/leaders.py, fixed in round 106 on Saudi shares): IN when the last 60 sessions are above -0.59 of the
market's normal swing and the last 20 sessions above -1.5. It reads the S&P 500 itself. What is already known: the S&P 500 made +14.1% a year with
a 33.7% fall in 2020-26 (part A's table); this rule on this index was never run.

- Data: ^GSPC without dividends 1970-1979, the VFINX fund 1980 on (dividends in), traded at the next close; SPY from 1994 at the next open.
  Bills ^IRX less 0.25%. 0.2% of every trade. Decided every day at the close.
- H1 the weather rule. For comparison, not candidates: H2 above its 200-session average, H3 always owned.
- Judged inside the US pot (Rebound 100 at 1.5 size first, H1 in the free money, all of it or half of it) against the same pot with bills.
- Periods: 1972-1989, 1990-2012, 2013-19, exam 2020-26 and 2023-26. One run.
- **Pass lines:** (1) growth above the pot with bills by 1.5 points a year or more in all of 1972-89, 1990-2012, 2013-19 and 2020-26;
  (2) worst fall over 1972-2026 not above 25% with half the free money, and growth per worst fall in 2020-26 not below 85% of the pot with bills;
  (3) (1) holds with 0.8% costs and a day late in at least three of the four periods; (4) 9 neighbours (line -0.8/-0.59/-0.4, brake -1.2/-1.5/-1.8)
  all above the pot with bills over 1972-2026.
