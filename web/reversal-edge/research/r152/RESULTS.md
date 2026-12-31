# Round 152: every Saudi share's character. Habits last, tricks do not, and a share's own dip record is real but small

**In four sentences.** (1) A Saudi share has a character that stays for years: how wild it is, how much it follows the market, how dear it is to trade, how it closes. (2) The famous tricks of a "market maker"
(shaking out holders, false breakouts, winning back falls, keeping jumps, holding up on bad days) do not stay with a share: last year's tricks say nothing about next year's.
(3) One personal record does last: shares whose own dips came back well in the last five years did it again, in 6 of 7 new years and in 28 of 41 other countries. (4) It is worth 0.5 points a trade between the best and the worst third, about the cost of trading, so it describes a share and is no trading rule.

Opened once on 31 December 2026, after `PREREG.md` was pushed. Panel up to 23 December 2026.

## A. Which habits last (rank correlation 2017-19 to 2020-22, and 2020-22 to 2023-26; 1 = the same order again, 0 = no memory)

| habit | first step | second step | |
|---|---|---|---|
| lower shadows longer than upper ones | 0.79 | 0.75 | lasts |
| how far the last price stands above the day's average price (closing push) | 0.74 | 0.68 | lasts |
| price moved per million riyals | 0.73 | 0.61 | lasts |
| gap between buyer and seller (estimate) | 0.62 | 0.63 | lasts |
| moves with the market | 0.61 | 0.65 | lasts |
| days closed at the daily limit | 0.52 | 0.57 | lasts |
| usual daily move | 0.51 | 0.47 | lasts |
| goes its own way | 0.34 | 0.37 | lasts |
| moves at night | 0.31 | 0.31 | lasts |
| money comes in bursts | 0.28 | 0.36 | lasts |
| opening gaps closed the same day | 0.28 | 0.46 | lasts |
| movement packed into its 5 wildest days | 0.12 | 0.24 | does not |
| tomorrow answers today | 0.27 | 0.14 | does not |
| **trick: false breaks down (shakeouts)** | 0.19 | 0.31 | does not |
| **trick: false breaks up (bull traps)** | 0.06 | 0.02 | does not |
| **trick: wins back a fall in five sessions** | 0.16 | 0.18 | does not |
| **trick: keeps a big jump** | 0.07 | -0.03 | does not |
| **trick: holds up on bad days** | 0.25 | 0.13 | does not |

Line 1 (9 of 12 last again): 11, **holds**. Line 2 (4 of 5 tricks do not last): 5, **holds**.

## B. The own dip record (dip = a close 2 standard deviations under the share's own 20-session VWAP; result over the average share after 0.4%)

| Saudi | best third | middle | worst third | best minus worst |
|---|---|---|---|---|
| practice 2009-19 | -0.18 | -0.59 | -1.00 | +0.8, 10 of 11 years |
| **2020-26** (5,485 dips) | -0.33 | -0.34 | -0.86 | **+0.52 (t 2.2)**, 6 of 7 years |
| **2023-26** (3,198 dips) | +0.03 | -0.37 | -0.62 | **+0.65 (t 2.1)** |

| Line of the plan | Came | |
|---|---|---|
| 1. Best minus worst third, t of 2 | +0.52 (t 2.2), since 2023 +0.65 | holds |
| 2. Better in 5 of 7 years | 6 (2020 -0.67, then +0.80, +0.39, +0.34, +1.02, +0.25, +1.08) | holds |
| 3. Sorted by the share's other records: less than half | -0.20 | holds |
| 4. Real names beat 95 of 100 mixes | 100 (highest mix +0.49) | holds |
| 5. Other countries: t of 2, above 0 in 27 | +0.38 (t 3.4), 28 of 41 | holds, by one |

**All five hold.** The second calculation (`../r151/second151.py`) gives +0.59 and +0.72 on 5,473 and 3,190 dips.
Shown too: dips of 1.5: +0.34 (t 1.9); of 2.5: +0.41 (t 1.8); record of 3 years +0.68 (t 3.0), of 10 years +0.70 (t 3.1); bought a day late +0.34 (t 1.5); the best third after 0.8% costs -0.73.
**No trade:** even the best third did not beat the average share after costs (-0.33). As a way to choose among Strategy A's signals it was worse than today's order (practice: 2.2 points under the average candidate; the most volatile first 2.9 above).

## C. The official market makers (description only)
Since the end of 2022 the exchange licenses firms that must keep a buying and a selling price in a share. Five firms cover 189 securities. 129 main-market shares with a known start date, 100 sessions before against 100 after,
compared with the 15 most similar shares without one, and with a pretended start 110 sessions earlier:
- the day's range got smaller (-3.8 of 100), and so did the estimated gap between buyer and seller (-0.03 points); there is more small back-and-forth inside the day. With pretended dates nothing of this shows.
- money traded rose by about a quarter, but it had begun to rise before the maker came: not his doing.
- the price after the start did as the average share (5 sessions -0.1, 20 -0.6, 60 +1.6, 120 +0.9 points, none of it beyond luck): **an official market maker neither lifts nor defends a price. He makes it cheaper to trade.**
Sources, read as search extracts on 31 December 2026: [189 securities on 28 December 2026, 142 of them on the main market](https://www.argaam.com/en/article/articledetail/id/1964036); batches of 2025: [52](https://www.argaam.com/en/article/articledetail/id/1824618),
[38](https://www.argaam.com/en/article/articledetail/id/1825257), [40](https://www.argaam.com/en/article/articledetail/id/1827724), [16](https://www.argaam.com/en/article/articledetail/id/1840374), [20](https://www.argaam.com/en/article/articledetail/id/1796868);
[25 shares left in June 2026](https://www.argaam.com/en/article/articledetail/id/1913123), [12 came back in November 2026](https://www.argaam.com/en/article/articledetail/id/1956236); the [framework of December 2022](https://www.zawya.com/en/press-release/companies-news/saudi-exchange-launches-market-making-framework-for-equity-and-derivatives-markets-b7onn0h8). The list by share and date: `makers152.py`.

## What goes on the page
The character card of a Saudi share: the habits that last, the own dip record with its worth, the official market maker; and in one line that the tricks do not last. No list of picks, not the stock map, no rule uses it. (The page also draws the shares as dots by two habits of your choice: a picture of habits, not of picks.)

## Files
`habits152.py` (19 habits), `own152.py` (nine ways, the machine), `dips152.py`, `world152.py` (41 countries), `makers152.py`, `check152.py`, `exam152.py` + `.json`/`.out`.

## Correction (31 December 2026, while making the page)
On 31 evenings from March to May 2023 the source gives almost no volume for most Saudi shares (about 1/150 of the usual). One habit rested on them: "price moved per million riyals" was an average over all days, and those few evenings decided it (Aramco came out at place 14 of 100 instead of 0). The page now uses the middle day instead of the average day. The habit still lasts: 0.72, then 0.54 (the exam said 0.73 and 0.61). The other habits do not use volume, or only the busiest days.
