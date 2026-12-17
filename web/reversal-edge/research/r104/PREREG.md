# Round 104 plan: trend in profitable companies (written before any judged run)

Your request (2026-12-17): "I am not satisfied. Find something better like trading in trend or the one is profitable company. Think smarter"

## The idea in plain words
- **Profitable company**: paid a cash dividend in the last 400 days (Yahoo's dividend record, which starts in 2010) and is not
  loss-making in its latest usable annual accounts (Yahoo has these only from FY2022; this is the live list's own rule, so it does
  nothing before 2023). One line: a company that pays its owners cash is almost always making money. Full accounts before 2022
  are not available to us (Yahoo only).
- **Trend**: the stock closes at its highest close of the last 120 sessions (about six months) while above its 200-session average.
- **Handoff**: the trend book sells everything when the market turns stormy (market momentum -1.18 or lower), which is exactly the
  weather in which your swing strategies start buying, and buys nothing until the weather clears. The same money works in both
  weathers instead of sitting idle.

## Exploration (design years only; files explore104*.py, outputs in the work folder r104/explore_*.out)
Every exploration script cuts the live panel at 2019-12-31 before anything is computed; 2004-12 is the Tadawul library (price only).
No 2020-26 number has been computed for any rule of this round.
- Holding each group equal-weight (no timing, no costs), 2013-19: dividend payers +4.8% a year (2013-16 +5.6%, 2017-19 +3.5%),
  non-payers -2.9% (-5.2%, -0.2%), all stocks +1.3%. Payers still fell 52% in 2014-16.
- Every signal as its own trade: breakouts in payers beat breakouts in non-payers in every entry/exit pair tried, in both halves of
  2013-19 (52-week high + 100-session-average exit: payers +7.0% a trade, non-payers +0.5%). Slow rules beat fast ones.
- The book (20 x 5%, 3 buys a day): the payer filter roughly halved the worst fall (e.g. 120-session high + 100-session-average
  exit: all stocks +5.3% a year, fall 40%; payers +9.5%, fall 20%). The market-trend filter (equal-weight market above its 200-session
  average) was mixed; sizing by volatility helped in 2013-19 and hurt in 2004-12 (dropped); the pick order hardly matters.
- The storm handoff lowered the worst fall in all four rules below, in 2013-19 (e.g. 20.0% -> 14.1%) and, by less, in 2004-12
  (all stocks, price only), at about the same growth; it cost growth in 2017-19 and 2009-12 (short storms).
- Random entries (same days and counts, random payers in an uptrend, same exits and handoff): the 120-session rule beat 99 of 100
  draws on growth in 2013-19.
- One account: the trend book's daily returns are uncorrelated with Strategy A's and Swing 3 a day's (about 0.0). 2013-19:
  Strategy A alone +2.4% a year, fall 6.0% (ratio 0.40); A + trend book at 75% +9.6%, fall 12.5% (0.77). Swing 3 a day alone +2.5%,
  4.2% (0.59); + trend at 50% +7.3%, 8.3% (0.88). Any trend share raises the fall a little: the risk-limit default ("worst fall
  no bigger than the strategy's own") cannot be met exactly; at the same fall the pair grows about twice as fast as a bigger A.

## Data (frozen; nothing refits during the test)
- Prices and gates: `<work>/r100_snapshot.pkl` (live panel at the 2026-12-16 close, prices adjusted for dividends, loss check
  frozen; sha256 b1bb275521cf0a8b...). 273 stocks; it holds today's listed stocks (2 stopped trading in 2026), so companies that left
  the market earlier are missing: a known bias of every Yahoo-panel round, likely against non-payers more than payers.
- Dividend record: `<work>/r104/r104_div.pkl` (276 files, 2,951 cash dividends, last ex-date 2026-12-10, sha256 8ff6b32ccb5f8f95...).
  A dividend counts from its ex-date (known at that close).
- 2004-12: the Tadawul library, price only, no dividend record: there only the trend engine (all stocks) can be checked.

## The rule, QT ("Trend in profitable companies")
At each close, a candidate is a stock that is: liquid and eligible (the live list's flag), with 250+ sessions of prices, a
profitable company (above), closing at its highest close of the last 120 sessions, and above its 200-session average.
- Buys: at the next open, at most 3 a day, lowest 60-session volatility first, 20 positions of 5% of the account.
- Sale: at the next open after a close below the 100-session average.
- Weather: no buys after a close in storm or deep weather (market momentum -1.18 or lower); after such a close, every position is
  sold at the next open.
- Costs 0.4% round trip; idle money earns nothing (the stress default); signals at the close, trades at the next open.

## Candidates and the pick (design)
Four rules, all with the payer universe and the handoff: B120/MA100 (the rule above), B250/MA100 (52-week high), B55/ATR5
(55-session high, sale when the close is 5 x ATR(20) below the highest close since the buy), B250/ATR5.
Pick = highest 2013-19 ratio (growth a year / worst fall) among those with growth > 0 in 2013-16 and in 2017-19 and whose
all-stocks, price-only version (the same rule with the handoff, on the 2004-12 library) has growth > 0 in 2004-08 and in 2009-12. The exploration says B120/MA100 (0.66); the judged design
run recomputes it, and this rule decides if it differs.

## Judged tests (2020-26 is opened once, after this plan is pushed)
- **T1 works on its own**: the pick, 2020-26 growth > 0 and ratio at least Strategy A's own 2020-26 ratio (same engine, same
  frozen data); 2023-26 growth > 0.
- **T2 the profitable filter matters**: 2020-26 ratio of the pick > the same rule on all stocks.
- **T3 the entry matters**: the pick beats at least 70 of 100 random-entry draws on 2020-26 growth (seed 1040; on each close the
  rule bought k stocks, k random payers closing above both their 100- and 200-session averages, not held; same exits and handoff).
- **T4 one account**: Strategy A + the pick at 75% has a higher ratio than Strategy A alone in 2020-26 and in 2023-26; Swing 3 a
  day + the pick at 50% has a higher ratio than Swing 3 a day alone in 2020-26 and in 2023-26. (The account's daily return is the
  sum of the swing strategy's and the scaled trend book's; at most 100% invested.)
- **T5 stress (the pick alone, 2020-26)**: growth > 0 with 0.8% costs; growth > 0 a day late (every buy and sale one session later);
  at least 6 of these 9 neighbours with growth > 0: 55- or 250-session high; sale below the 50- or 200-session average; 15 x 6.67%
  or 30 x 3.33%; payers two years running; handoff only in deep weather; no handoff.
- **T6 no look-ahead**: panel and dividend record cut at 2016-06-30, 2021-06-30 and 2025-06-30: every trade sold by the cut
  (signal day, stock, buy day and price, sale day and price) and every position open at the cut identical to the full run.

**Verdict: PASS only if T1-T6 all hold.** Every candidate, neighbour and pair is reported by period (2013-19, 2020-26, 2023-26,
2013-26; 2004-12 for the price-only engine), with interest shown as information. Bader strategy + the pick at 75% is shown too.

## After
PASS: "Trend in profitable companies" goes into the strategy book as a research strategy to watch, with its daily signals;
nothing you trade changes without your yes. FAIL: reported as it is, and nothing is added.
