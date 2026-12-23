# Open decisions (saved 2026-10-30 at the user's request: "save this, I will come back to it")
LIVE SINCE 2026-11-10 (the user: "Let's go back to previous strategy stretch with ML"): plan Z = the Z score rule (stretch Z touch, ML rank 50%+,
market model positive, market momentum -1.18 or lower, profitable), 5 positions of 5%, most volatile first, hold 40 sessions, no stop; reported
through the plan book (daily/planbook.py kind "Z"). Plan A (below) was live on 2026-11-09 only and made no trade.
11. OFFERED 2026-11-10 (round 70, r70/RESULTS.md): pacing for the Z score plan - at least 3 sessions between two new positions (one buy a
   day, the most volatile signal). Same growth over 2013-26 at 5% (+4.2% vs +4.1% a year) with a 3.8% worst drawdown instead of 6.1%; less
   growth than live in 2020-26 at the same size (+4.2% vs +4.9%), so it did not pass the advance rule; the yearly re-choice supports it.
   At 8% positions (exploratory): +5.6% a year over 2013-26 at the live rule's 6.1% drawdown. Waiting for the user (pacing yes/no, 5% or 8%).
   Round 70 also retired options 1 (ML bar 70%: now worse) and 4 (split exit: no gain in the verified engine).
Round 71 (r71/RESULTS.md, the user asked for another indicator like stretch Z): 8 stretch-style indicators tested; none improves the plan.
   The liquidity shock (price moving on thin trading) tells good signals from bad ones (t 5.2) but a 5-slot account cannot use it.
12. OFFERED 2026-11-13 (round 71): compute traded value from the raw close instead of the dividend-adjusted close (removes a mild
   look-ahead in the liquidity filter and stops old signals changing after dividends); needs the ranker and the market model refit;
   first estimate: 2013-19 drawdown 7.6% instead of 6.1%, 2020-26 unchanged. Waiting for the user.
Improvement loop (the user, 2026-12-04: "Now let's do a loop of trying to improve the strategy. Take all tokens needed and time."):
   Round 77 (r77/RESULTS.md): the live rule is not fragile - flat threshold surfaces, 4 of 72 trades on a knife-edge, data revisions
   move yearly growth by under 0.6 points. The 6004 / 4321 flip-flops are a reporting problem; a decision log would fix them (open).
   Round 78 (r78/RESULTS.md): market exit, pre-turn cap 3, deep sizing, hold 60, two tranches - none passes; hold 60 and the market
   exit collapse in 2004-12 (+0.5% a year vs +5.6%). Round 79 (r79/RESULTS.md): one account with the US sell-off swing, SPY tranches
   or the SPY dip - none passes; the US sleeves beat bigger Saudi positions but deepen 2008 (27% vs 18%) and lower the 2020-26 ratio.
   Round 84 (r84/RESULTS.md): 3 extra slots for signals from session 6 of a sell-off - the best 2013-26 result of the loop (extra trades
   81% / 88% winners) but in 2004-12 the late signals were falling knives (extra trades 40% winners, -6.2% each): fails. Extra slots
   after the market turn: fails. Round 85 (r85/RESULTS.md, open offer 13): a 25% calm-near-the-high sleeve for the idle money adds
   about 2 points a year and passes 2004-12, but in 2020-26 bigger plan positions beat it at the same drawdown: fails.
   Round 86 (r86/RESULTS.md): removing one part at a time - every part earns its place (the market model most: without it 2013-19
   +1.39% vs +3.10%); the loss filter (the user's rule) costs 0.29 points a year in 2020-26, information only. Round 87
   (r87/RESULTS.md): the SAR 3m liquidity bar and the 40-session hold stay; in 2004-12 the hold curve is steep around 40.
   Loop conclusion: keep the live plan unchanged; the flip-flops need the decision log (open), not a rule change.
   Round 88 (r88/RESULTS.md, the user: "I want to risk less, more reward, more signals"): no version gives all three in every
   period at one size. 14. OFFERED 2026-12-04, two of the three: G3 (10 slots, at most 2 new buys a day, Z lines -2.22 / -1.87,
   2.5% each) = less risk and about 1.8x the trades, about 0.65 points a year less growth in 2020-26; or the plan plus round 85's
   calm-stock sleeve = more growth and many more trades, about double the worst drawdown in 2013-26.
   DONE 2026-12-04 (the user: "Let's name the current strategy (bader strategy) and we can go back to whenever we want. ... move to A.
   Keep the stock that we hold with their %"): Strategy A is live from the 2026-12-03 close (first buys at the Sun 06 Dec open); the
   Bader strategy (5 x 5%, -2.62 / -2.08) is saved in daily/settings.json; 4001 stays at 5% until its sale on Wed 20 Jan. v34/README.md.
Improvement loop 2, on Strategy A (the user, 2026-12-04: "Do another loop to improve the strategy"):
   Round 89 (r89/RESULTS.md): Strategy A is not fragile - smooth surfaces; data revisions move its yearly growth by about 0.2 points.
   Closest miss: Z lines at the 2.75% quantile (-2.31 / -1.91) were better in all three periods, but the next value (2.5%) was 0.06
   points below A in 2020-26, so it fails the plateau check. Round 90 (r90/RESULTS.md): four ways to use the 2-a-day cap (weekly
   signals first, 4 buys on a sell-off's first day, skipped signals wait 5 sessions, skipped stocks not blocked) - none passes; late
   buys were good in 2013-19 and poor in 2020-26. Round 91 (r91/RESULTS.md): bigger positions in narrow sell-offs - fails; which
   sell-offs gave the better trades flips between eras. Loop conclusion: keep Strategy A unchanged.
   DONE 2026-12-23 (the user: "Build decision log"; the round-77 offer): daily/decisions.json fixes every buy the list showed until
   its sale; the plan book takes held positions and free slots from it (declog/README.md). Seeded with 4001 and 6010.
Round 76 (r76/RESULTS.md, the user: "a model that do a million rounds to understand the market and features ... with out overfitting"):
   2.9 million price-and-volume rules per search on Saudi 2013-19, judged against 20 searches on time-scrambled data (60.7 million rule
   tests). No rule beats luck (one by a hair, then it failed the honest check); nothing reached confirmation. Description only: the best
   40-session rules are the plan's own territory (sell-off + volatile stocks; the top one holds 80% of the plan's signals) and held on all
   three unseen sets; "oversold" alone carries no information outside sell-offs. 13. OFFERED 2026-11-15: an account test of a weak,
   Saudi-only pattern (calm stocks near their 1-year high beat the market in normal markets, when the plan is in cash). Waiting for the user.
Round 75 (r75/RESULTS.md, the user declined pacing on 2026-11-15 and asked for "a model that help with taking the trade and positions"):
   walk-forward RISK (how far a trade falls) and EDGE models, 2004-26, used to size, skip and choose. Nothing passes; each use helped
   one period and hurt the other. Trade results here are decided by the market, which the gates already use (as round 62 found).
Round 74 (r74/RESULTS.md, the user: a near stop, one win paying for about 4 losses; "find an edge"): no new entry passes the frozen
   test. A -3% stop order on the live plan is affordable (22% winners, payoff 5.8, worst trade halved, growth 2013-19 +2.8% vs +3.2% and
   2020-26 +3.4% vs +4.5%) but the worst drawdown stays about the same, because losses cluster in sell-offs. B3 (market turn + break of
   yesterday's high) has a consistent but fragile per-trade edge; B2 (inside-day break + trail) has the 4-to-1 profile but failed 2023-26
   and US 2010-17. Era 1 now runs from the terminal's built-in library. Rebound Edge column installed as information only (2026-11-14).
TERMINAL v33 (2026-11-13, the user: "Keep the original strategy just add the new one as indicator in the chart"): Industry Z panel (round 72's
   H3: the average stretch Z of the other liquid stocks of the same industry, at least 3), legend reading and a sentence in the Z-touch
   plan text. Context only; the live rule is unchanged. Computed in the browser from the stored daily bars (from 2019). Data finding:
   91 stored Saudi stocks (Aramco 2222 and the newer listings added 2026-10-24) are not in the 15:48 data task's list, so their stored
   prices stopped on 2026-10-22; their charts are stale and Industry Z for their industries uses fewer stocks. DONE 2026-11-14 (the user: "Add the 91 stocks
   (including Aramco) to the 15:48 data-update task"): the task now lists TASI + 284 codes (prompt copy: tadawul/routine_prompt.txt).
Round 72 (r72/RESULTS.md, the user's four momentum helpers, pre-registered): pulse acceleration (H1), prior momentum (H2), industry-wide
   stretch (H3) and RSI with heavy volume (H4), alone, combined, as a slot order (Capitulation Score) and with 6-ATR / -25% stops.
   None passes; every filter lowers the sleeve's Sharpe and Calmar in 2013-19. H3 has a real event-level edge in Saudi but the live rule
   already captures it; H4 hurts; buying at once beats waiting for a bounce. Era 1 (2004-12) not run: the Kaggle library is missing.
WAS LIVE 2026-11-09 to 2026-11-10 (round 67, r67/RESULTS.md, the user's choice "Let put A"): plan A - buy only Market returned signals (option 7),
10% of the account each, at most 5, most volatile first, hold 40 sessions, no stop; Z score signals off (they run as the shadow book);
ML leaders / breakouts shown for reference only; idle money in a SAR money-market fund. Switches: daily/settings.json.
Audit 2026-11-10 (round 68, r68/RESULTS.md): numbers confirmed by an independent rebuild; the list now follows daily/planbook.py (the tested
rule replayed: plan book, free slots, repeat signals ignored). Plan A rests on 53 trades in 14 years.
Stop loss for plan A (round 69, r69/RESULTS.md, the user asked for one): 36 stops tested, none improves it (the plan buys the retest of the
market low, so dips after the entry are normal; stops lock them in). More, smaller positions (8 to 20 slots at the same 50%) are not better
either. Plan A stays 5 x 10%, hold 40 sessions, no stop.
Nothing below is switched on. Live rule today: Z swing (daily -2.62 / weekly -2.08, ML >= 50%, market model > 0, market momentum
<= -1.18, profitable company), buy next open, 5% per stock, at most 5, hold 40 sessions, no stop.
Switched on 2026-11-06 at the user's request ("Yes let's switch to scanner C"): the ML score now comes from ranker C (round 58,
r58/RESULTS.md) instead of M0. The rule itself (ML >= 50% and the rest) is unchanged.

1. ML bar 50% -> 70% (round 38, r38/RESULTS.md). Passed the pre-registered rule. Per trade 2020-26: 74% win, +8.7% vs 72%, +7.6%;
   2023-26 +6.4% vs +4.6%. In the 5-position account: about the same return per year, fewer trades (29 vs 43 in 2020-26), higher win rate.
2. 12% stop order (round 39, r39/RESULTS.md). Rule answer: no stop (missed by 0.1 pt on the worst-5% trade). With it: account return
   +2.2% vs +1.7% a year and drawdown 5.2% vs 5.6% in 2020-26, but win rate 65% vs 72%, average trade +5.5% vs +7.6%.
3. Sell when stretch Z is back at 0 (round 41, r41/RESULTS.md). Not adopted (regime-dependent). 2020-26: 86% win vs 72%, worst-5%
   trade -6.0% vs -12.3%, account drawdown 4.4% vs 5.6%; 2013-19: average +12.1% vs +19.5% (sells long rebounds early).
   Suggested: show it in the scanner / signal card as an optional "low-risk exit" and track both exits live.
Related findings: further falls after the buy are not predictable from volume / candles / volatility (round 40); scale-in halves
drawdowns but lowers returns (round 41); recently (2023-26) the edge is mostly timing (buying in sell-offs), not stock choice.
Also tested afterwards (round 42, r42/RESULTS.md): buying on the first green candle (big volume / strong close) with the stop under it -
not adopted; the stop is hit in about half the trades and the wait for the candle lowers returns in 2020-26.
4. Split exit (round 43 context, r43/RESULTS.md): half of each position held 40 sessions, half sold when stretch Z is back at 0.
   Return about +2.3% of the account a year in 2013-19, 2020-26 and 2023-26 alike; ratio return / drawdown 0.45 / 0.51 / 0.85 vs
   0.55 / 0.31 / 0.26 for the live rule. The robust choice (best worst period); a mix of two tested exits, not a new discovery.
Round 43 (book rules: Connors close entry, RSI(2) entry and exits, 200-day filter; Turtle Soup; Bulkowski dead-cat; Nagel volatility;
George-Hwang 52-week low): nothing beats the live rule in both periods.
5. Position size (round 45, r45/RESULTS.md): Kelly says 5% per Z-swing position is too small. 10% positions (still at most 5):
   about double the Z swing's contribution (+5.9% / +3.6% a year in 2013-19 / 2020-26) with a worst drawdown of about -10%.
6. Idle money (round 45): the Z swing is invested only ~5% of the time. Core v2 (ML ranking + trend breakouts, in the terminal's
   Core panel) made +11% / +20% a year (2013-19 / 2020-26, Sharpe 0.91 / 1.39, worst drawdown -23% / -19%); with the Z swing on top
   +12.5% / +20.2%. A bigger decision (much more market exposure), so not switched on.
7. Buy only after TASI turns (round 47, r47/RESULTS.md): take a Z-swing signal only if the TASI proxy (equal-weight liquid stocks) has
   bounced at least 4% off its 20-day low in the last 20 sessions (after being 10%+ below its 1-year high). Passed the pre-registered
   rule and its robustness checks. Per trade 2020-26: 86% win, +11.8%, worst-5% -5.6% vs 72%, +7.7%, -11.9%; account ratio
   0.55 vs 0.25 (2013-19: 0.39 vs 0.23). Caveats: designed after seeing the first test; only 3 of 5 sell-offs with both kinds of
   trades favour it; failed in the 2005-09 US bear market (4% bounces were bear rallies). On 2026-11-02 it is ON (bounce on 10-26).
Round 47 also found: none of 14 classic TASI bottom signals (Lowry, Zweig, Desmond, Connors RSI(2), Williams VIX Fix, breadth
washouts, VIX, oil) beats simply being in the live sell-off window as a market timer.
   Note (round 49): option 7 works only as a "shadow book" - run the live rule on paper and actually buy only its trades that start
   after the turn (a stock the paper book bought before the turn stays blocked for its 40 sessions). Gating the signals instead
   (letting pre-turn signalers be bought on a later signal) is much weaker (2020-26 ratio 0.37 vs 0.34, 2023-26 worse).
   Switch added 2026-11-08 at the user's request ("put this in setting to be on and off"); then the user chose two signal sets, both ON
   ("let us keep the off setting called z score and has own signals. and the option 7 is called market returned signals ... both are on"):
   the daily list shows "Z score" (the live rule) and its own "Market returned" section (option 7). daily/settings.json.
   The daily list prints the turn window every day; the terminal's Settings has its own view switch (as the list / on / off).
8. Z swing v2 (rounds 48-50, overnight 2026-11-03): option 7 (shadow turn gate) + option 1 (ML bar 0.7) + option 4 (split exit:
   half held 40 sessions, half sold when stretch Z is back at 0), 5 slots. Passed the combination test and 10 of 12 stress variants
   (costs, slippage, a day late, nearby settings). Same size as live: 2013-19 +2.4% vs +1.8% a year, max drawdown 5.4% vs 6.4%;
   2020-26 +1.5% vs +1.5%, drawdown 3.0% vs 4.4%, 89% vs 63% winners; 2023-26 ratio 0.70 vs 0.33. The gain is mostly lower risk
   (worst sell-off -0.07% vs -2.87% of the account in 2020-26), not more return. Saudi-only: the turn gate failed the US 2018-26 check.
   Round 48: 5 x 10% (instead of 5 x 5%) is the largest size with drawdown <= 15% in both periods; more, smaller slots did not help.
9. Z touch momentum filter for Z swing (round 60, r60/RESULTS.md): take a Z-swing signal only if the stock's 120-session net
   stretch-Z touches are <= -9 (more down-touches than up). Met the pre-registered rule (2020-26 +8.7% vs +6.5% per trade; sleeve
   ratio 0.24 -> 0.34 / 0.23 -> 0.26) but failed half the stress tests and the US check. NOT recommended; listed because it passed.
Saved 2026-11-07 at the user's request ("Let's back to them later. Save them."): options 1, 7 and 8 wait for the user.
   Before deciding on option 8, re-run it with ranker C (its numbers used M0). Option 1 was re-checked with ranker C in round 62:
   sleeve ratio 0.31 / 0.25 / 0.39 vs live 0.24 / 0.23 / 0.22 (2013-19 / 2020-26 / 2023-26).
10. DONE 2026-11-09 (round 66, r66/RESULTS.md, the user's choice): Z score signals most volatile first (60-day volatility) when there are
   more signals than free slots; ML rank 50%+ stays a filter. Volatility + ML blended was tested and lost to volatility alone in every
   era. Market returned keeps the ML order. Switch: daily/settings.json "zscore_order": "volatility" or "ml".
Overnight conclusion (rounds 48-53): the split exit (option 4) is the one Z-swing change that holds across markets (better in 7 of
10 market-eras: Saudi, US, India, GCC). v2's turn gate is strong in Saudi (both periods, stress-tested) but helps in only 5 of 10
market-eras elsewhere, so treat it as a Saudi-specific choice for lower risk. Size: 5 x 10% keeps drawdown under 15%.
