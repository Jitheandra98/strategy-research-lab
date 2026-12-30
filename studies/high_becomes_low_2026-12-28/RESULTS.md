# Results: old high becomes the new low (2026-12-28)
Plan: SPEC.md (first test written before running; second look added after). Code: export.py, run.py, run2.py. Output: results.txt.
Gold 2012 to June 2023, first return to the exact wick high (buys) or low (sells), against the same level moved by 0.5 to 1 ATR.

| | Old high/low | Fake nearby level |
|---|---|---|
| Win, 1 ATR each way, 2012-20 | 49.2 % (135,342) | 48.3 to 49.3 % |
| Win, 1 ATR each way, 2021-23 | 49.6 % (35,400) | 48.1 to 49.1 % |
| Exact turn (within 0.1 ATR), 2012-20 / 2021-23 | 8.8 % / 8.9 % | about 8.5 % / 8.6 % |

- Real minus fake is not significant for the 1 ATR result (t 0.5, 0.7) or exact turns (t 1.0, 0.3). A random walk would turn exactly about 9 %.
- $100 target / $100 stop: about 50 % wins, -$4.31 and -$4.11 a trade after a $4 cost.
- Runs of 3 ATR or more: t 0.2 and 1.8. Same in the Asia evening: t 1.2 and -0.9. No consistent gain.
- The single-line t-values in results.txt weight days equally and are not reliable alone; use the real-minus-fake lines.
- Not tested: the gap being filled first, the trader's choice of which high matters, order flow.
- Correction: the wick check in ob_reaction_1m_2026-12-28 compared buys with earlier LOWS, not old highs. That was my misreading.

## Third look: where does the pullback turn? (where.py, where_results.txt)
Runs of 3+ ATR past an old high/low, pullback of 1+ ATR: 18,306 (2012-20) and 4,891 (2021-23). Within 24 h:
70 / 71 % turned before the old high and made a new top; 1.4 / 1.6 % turned at it (within 0.1 ATR); 14 / 15 % went past it and then made a new top;
15 / 13 % made no new top. Of those that made a new top, the middle half turned 35-80 % of the way back (median 49 / 48 %).
50 %, 61.8 %, 78.6 % and the old high were no more common than nearby depths; 38.2 % was slightly more common, which may come from the
1 ATR / 3 ATR selection. Real-time caveat: the turn is only known after the new top.
