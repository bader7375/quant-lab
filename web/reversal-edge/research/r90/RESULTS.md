# Round 90 results: better use of Strategy A's daily cap

The plan (PREREG.md) was written on 2026-12-04 before any result. Script: r90.py (log r90.out, numbers in r90_results.json), on round 88/89's
engine (frozen snapshot to the Thu 03 Dec 2026 close). The new planner reproduces A exactly (0 of 528 rows differ). Nothing live changed.

## Verdict: none of the four passes. Strategy A keeps "at most 2 new buys a day, most volatile first, skipped signals are dropped".
How often the cap matters: of A's 528 candidate signals (2013-26), 118 were bought, 247 were skipped by the cap, 163 found no free slot.

## Results (2.5% positions; growth a year / worst drawdown / trades; "scaled A" = A with smaller or bigger positions at the same drawdown)
| candidate | 2013-19 | 2020-26 | 2004-12 (simplified rule) |
|---|---|---|---|
| **A (live)** | **+3.26% / 6.0% / 58** | **+4.54% / 3.7% / 60** | **+4.55% / 14.3% / 107** |
| C1 weekly signals first | +3.20% / 6.0% / 58 (scaled A +3.26%) | +4.59% / 3.7% / 60 (+4.54%) | +4.57% / 14.3% (+4.55%) |
| C2 up to 4 buys on a sell-off's first day | +3.33% / 6.0% / 60 (+3.26%) | +4.60% / 4.1% / 67 (+4.71%) | +4.73% / 14.3% (+4.55%) |
| C3 skipped signals wait up to 5 sessions | +3.20% / 6.1% / 66 (+3.30%) | +4.45% / 5.4% / 75 (+5.26%) | +3.95% / 18.3% (+5.24%) |
| C4 skipped stocks are not blocked | +3.50% / 5.9% / 62 (+3.20%) | +4.52% / 3.8% / 60 (+4.58%) | +4.30% / 16.0% (+4.85%) |

## The four checks (all must hold)
| candidate | beats A and scaled A, both periods | neighbours | noise (share of 100 replays beating scaled A) | 2004-12 | passes |
|---|---|---|---|---|---|
| C1 | 2013-19 no, 2020-26 yes | 1 a day: no in 2020-26; 3 a day: no in 2013-19 | 3% / 100% | yes | **no** |
| C2 | 2013-19 yes, 2020-26 no | first day 3: no in 2020-26; 5: no in both | 58% / 0% | yes | **no** |
| C3 | no, no | carry 3 and 10: no in both | 17% / 0% | no | **no** |
| C4 | 2013-19 yes, 2020-26 no | 1 a day: no in 2020-26; 3 a day: yes | 100% / 51% | no | **no** |
Neighbours with 1 or 3 buys a day were judged against A with that cap.

## What we learned
- Weekly-first changes only 4 buys out of 118 (8 rows): the order inside a day hardly matters.
- A bigger first day (C2) helps 2013-19 and 2004-12 but adds risk in 2020-26 (drawdown 4.1% vs 3.7%) without the growth to pay for it.
- Late buys are not reliable: C3's 55 buys made 1-4 sessions after the signal averaged +13.5% in 2013-19 but +2.5% in 2020-26 (45% winners).
  If a buy is missed at the next open, the tested rule says skip it.
- Re-buying a skipped stock on a later touch (C4) earned +21.4% a trade on 13 trades in 2013-19, but only 4 trades (+3.7%) in 2020-26,
  and 2004-12 is worse for its risk (+4.30% / 16.0% vs scaled A +4.85%).
