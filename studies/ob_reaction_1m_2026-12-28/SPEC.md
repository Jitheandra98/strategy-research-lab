# What happens in the minutes after an order block is touched? (my idea, 2026-12-28)
Written before running. Gold 15m order blocks (engine rules 7 buy + 7 sell, first touch), 1-minute prices, 2012 to June 2023 only.
Split: 2012-2020 and 2021-June 2023. Outcome: 1 ATR(15m) up before 1 ATR down, 24 h limit; $4 cost a trade (1 MGC). One look, no tuning.
A touch: enter at the block edge the minute it is touched.
B wait 5 min, reaction: enter at minute 5 only if price is on our side of the edge. B-: the same when price is against us.
C sweep: within 30 min of the touch price takes the previous 4 h low (high for sells) and a 1m candle closes back inside within 15 min; enter next minute.
D pullback: price moves 1 ATR our way within 4 h, then buy the half-way dip.
E fast arrival: touches split by the size of the last 15 minutes' move into the block (slow / middle / fast; cut-offs from 2012-2020).
F wicks: touches with 2+ earlier 15m wick lows (highs for sells) within 0.1 ATR of the edge, previous 2 days, versus none.
R random: 20 random-day same-clock-time entries per touch (engine twins).
G Asia zone (18:00-03:00 NY): how often does New York (08:00-16:00) go outside it; how often had London already done so;
  after New York's first break, does price end the session further on or back? Baseline: another day's Asia zone, scaled by daily range.
Many comparisons (about 10), so one good number is a clue, not proof.
