# Can we get in at the order block BEFORE the jump? (my idea, 2026-12-28)

Written before any result was seen.

**Idea:** the breakout test cheated by using candles just before a jump. Can we use those candles honestly: enter at the
order block before the jump, using only what is known at that moment?

**Data:** gold 5m, 2012 to Sept 2026. Order blocks from my QF CORE v1.0 (Python port, `qf_zones.py`).
All these years have been read by earlier studies, so a pass here is a lead, not proof.

**Trade (same for every version):** limit order at the near edge of the block at its first touch, in the block's
direction. Stop 1 ATR, target 2 ATR (ATR of the bar before the touch). Out after 24 bars (2 h) or at the session end.
If stop and target are both possible in one bar, count the stop. In the entry bar only the stop can be hit.
Cost 0.35 points per round trip. One trade per bar and side. Results in R (1 R = the 1 ATR risk).

**Jump** = the target is hit before the stop.

**Versions**
1. CHEAT: only touches that did jump. Needs the future. Shown to explain the leak.
2. HONEST: every touch.
3. RANDOM: same year, time slot, direction and order depth, at bars picked at random with no order block.
4. FILTER: a model guesses which touches will jump, from facts known at the close of the bar before the touch. Trained on
   2012-2019; the cut-off is the top 20% of scores in 2020-2022; judged once on 2023-2026.

**Pass:** the FILTER earns more than 0 R after costs on 2023-2026 with day-clustered t >= 2, and beats RANDOM.
Anything else is a fail. Variants counted in the ledger: 2 (HONEST, FILTER).
