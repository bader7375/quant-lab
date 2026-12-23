# Round 89 results: how fragile is Strategy A?

The plan (PREREG.md) was written on 2026-12-04 before any result. Script: r89.py (log r89.out, numbers in r89_results.json), on round 88's
engine (frozen snapshot to the Thu 03 Dec 2026 close; A at 2.5% reproduces the live record). Nothing live changed.

## Verdict
- **Strategy A stays as it is: no other value passes.** Most surfaces are smooth; growth moves with exposure (more slots or a looser
  daily cap = more growth and more drawdown).
- Near-misses (better than A in both modern periods, but the plateau or 2004-12 check fails):
  - lines at the 2.75% quantile (-2.31 / -1.91): better in all three periods (+3.71% / 5.7%, +4.88% / 3.1%, 2004-12 +5.11% / 12.9%),
    but the next value (2.5%) is 0.06 points below A in 2020-26 - inside the noise band;
  - momentum gate -1.4: better in both modern periods with its neighbour too, but 2004-12 drops to +3.59% (A +4.55%);
  - ML bar 40%: better in both, but its neighbour (45%) is worse in 2020-26.
- Data revisions move A's yearly growth by about +-0.2 points (90% band 3.10-3.56% and 4.33-4.69%).
- 9 of A's 118 trades sat within 3 points of the ML bar or 0.25 points of the market-model bar; they averaged +7.9% (the rest +9.9%).

## Surfaces (growth a year / worst drawdown / trades; 2.5% per position)
| setting | 2013-19 | 2020-26 | 2004-12 (simplified) |
|---|---|---|---|
| **A (10 slots, 2 a day, 3% lines, hold 40, ML 50%, momentum -1.18)** | **+3.26% / 6.0% / 58** | **+4.54% / 3.7% / 60** | **+4.55% / 14.3% / 107** |
| 8 / 12 slots | +2.63% / 4.8% ; +4.00% / 7.0% | +4.48% / 3.1% ; +4.78% / 3.9% | +3.80% / 12.4% ; +4.52% / 16.2% |
| 1 / 3 buys a day | +2.85% / 5.2% ; +3.46% / 5.9% | +4.27% / 2.6% ; +4.66% / 4.2% | +3.16% / 15.0% ; +4.34% / 14.3% |
| no daily cap | +3.03% / 6.0% | +4.96% / 4.8% | +4.21% / 19.1% |
| lines 2.5% / 2.75% quantile | +4.17% / 5.7% ; +3.71% / 5.7% | +4.48% / 3.7% ; +4.88% / 3.1% | +3.53% / 15.3% ; +5.11% / 12.9% |
| lines 3.5% / 4% quantile | +3.79% / 6.0% ; +3.37% / 5.1% | +4.39% / 3.3% ; +4.59% / 4.0% | +3.06% / 14.1% ; +4.03% / 17.8% |
| hold 35 / 45 | +3.13% / 6.0% ; +3.53% / 6.0% | +4.56% / 3.7% ; +4.17% / 4.4% | +4.48% / 13.5% ; +1.89% / 14.4% |
| ML bar 45% / 55% | +3.58% / 5.7% ; +3.26% / 6.0% | +4.37% / 3.7% ; +4.60% / 3.8% | |
| market model -0.25% / +0.25% | +2.96% / 6.0% ; +3.26% / 6.0% | +4.63% / 3.7% ; +4.49% / 3.7% | |
| momentum -1.0 / -1.4 | +3.26% / 6.0% ; +3.51% / 6.0% | +4.23% / 4.3% ; +4.94% / 2.9% | +4.48% / 15.8% ; +3.59% / 13.5% |
All values in r89.out.
