# My exits and the second trade (2026-12-29)
Rules in SPEC.md; raw output in results.txt and second_results.txt. Gold 5m order blocks, 1 MGC, $4 cost, 24 h limit.
**Wider stop:** at the touch, wins rise from about 19-20% (stop just past the block, blocks with an old high waiting) to 53.0 / 56.8% with $250 stop and $100 target. Break-even at full target/stop is 72.6%. Net -$5.57 (2012-20), -$5.86 (2021-23); random entries -$5.09 / -$4.61.
All four exits ($100 or $250 stop, $70 or $100 target) lose at the touch, after the old-high sweep, and after the block sweep, in both periods.
**Second trade (block 32):** the rule finds it: lows 1778.7 and 1778.8, sell 1778.76 at 10:54, low after 1760.4.
| $250 stop, $100 target | 2012-20 | 2021-Jun 2023 |
|---|---|---|
| Nearest broken low | -$6.71 (6,586) | +$3.74 (2,192) |
| Two lows together | -$4.92 (1,164) | -$4.03 (349) |
FAIL: positive in one period only, and a level moved nearby does about as well (z 0.7).
My round 1 with $250/$100 at the touch: takes +$12 (14 of 25 won), skips +$372 (9 of 15). Second trade on the same blocks: takes +$484 (7 of 9 won), skips +$454 (7 of 9); 18 trades from the period that did well overall, not proof.
First D rule was a misreading (it fired before the sweep); kept in results.txt. 200 random second trades re-walked with separate code: 0 mismatches.
Not tested: my daily money plan (bank a profit, then risk only that) and entering on any candle by eye.
