# Round 100 results: Saudi short, the calm-day shock bounce - FAIL (plan in PREREG.md, pushed before any judged run)

**Verdict: FAIL** (PASS checks 1, 2 and 4 failed). The rule made money in 2020-26 and beat random picks there, but lost money
in 2023-26. Nothing changes.

Scripts and outputs:
- explorations (design eras only): explore100.py, explore2_100.py, explore3_100.py, with their .out files;
- `r100.py design` (r100_design.out, .json);
- `r100.py confirm` (r100_confirm.out, .json);
- `r100.py trunc` (r100_trunc.out, .json).

Data: the live panel frozen on 2026-12-16 and the Tadawul library for 2004-12. Growth a year / worst fall (growth per fall),
0.4% round trip, idle money earning nothing, unless a line says otherwise.

## The rule
When the market (the equal-weight average of the liquid stocks' returns) falls at least 1.5% in a day while the weather is calm
or clouds (market momentum above -1.18), buy at the next open the 3 liquid stocks with the biggest one-day fall. Sell them at the
following open.

## Design (2004-12 price only; 2013-19, the panel cut at 2019-12-31)
Size: the largest w with the worst fall no bigger than Swing 3 a day's (20.0% in 2004-12; 4.2% in 2013-19).

| w | 2004-12 | 2013-19 | meets the bound |
|---|---|---|---|
| 2.5% | +1.9% / 4.2% (0.45) | +0.8% / 1.2% (0.71) | yes |
| 5% | +3.7% / 8.3% (0.45) | +1.6% / 2.3% (0.71) | yes |
| **7.5%** | +5.6% / 12.3% (0.46) | +2.5% / 3.5% (0.71) | **yes (chosen)** |
| 10% | +7.4% / 16.1% (0.46) | +3.3% / 4.6% (0.71) | no |

Design requirements at 7.5%, both met:

| | 2004-12 | 2013-19 |
|---|---|---|
| At 0.8% costs | +3.6% / 13.4% | +1.5% / 4.0% |
| Trades a year | 64 (21 shock days a year) | 30 (10 days) |
| Won, average trade | 59%, +1.18% | 58%, +1.09% |
| Beside Swing 3 a day | +7.0% / 20.4% (0.35), against 0.07 alone | +5.0% / 4.2% (1.19), against 0.59 alone |

## Confirm (run once)

| | 2020-26 | 2023-26 |
|---|---|---|
| At 0.4% costs | +0.8% / 3.4% (0.25) | **-0.4% / 3.4% (-0.13)** |
| At 0.8% costs | +0.2% / 4.8% | **-1.0% / 4.8%** |
| Trades | 21 a year, 56% won, +0.53% a trade, worst trade -9.4% | 19 a year, 53% won, -0.31% a trade |
| Worst day of the account | -1.2% | -0.9% |
| Random picks (same days, same hold) | beats 100% of 200 draws (median draw +0.0% a year) | beats 40% |
| Beside Swing 3 a day | +2.1% / 2.5% (0.84), against 0.40 alone | +0.3% / 2.1% (0.13), against 0.41 alone |

| PASS check | result |
|---|---|
| 1. Growth above 0 at 0.4%, 2020-26 and 2023-26 | no (2023-26 -0.4%) |
| 2. Growth above 0 at 0.8%, both periods | no |
| 3. Beats 80% of random draws, 2020-26 | yes (100%) |
| 4. Beside Swing 3 a day, growth per fall at least its own, both periods | no (2023-26 0.13 against 0.41) |
| 5. Truncation test | PASS: same buys, sales and orders, curve gap 0.0, at 2014-12-25, 2016-06-30, 2020-03-26 and 2026-06-25 |

## Reported, not judged

| | 2020-26 | 2023-26 |
|---|---|---|
| One session late | -1.3% / 9.2% | -1.3% / 7.7% |
| Idle money at interest | +3.6% / 1.3% | +3.9% / 1.0% |
| Market fall 1.0% (46 trades a year) | -0.1% / 11.4% | -2.1% / 11.4% |
| Market fall 2.0% (11 a year) | +0.5% / 1.3% | -0.1% / 1.3% |
| Hold 2 sessions | +0.2% / 7.6% | -1.4% / 7.6% |
| 2 stocks | +0.6% / 2.6% | -0.6% / 2.6% |
| 4 stocks | +1.4% / 3.6% | -0.2% / 3.6% |
| Most volatile of the 3%+ fallers | +0.6% / 3.1% | +0.1% / 2.3% |
| Storms included (51 trades a year) | +0.8% / 6.0% | +1.4% / 2.3% |

The account by calendar year:

| | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| The short rule | +2.8 | +3.7 | +4.6 | +4.5 | -1.1 | -0.8 | +4.1 | +1.1 | +2.5 | +0.4 | -0.3 | -0.7 | -1.2 |
| Swing 3 a day | +0.4 | +5.9 | +8.1 | +0.3 | +2.6 | +0.4 | +2.9 | -0.1 | +2.9 | +0.2 | +0.5 | +1.5 | +0.7 |
| Both | +3.3 | +9.9 | +13.1 | +4.9 | +1.5 | -0.4 | +7.2 | +0.9 | +5.4 | +0.7 | +0.2 | +0.8 | -0.5 |

## What it shows
1. **The calm-day shock bounce was real and strong until 2017.** In 2004-12 it averaged +1.18% a trade, and every year from
   2014 to 2017 was positive. It faded from 2018 (-1.1%, -0.8%), came back in 2020-22, and has been flat or negative since 2023.
2. **The fade was visible in the design years** (2018-19), but the plan did not ask for the edge to persist within them. The next
   plan will: each part of the design years must be positive, including the latest.
3. **A possible reason, not tested:** the market changed around 2017-19. Settlement moved to two days after the trade (T+2) in
   2017, and index inclusion brought more foreign institutions in 2018-19. Fewer panic sellers leaves less to buy back from.
4. **Stock choice still mattered in 2020-26** (beat every random draw), but not in 2023-26 (40%).
5. **Speed is the whole trade:** one session late, it lost money in both periods.
