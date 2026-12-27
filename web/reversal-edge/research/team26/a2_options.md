# Analyst 2, options: can a small investor earn with US options after the gap? (26 December 2026)

**Short answer: for sellers, no.** Insurance on US shares, industry funds and the S&P 500 does not pay after costs. One family is untested here: insurance on gold, silver, oil and bonds. I give it 6 in 100. If the boss takes none of my cards for an exam, I agree. If only one thing is done, do card 3 first: it is free and opens no exam year.

**How to read this.** My own numbers use practice years (2002-19) or made-up markets, priced by formula, with no real quotes. Scripts are in a temporary folder (not kept). For published numbers I could read search summaries and excerpts, not whole papers, so check them before the user sees them. ◆ = the source contains (or probably contains) years after 2019. I used nothing from stored memory.

*Gap* = difference between buying and selling price. *Straddle* = a call and a put at today's price together. *Swing* = usual size of moves. *Wings* = far options bought so that the loss has a limit. *At risk* = the most a trade can lose.

## 1. Why "volatility is predictable" does not earn
- The swing is predictable, but the price already knows it. In the practice years my forecast did not show when selling pays (`dial1.py`). Seven simple signals, such as the VIX level or VIX / VIX3M, did not either: every t below 1.2 (`dials9.py`).
- Calm weather is no bargain. In the calmest fifth, the buyer of an S&P straddle still lost 10 to 14 of each 100 paid (`dials9.py`).
- The old premium has faded ([Dew-Becker, Giglio 2025](https://www.chicagofed.org/publications/working-papers/2025/2025-17)◆). Cboe's index of sold S&P options with wings made 0.9% a year since August 2015. Bills made 2.3%. Yet 68 of 100 months were won ([Crossvol](https://crossvol.com/en/guides/iron-condor/)◆).

## 2. Break-even against the gap
| Sold | Kept before the gap | Eaten when the gap is | Gap, most traded | Gap, the rest | Verdict |
|---|---|---|---|---|---|
| S&P straddle, 1 month, wings 2 swings away (formula 2002-19, `condor5.py`) | +2.1 for each 100 at risk (t 0.9) | 3.6% of the option prices | SPY about 0.5-1% ([web guide](https://coveredcallcalculator.net/guides/options-on-etfs-vs-stocks-guide), not measured) | DIA, MDY: not measured | real quotes 2020-26: 0.0 (r142) |
| S&P put and call 1 swing away, wings at 2 (same script) | +5.5 (t 3.6) | 26% | same | same | formula flatters: Cboe's index fell behind bills by about 1.2 a month for each 100 at risk since 2015◆ (`check12.py`) |
| Put spreads on 17 industry funds | not split | not split | inside the result | inside the result | real quotes -5.4 for each 100 at risk (t -2.2), r138 |
| Straddles, 200 busiest shares | below 0: the *buyer* got +1.6 to +5.2 for each 100 of forecast swing at middle prices (r142) | always | about 3.7% (36 large shares◆, my sum from card 2's source) | 6-12% (r142) | dead |
| Report night, large shares | +1.7% of the price (2010-25◆, same source) | 1.7% | about 3.7% | not measured, likely 6-12% | dead without a filter |
| Gold, silver, oil, bonds | unknown; *if* 10% too dear, +2.9 for each 100 at risk (`power7.py`) | about 14% | not measured; at 1.5%, +2.6 is left | at 4% +2.1; at 8% +1.3 | open |

## 3. The cards, best first

| **Card 1** | **Insurance on gold, silver, oil and bonds** |
|---|---|
| Rule | Funds GLD, SLV, USO, TLT. On the Wednesday before the third Friday, sell the put and the call one swing away (1.25 x the straddle's price), ending about 30 days later. Buy the put and the call two swings away. No signal. Skip a fund whose gap is above 4%. Hold to the end; buy back only what is in the money. |
| Size, maximum loss | 2% of the account at risk per fund, 8% together. That is the most a month can lose. |
| Why it should pay | Oil producers, bond holders and metal owners insure against big moves. Doubt: funds that sell such options have existed since 2013, so it is no secret. |
| Evidence for | 20 futures markets, 2006-20: most pay the seller, the S&P does not ([Heston, Todorov](https://www.aeaweb.org/conference/2024/program/paper/hiTeT8SE)◆). Treasuries paid well even after costs ([Choi and others 2017](https://ideas.repec.org/a/oup/revfin/v21y2017i3p987-1022..html)). Gold, silver, gas and oil funds paid ([Tee, Ting 2017](https://onlinelibrary.wiley.com/doi/10.1002/fut.21802)). Four commodity funds, Dec 2008-Aug 2025: about 23% overpaid in variance, about 11% in swing ([GitHub project](https://github.com/boomer25tiger/options-series)◆, not reviewed). |
| Evidence against | Silver 1989-2011: price of risk not different from zero ([Prokopczuk and others 2017](https://centaur.reading.ac.uk/70494/)). A data seller's table for 2018-26, seen only in fragments, shows about zero for gold and bonds even at middle prices ([FlashAlpha](https://flashalpha.com/articles/what-fills-do-to-an-options-backtest-mid-halfway-bid-ask-study)◆). |
| More than a little of the market? | Hardly. If options are 10% too dear and the gap is 1.5%: about +2.5% a year above bills, typical worst fall 7% (`account11.py`, made-up markets). An S&P piece with that fall made about +2.4% in 2020-26 (`check12.py`, rough). Its merit would be earning at other times. |
| Different from before | r137-r143 were shares and the S&P. Gold, oil and bond fear indices were never used. |
| Data | Have: GVZ, OVX, VXTLT, fund prices. Can get: real silver quotes 2010-23, by a [third-party guide](https://davidariasfinance.com/scripts/free-options-data/) free after sign-up at OptionsDX (needs the user's yes). Missing: real quotes for GLD, TLT, USO. |
| Costs, capacity | At a gap of 1.5-4% the four options cost 0.3-0.8 of each 100 at risk (`power7.py`). One contract risks about 4% of the value of 100 gold shares, about 9% of 100 oil shares (`contract13.py`). So one gold contract needs an account of twice the price of 100 GLD shares. |
| Trades | About 48 a year, 30 days each |
| Worst case | All four break in one month: -8%. Oil fell by more than half in spring 2020 (known, not tested): a full loss there. |
| Test plan | **Gate, practice only:** (a) swing charged (index x 0.90 is my guess, stress x 0.85) against swing that came, 2008-19: together t of 2 or more; (b) real funds that sell calls, GLDI and SLVO 2013-19 and USOI 2017-19, against gold, silver, oil, fee added back: above 0 in two of three. If either fails, stop. **Exam 2020-26 and since 2023:** above bills in both; above 0 after the S&P's part; no fund brings more than half; survives a double gap; beats the S&P piece of the same fall. |
| 2020-26 | Closed for us, but not blind: the ◆ sources touch it. |
| Odds | Gate 35%. All lines 6%. |

| **Card 2** | **Report night, only when clearly dear** |
|---|---|
| Rule | The 30 largest US shares. On the last evening before the report, sell the straddle with the nearest end date after it; buy wings two swings away. Only if the report move charged is at least 1.25 x the share's average move at its last 8 reports. Buy all back the next evening. |
| Size, maximum loss | 0.5% of the account per share, at most four shares a night (-2%) |
| Why it should pay | Small investors buy these options and lose 5-9% on them ([de Silva, Smith, So](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4050165)). |
| Evidence for | Straddles lost about 8% on report day, liquid firms, before costs ([Dubinsky and others 2019](https://research.vu.nl/ws/portalfiles/portal/108247883/Option_Pricing_of_Earnings_Announcement_Risks.pdf)). Charged move against own history sorts the result ([Milian 2023](https://www.mdpi.com/1911-8074/16/5/270)). |
| Evidence against | 36 large shares, 2,290 reports, 2010-25: the move beat the charged one in 43.3%; fair is 42.5%. After the gap sellers lost 2.0% of the price, buyers 5.3% ([GitHub project](https://github.com/ridders77/earnings-move-checker)◆). |
| Break-even | Ten days left, move 10% too dear: +3.6 for each 100 at risk before costs; +1.9 with a 2% gap, +0.1 with 4%, -3.3 with 8% (`report8.py`, made-up shares). |
| More than a little of the market? | Yes, if it earns: it has no direction. |
| Different from before | r142 saw nothing in 30-day options with a report inside. New: one night, largest shares, own-history filter. |
| Data | Quotes came only Mon/Wed/Fri until Oct 2024 and short end dates are partly missing, so many nights cannot be tested. Practice: own fear indices of Apple, Amazon, Google, Goldman, IBM, 2011-19 (about 180 reports). |
| Costs, capacity | One contract on a $200 share risks about $1,800. At 0.5% that needs an account of about $350,000 (`contract13.py`). Small accounts cannot do it properly. |
| Trades | My guess: 30-40 a year, one night each |
| Worst case | Several leaps in one report week: a few times -0.5% |
| Test plan | Practice: above 0 before costs, t of 2. Exam at real quotes: above 0 in 2020-26 and since 2023; t of 2.5 (many tries already); better than without the filter; survives a quarter worse prices. **2020-26 is half used** (r137, r142). |
| Odds | 3% |

| **Card 3** | **Pay less (a rule for the page, not an earner)** |
|---|---|
| Rule | Show only names whose gap is below 3% of the straddle's price. Never "at market": order at the middle, give way in small steps, never past three quarters of the gap. Sell in the days before the third Friday; buy after the Monday that follows. Let options end instead of buying back. |
| Size, maximum loss | None of its own: it changes the price of a trade, not its risk |
| Why it should work | The gap is the only sure loss. Covered-call sellers roll on those two days and press prices. |
| Evidence | Timed trades pay under 40% of the usual cost measure ([Muravyev, Pearson 2020](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2580548)). Small investors really paid 1.07% of the price, not 2.59% ([Barardehi and others](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5979974)◆). The swing charged rises before the third Friday and falls after, about 2% ([Gao, He, Hu](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4637020)); half of abnormal option returns fall on the two roll days ([Garcia-Ares, Muravyev](https://www.fma.org/assets/docs/Derivatives2025/GarciaAres.pdf)◆). |
| Its limit | r142's best sort earned 3.6 before costs (t 1.4). Paying only 40% of the gap leaves about 0.5 (`check12.py`). |
| Different from before | No round studied when and how to trade |
| Data, years | Have. Prices only, no results, so no exam year is opened. |
| Capacity, trades, worst case | Small orders only, which suits a small investor. Every option trade. The order may not be filled. |
| Test plan | At least 20 names below 3%, and 8 of 10 still there a year later; the cycle worth 1% of the price in 2019-22 and in 2023-26 |
| Odds | 60% that it cuts the cost by a third; 2% that it makes selling pay |

| **Card 4** | **A bet with a floor (a use, not income)** |
|---|---|
| Rule | For a bet on one share through a dangerous night: buy one call, 60-90 days, names from card 3 only. Sell it when the reason is over. |
| Size, maximum loss | The price paid, at most 1% of the account. One call on a $200 share costs about $1,300 (swing 35% a year, `contract13.py`), so this needs about $130,000 or a cheaper share. |
| Why | Nobody pays for this; it costs. But a stop does not help when a share opens 20% lower. |
| Evidence | Bills plus three-month S&P calls, 2006-19: +2.8% a year, worst fall 27; an S&P piece with that fall +5.2% (`calls2.py`, formula). r140: share +2.00 a trade, call +0.50. |
| More than a little of the market? | No. Owning less is cheaper. |
| Data, trades | Have. Few trades, weeks each. Costs: one gap in, one out |
| Test plan | None; r140 used 2020-26 |
| Odds | 2% as an earner |

## 4. What options are still good for
- **A thermometer.** The straddle's price is the best free forecast of the swing. In r142 the market charged 99 where 101 came, and 76 where 83 came. The page can say "the market expects ±x% until this day". A dear option is a warning, not an offer.
- **A bet with a known maximum loss:** card 4.
- **Not protection for the whole account.** Owning less was cheaper: the official protection index lost 1.8% a year against it ([AQR](https://www.aqr.com/-/media/AQR/Documents/Journal-Articles/Pathetic-Protection-JAI-Wint19.pdf)).
- **Not a cheaper entry.** Sold puts did worse than the share (r137, r140).

## 5. Looked at and rejected
| Idea | Why not |
|---|---|
| Sold S&P options with wings | Behind bills since 2015◆ (section 1) |
| Switching between buying and selling by forecast | No order in the practice years (`dial1.py`) |
| Calendars (sell 1 month, buy 3) | -2.4 for each 100 paid; -5.5 with a gap of about 2% (`calendar6.py`, 2006-19) |
| Covered calls | More income meant less return ([Israelov, Ndong](https://alphaarchitect.com/covered-calls/)) |
| Collars | +3.2% a year above cash against +7.3% for the S&P, 1986-2014 ([AQR](https://www.aqr.com/-/media/AQR/Documents/Journal-Articles/Risk-and-Return.pdf?sc_lang=en)) |
| Tail hedge VXTH | One quarter of 2020 makes it ([Szado 2020](https://cdn.cboe.com/resources/education/research_publications/Szado_Portfolio_Diversification_LONG_VIX_fut_&_opt_June_15_2020.pdf)◆) |
| Long-dated or deep calls instead of shares | No study found; by formula equal to an S&P piece in 2013-19, 3.7 points a year worse in 2006-12 (`calls2.py`) |
| Call spreads after a crash | Same position as the sold put spreads of r138-r139; used up |
| Buying before reports | 36 large shares: -0.2% (2010-17), -3.1% (2018-25◆) before the gap (card 2's project) |
| Closing sold options early | 14 years of SPY: no clear edge ([source](https://www.theoptionsbench.com/managing-options-trades-backtest/)◆) |
| Momentum, skew, curve sorts | 24 sorts: 17 pay before costs, none after ([O'Donovan, Yu](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4806038)) |
| Expiration week of the S&P | 2002-12 +0.18% (t 0.8), 2013-19 +0.45% (t 2.4), other weeks +0.09% and +0.18% (`opex3.py`); not stable |
| Night, weekend, same-day options | The gap is larger than the effect; no data |
| Box-spread cash funds | Same as bills in 2023-25 ([comparison](https://portfolioslab.com/tools/stock-comparison/BOXX/SGOV)◆) |
| Company buy-back offers to holders of under 100 shares | Foreigners can have 30% of the whole payment withheld ([example filing](https://www.sec.gov/Archives/edgar/data/86115/000110465921112235/tm2126661d3_exa1b.htm)) |
| India | As far as I know, not open to a small foreign investor |

## 6. Notes for the test plan
- **Used up, 2020-26:** options on shares, 20 market and industry funds, fear futures, straddles, options at the rebound's moments, option signs. **Still closed:** gold, silver, oil, bonds.
- **Trap 1:** selling at the VIX itself shows +24.5 for each 100 of premium instead of +10.1 (`dial1.py`).
- **Trap 2:** no formula result may count as proof for options with wings (table in section 2, row 2).
- **Weak ruler:** if card 1 were real (10% too dear), seven years would show a t of 2 in only 23 of 100 cases (`power7.py`). The exam can reject it, hardly prove it. A paper version balanced with shares every evening swings less than half as much (29 against 66, `hedge10.py`). Use that for the gate.
- **Unfinished:** the real gaps of SPY, DIA, GLD, SLV, USO, TLT and the 30 largest shares. The first step of card 3 would measure those we have quotes for.
- **Worth remembering:** OptionsDX may hold real quotes from before 2019, which this class never had (third-party guide, card 1; I did not check the site).
