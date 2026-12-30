# Zone to zone (written BEFORE any result, 2026-12-29)
Source: my 5.5-min recording of 2026-12-28 (rough machine translation). Gold 1-minute, 2012 to June 2023. Holdout not used.
**Idea:** price travels from one fresh order block / fair value gap to the next; the rejection is the profit; a small poke is only a sweep.

Zones: QF CORE rules (order blocks, FVGs) on 3m, 5m and 4h candles. A zone exists only after its candle closes, is fresh until first touch, and drops off the map after 14 days.
**Assumption by the AI assistant, not me:** "broken" = a 3-minute candle CLOSES past the far edge. A wick past it is a sweep.

**Test A, the trade.** Enter at the first touch of the near edge, no waiting. Target = nearest fresh opposite zone. Exit at the close that breaks the block, or after 24 h. 1 MGC, $4 round trip.
Second version: target must be at least $100 away. Control: same zones moved by -1, -0.5, +0.5, +1 ATR(15m).
Pass = beats fakes with t > 3 AND makes money after costs, in both 2012-20 and 2021-23.

**Test B, which zone first.** Every hour, take the nearest fresh zone above and below. Fair odds from distance alone: P(up first) = distance down / (up + down).
Five clues, fixed now: last touched zone (bounce away from it), 1-hour move, 24-hour move, nearer 4h zone pulls price, side with more zones within 3 ATR.
Pass = same sign in both periods and t > 3 in both. Also a model with all clues, trained 2012-20, scored 2021-23 against distance alone.
Sessions (Asia 18-03, London 03-08, New York 08-17 NY time) are description only.

# Part 2: inside the 5-minute order block (added 2026-12-29 after Part 1, before any Part 2 result; my instructions)
5m QF CORE order blocks only. First touch of the near edge. Highs and lows, no closes, except: "cancelled" = a 5m candle closes past the far edge (the AI assistant's reading of my "cancel").
Count per first visit: (a) stayed inside then moved 1 ATR(15m) away; (b) wicked out then moved; (c) cancelled.
(d) Cancelled blocks: price returns above the block by 0.5 ATR, then touches it again in a LATER session: does it move 1 ATR away before 1 ATR against?
Swing, my definition on 3m: red candle then green = swing low; green then red = swing high. Count how often one forms at the block before it is cancelled.
Split: blocks with / without a same-direction 3m fair value gap overlapping them, formed while the block formed.
Stop moved: at the far edge, 5m close past it, 0.5 / 1 / 2 ATR past it. Target $100, 24 h, $4 cost. Entry at touch; also entry at the 3m swing with the stop at its low/high.
Control: same blocks moved by -1, -0.5, +0.5, +1 ATR. Pass = beats fakes t > 3 and positive after costs, in both periods.
