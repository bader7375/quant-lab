# Round 78 results: five new rules for the Saudi Z score plan

The plan (PREREG.md) was written on 2026-12-04 before any result. Scripts: eng.py (a generic engine; it reproduces the plan book's
trades and account exactly), r78.py (log r78.out, numbers in r78_results.json). Era 1 (2004-12) comes from the terminal's built-in
Tadawul library (see DATA.md). Nothing live changed in this round.

## Verdict
- **No candidate passes.** Every candidate fails at least two of the four checks fixed in advance.
- Holding longer (C4, 60 sessions) and selling when the market recovers (C1) looked better in 2013-26 but collapsed in 2004-12
  (+0.5% a year instead of +5.6%). In the 2006 crash and in 2008 the rebounds failed, and a longer hold gave the gains back.
  The 40-session hold is the robust choice.
- The pre-turn cap (C2) gave a smaller drawdown in both modern periods but lost growth in 2004-12 and its neighbour (cap 4) lost
  growth in 2020-26.
- Bigger positions in deep sell-offs (C3) add growth but also drawdown (2013-19 8.4% vs 6.6%; 2004-12 21.7% vs 19.1%).
- Two tranches (C5) lower the drawdown but also the growth (2020-26 +4.75% vs +5.22%).

## Results (yearly growth / worst drawdown; 5 slots, most volatile first, costs, T-bill on idle money)
| rule | 2013-19 (full rule) | 2020-26 (full rule) | 2004-12 (simplified rule) |
|---|---|---|---|
| **live** | **+3.10% / 6.6%** | **+5.22% / 4.9%** | **+5.62% / 19.1%** |
| C1 sell when market momentum is back at 0 (from session 10, at most 60) | +3.56% / 5.6% | +5.48% / 4.9% | +0.52% / 18.5% |
| C2 at most 3 positions bought before the market turn | +3.74% / 5.7% | +5.26% / 3.8% | +5.35% / 19.1% |
| C3 7.5% positions when market momentum is -2.53 or lower | +3.37% / 8.4% | +5.89% / 4.9% | +7.61% / 21.7% |
| C4 hold 60 sessions | +4.47% / 5.9% | +5.62% / 4.9% | +0.52% / 18.5% |
| C5 2.5% now + 2.5% five sessions later | +3.22% / 5.0% | +4.75% / 4.0% | +5.25% / 15.9% |

Simplified rule = the live rule without the parts that need the ML models (no ML rank, market model or loss filter), so that 2004-12
can be run. Neighbours (in r78.out): C1 at momentum -0.5 / +0.5, C2 caps 2 / 4, C3 lines -2.0 / -3.0, C4 holds 50 / 70, C5 gaps 3 / 10.

## The four checks
| rule | 1. better in both periods | 2. neighbours as good | 3. noise (70% of 100 paired replays) | 4. 2004-12 | passes |
|---|---|---|---|---|---|
| C1 | yes | no (momentum -0.5: 2020-26 +5.21%) | yes (100% / 94%) | no | no |
| C2 | yes | no (cap 4: 2020-26 +5.16%) | yes (100% / 98%) | no | no |
| C3 | no (2013-19 drawdown 8.4%) | yes | yes | no | no |
| C4 | yes | no (hold 50: 2020-26 +5.06%) | yes (100% / 92%) | no | no |
| C5 | no | no | no (0% in 2020-26) | no | no |

## Notes
- The same simplified rule on 2013-26 links the eras: live +0.47% / 12.6% (2013-19) and +4.28% / 4.9% (2020-26). The ML parts of
  the live rule are what make 2013-19 work.
- Reference only (the user declined pacing on 15 Nov): at least 3 sessions between two new buys gave +4.40% / 3.8% and
  +4.58% / 3.5%, but +2.87% / 17.5% in 2004-12.
