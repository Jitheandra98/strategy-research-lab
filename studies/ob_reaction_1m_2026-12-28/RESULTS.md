# Results: the minutes after an order block touch (2026-12-28)
Plan: SPEC.md (written first). Code: run.py. Output: results.txt. Gold 2012 to June 2023; later data not read.
Win = 1 ATR (about $14 to $20 on 1 MGC) our way before 1 ATR against. 50 % is a coin flip.

| Entry | 2012-20 win | 2021-23 win |
|---|---|---|
| Random time | 49.5 % | 49.1 % |
| At the touch | 50.4 % | 51.0 % |
| After 5 min, price on our side | 49.7 % | 50.4 % |
| After a sweep of the 4 h low/high and a 1m close back | 50.9 % | 54.2 % (679 trades, t 2.2) |
| Half-way dip after a 1 ATR move | 48.5 % | 48.0 % |

- Waiting 5 minutes gives up 0.29 ATR (median); in 7 % of touches the full 1 ATR move was over within 5 minutes.
- Arrival speed and earlier wick matches did not separate holds from breaks consistently.
- New York went outside the Asia zone on 95.7 % of 2,857 days. Another day's zone, scaled, gave 95.7 % too.
  When NY opened inside and broke out, the session ended beyond the level 47.9 % of the time (1,458 days).
- Every entry loses $1.6 to $4.8 a trade after a $4 cost with this small target.
- The sweep is a clue only: about 10 comparisons were made and 2012-20 was weak. Not tested: a $100 target, live order flow.

Correction (same day): check F matched buys with earlier lows. I meant old highs that become lows; see ../high_becomes_low_2026-12-28.
