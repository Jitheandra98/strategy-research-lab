# Sweep the old highs first (2026-12-29)
My idea from block 32. Rules in SPEC.md; raw output in results.txt and check_results.txt. Gold 5m order blocks at least $5 tall; those with an old high (sell) or low (buy) waiting beyond them.
| Entry, $100 target, after $4 cost | 2012-20 | 2021-Jun 2023 |
|---|---|---|
| Touch, stop just past the block | -$4.00 | -$4.18 |
| Touch, stop past the old high | -$3.81 | -$4.42 |
| Wait for the sweep, then enter | -$2.61 | -$4.11 |
| Enter at the old high itself | -$5.11 | -$6.85 |
**Verdict: FAIL as a rule on every block.** Shifted blocks and shifted highs give nearly the same results.
Losing touches where the sweep entry then won: 14% / 13%.
What cancels a block: none of the seven things known at the touch held in both periods.
My 16 takes with an old high waiting: touch +$59, stop past the high +$190, wait for the sweep +$165 (12 trades). Block 32 goes from -$29 to +$96, block 36 from -$23 to +$96; blocks 20, 23 and 39 win at the touch but are missed by waiting. Too few to prove anything, and the idea came from these blocks.
"Old high" is the AI assistant's reading: higher than 10 three-minute candles each side, last 24 h, within 2 ATR.
