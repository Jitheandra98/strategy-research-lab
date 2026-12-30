# Result: we can't pick the jumps early enough to pay the costs (2026-12-28)

Rules: SPEC.md (written first). Numbers: results.txt. Later checks: check.txt.

| 2023-2026 | Trades | Jumped | Before costs | After costs |
|---|---|---|---|---|
| CHEAT: only blocks that jumped | 2,477 | 100% | +2.00R | +1.77R |
| HONEST: every order block | 7,887 | 31.4% | 0.00R | -0.23R |
| RANDOM: no order block | 7,819 | 30.8% | -0.02R | -0.24R |
| FILTER: model picks | 1,713 | 33.7% | +0.04R | -0.17R (t -4.9) |

**FAIL** against the bar in SPEC.md. The first touch of an order block does about as well as a random entry.

- The model has a little skill (0.525, day-resampled range 0.511-0.538; 0.50 is a coin flip). Volatility and time of
  day alone give 0.531, so it mostly knows WHEN gold is busy, not which block will jump.
- 2025-2026 filter picks: +0.11R before costs (t 2.2), 0.00R after. This was seen after the test, on part of the judged
  period, so it is a question for new data, not a finding.
- Checks: future added -> 1.000; shuffled answers -> 0.501; 300 outcomes re-counted another way, 0 mismatches.
- Limits: 5m bars, one stop and target, a cost of 0.35 points, data already read by earlier studies.
- One check was dropped: taking the opposite trade at the same price. Its fill was not realistic in 5m bars.
