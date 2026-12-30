# Zone to zone, and inside the 5-minute order block (2026-12-29)
Gold 2012 to June 2023, holdout not used. Rules in SPEC.md, raw output in results.txt, inside_results.txt, check_results.txt.
**Verdict: FAIL as a trade.** Real zones behave almost like the same zones shifted to nearby prices; every version loses after the $4 cost.

## Part 1: zone to zone
- 314,634 first touches of 3m/5m/4h zones. Reached the next zone about 30%. After costs -$4.52 (2012-20), -$4.46 (2021-23) a trade. Real minus fake t -0.5 / -0.7.
- Target at least $100: -$4.77 / -$4.55.
- Which zone first: nearer zone first 71.7% / 71.6%; distance alone predicts 72.3% / 72.2%. None of 5 clues passed. Model with all clues: 71.58% vs 71.57% for distance alone.

## Part 2: inside the 5m order block (32,020 first touches)
| | 2012-20 real / fake | 2021-23 real / fake |
|---|---|---|
| stayed inside, then moved 1 ATR | 36.5 / 35.1% | 36.5 / 34.9% |
| wicked out, then moved | 11.2 / 12.8% | 10.7 / 11.5% |
| cancelled (5m close past) | 51.5 / 51.6% | 52.2 / 53.1% |
| cancelled, touched in a later session, moved our way | 48.0 / 47.4% | 48.2 / 49.1% |
| 3m swing (my rule) at the block | 71.2 / 67.8% (t 6.0) | 71.4 / 68.3% (t 3.2) |
- The swing difference is the only one with t > 3 in both periods. It does not pay: 3m swing entry -$3.40 / -$4.57.
- Six stop/entry versions, with and without a 3m gap: all negative in both periods.

## Checks
400 trades (part 1) and 300 blocks (part 2) re-walked with separate code: 0 mismatches. Bigger zones (unplanned look): still negative.

## Limits
"Cancelled" = 5m close past the far edge is the AI assistant's reading. Every zone is taken; I pick. Sample is first touches; sessions, news and real volume are not used as filters.
