# Round 132 plan: what the companies themselves file (step 1b of round 131; written on 25 December 2026, before any filing was read)

**Why.** Round 131's first table (every price fact alone, years up to 2019) says what the literature says: on the 1,000 most traded US shares the known price patterns faded after 2003 and were gone in 2013-19. A cleverer learner on the same prices is not the answer; a new kind of fact might be.
The US regulator (SEC) keeps, free and official, every company's accounts with the day they were filed (as data since 2009), the day of every results announcement (form 8-K, item 2.02), and every purchase or sale by the company's own bosses (form 4, as data since 2006).
The user allowed `data.sec.gov` and `www.sec.gov` for this environment on 25 December 2026, 10:12 UTC.

## Data
Companies of round 131's list that file with the SEC (matched by today's ticker, as the company's own record at the SEC gives it; only companies that filed accounts for one of the last quarters). A figure is used only from the evening **after** the day its filing arrived. Restated figures are not carried back: each evening sees the latest filing of that evening. Size of a company = price x shares, with later share splits taken out.
If the size found this way is less than three times the money traded in the share on a normal day, the share count belongs to another class of share and the price facts are unknown. A late correction of an older period does not replace newer accounts.
Companies rename the lines of their accounts (most did in 2018): when no single name gives an answer, the names are joined, the first name first. All of this was settled by looking at figures of a few companies, never at what their shares did next.
Same weakness as before: companies that no longer trade are missing. The list, the evenings, the 40 sessions, the measures and the t-values are those of round 131.

## The facts (16 of the 18 below; each with a direction from published research, none chosen by looking)
- **quality:** gross profit against assets (Novy-Marx 2013); cash from the business against assets (Ball and others 2016); return on equity, last four quarters (Hou, Xue, Zhang 2015); profit that is not cash, less is better (Sloan 1996); change in gross margin over a year (Piotroski 2000).
- **news:** surprise in profit and surprise in sales against the same quarter a year before, measured in the company's own usual swings (Foster 1984; Jegadeesh and Livnat 2006); the price's reaction in the two sessions around the last results day, market taken out (Chan, Jegadeesh, Lakonishok 1996); the average of the last four such reactions.
- **shares:** change in the number of shares over a year, less is better (Pontiff and Woodgate 2008); money returned to owners (buybacks less new shares, plus dividends) against the company's size (Boudoukh and others 2007); growth of assets, less is better (Cooper, Gulen, Schill 2008).
- **price paid:** profit, free cash, sales and research spending, each against the company's size (Lakonishok, Shleifer, Vishny 1994; Chan, Lakonishok, Sougiannis 2001).
- **bosses:** number of different officers and directors who bought their own share in the open market in the last six months; their purchases against their sales (Lakonishok and Lee 2001; Cohen, Malloy, Pomorski 2012).
  **Dropped on 25 December 2026, 10:18 UTC, before any result:** the user allowed both sites, but `www.sec.gov` answers an automated program without a contact address with a refusal (403), and it is the only place with the bosses' trades as data. The refusal is respected. So there are **four families and 16 facts**. Everything else comes from the official service `data.sec.gov`, which answers.
Banks, insurers and property trusts have no gross profit: that fact is unknown for them, which counts as the middle.

## Step 1, 2011-2019 only
- **C**: nothing learned. Equal votes inside a family, equal votes for the four families, places among the evening's 1,000 most traded shares.
  Exactly: a fact becomes a place (-0.5 to 0.5, unknown = 0) times its direction; a family's mark is the mean of its facts' places, turned into a place again, so that every family weighs the same; the score is the place of the four families' sum.
- **CS**: as C, but each profit, cash and price-paid fact (gross profit, cash, return on equity, profit that is not cash; the four prices) as a place inside the share's own sector, where at least five shares of it are known.
- **CN**: as CS, and the final place is counted inside the share's own third of wildness (swing over 250 days), so that the score takes no side for calm or for wild shares. That also makes luck smaller: the whole third moves together.
- **CL**: a straight line that must respect the directions, taught anew every January on 2011 to that day, from 2014 on. Information only: too few years to be trusted.
- **P + C** (or CS, CN): equal votes with the price mark chosen in round 131, only if that one passed its own gate.
**The choice** between C, CS and CN: the highest t-value of *favourites* over 2011-2019; within 0.3 of the best, the simplest (C, CS, CN).
**Gate:** favourites (highest fifth minus average, 1,000 most traded, 40 sessions) above 0 in 2011-15 and in 2016-19, t of 1.5 or more over all nine years, above 0 on the 200 most traded over all nine years, and at least three of the four families above 0 on their own over the nine years (it was three of five: with one family fewer the bar is higher, not lower).
If the price mark passed its gate too, the final score is P + the chosen one (equal votes), provided it is not worse than the better of the two alone in both halves; otherwise the one that passed. If neither passed, 2020-26 stays closed and the US map gets no score.

## Step 2
The exam of round 131, unchanged (six lines, 2020-26 once, check 2023-26). Line 3 (other countries) can only be asked of the price part; if the final score is C alone, line 3 becomes: the shares ranked 1,001 to 2,000 by trading (never looked at), favourites above 0 in 2020-26 with t 1.65 or more.

**What was already seen of the closed years** (added 25 December 2026, 10:37 UTC, before any result here): round 112 read eight plain health checks and cheapness, from Yahoo's yearly accounts, for the 200 US shares of the map from April 2023 to October 2026. They gave nothing (healthier third -0.3 points, cheaper third -0.3; the best single one was "profit up", +1.3). The facts here are quarterly, dated by their filing and judged on 1,000 shares since 2020, but quality and price overlap with those. So line 1 of the exam is cleaner than line 2.

My guess before looking: 1 in 3 that one of the three passes the gate, 1 in 6 that the final score passes the exam.
