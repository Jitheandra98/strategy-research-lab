# Sweep the old highs first (written before testing, 2026-12-29)
My idea, from block 32 of the picking game: the sell block was right, but old highs sat above it. Price swept those highs first, stopped the trade, then fell. So look left before entering, wait for the sweep, then sell. Mirror for buys.
Blocks: 5m QF CORE order blocks, first touch, at least $5 tall. 2012-20 and 2021-Jun 2023.
**Old high (the AI assistant's reading of "the highs on the left"):** a 3m wick high, higher than the 10 candles on each side, made in the last 24 h, not passed since, sitting beyond the block's far edge and within 2 ATR(15m) of the near edge. Nearest one is used.
Entries, $100 target, 24 h, $4 cost, 1 MGC:
1. touch, stop 0.5 ATR past the block (the score's rule); 2. touch, stop 0.25 ATR past the old high; 3. wait: old high swept by a wick, then a 3m candle closes back below it, sell next minute, stop at the sweep's extreme; 4. sell right at the old high, stop 1 ATR past it.
Controls: same block moved -1/-0.5/+0.5/+1 ATR (does the block matter?); for 3 and 4 also the old high moved +/-0.3 ATR (does the high matter?).
Pass = positive after costs in both periods and better than controls, t > 3.
What cancels a block: outcome = 1 ATR our way before 1 ATR against, from the touch (coin = 50%). Seven things known at the touch: old high waiting beyond, a high already swept in the last hour, speed into the block, block age, block height, 24h direction, session. Must hold in both periods.
my 25 takes are shown too, but the idea came from them, so they prove nothing.
