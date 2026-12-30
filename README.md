# Strategy Research Lab

Pre-registered backtests of **5,668 trading-rule variants** on 2012–2026 gold futures data. None passed. This repository holds the code and the write-ups; the market data is licensed and is not included.

## How every idea was tested

1. A spec written before any result (`SPEC.md` or a pre-registration file in the study's folder).
2. A chronological split: develop on older data, judge the newer data once.
3. The same rules run on random entries, as a luck check.
4. The idea logged in [IDEA_LEDGER.md](IDEA_LEDGER.md). The bar it must clear rises with the number of ideas tried: 1,000 rules with no edge would still give about 23 with t ≥ 2.
5. Only then a paper-account gate ([studies/paper_account_2026-11-09](studies/paper_account_2026-11-09)).

## Engines

| Engine | Where | What it does |
|---|---|---|
| Fixed-exit search | [studies/fixed_exit_search_2026-11-09](studies/fixed_exit_search_2026-11-09) | Numba engine that tests 1,764 entry strategies with one stop/target in about 22 seconds |
| Structure × exits grid | [studies/structure_exits_2026-11-09](studies/structure_exits_2026-11-09) | 2,880 market-structure entry × stop × exit combinations on 5m to 4h |
| Paper account | [studies/paper_account_2026-11-09](studies/paper_account_2026-11-09) | 1% risk sizing, a daily loss halt, a drawdown freeze and Monte Carlo reshuffles of trade order |
| Order-block / FVG port | [studies/tokyo_obfvg_2026-11-08](studies/tokyo_obfvg_2026-11-08) | `qf_zones.py`, a Python port of a TradingView order-block and fair-value-gap indicator |

## Main results

| Study | Variants | Result |
|---|---|---|
| Market-structure entries × stops × exits | 2,880 | 0 of 10 finalists pass. The target changes the win rate, not the result; 5m fees cost about 0.3R a trade |
| Fixed $250 stop / $100 target × standard entry toolkit | 1,764 | 0 pass. The closest rule lost $890 on unseen weeks |
| 5m spike scalps (targets, stops, holds, sessions) | 672 | 0 of 432 profitable; random entries did as well. No bigger target fixes it |
| $1–3 scalps at levels and times | 168 + grid | 0 positive in both years; a 96% win rate came with a profit factor of 0.6 |
| 100-setup catalog + range breakout | 48 | 0 pass; coin flips before costs |
| The opposite of every losing rule | 78 | 0 pass; fees are paid both ways |
| US stock factors, 1926–2026 | 7 | Only owning the market works; all 6 published factors faded after publication |
| Trend following on 38 futures, 1981–2026 | 2 | Sharpe 0.83 over the full sample, 0.39 after publication: fails narrowly |
| Order blocks: enter before the jump, a sweep first, or a second trade (Dec 2026) | 6 studies | None pays after costs; real blocks do about as well as random entries or shifted levels |
| Audit of a TradingView "institutional" indicator | 2 | Its dashboard claimed profit factor 16.68; as coded, 2 of 3 signals never fire and the rest lose |

Real but too small to trade at one micro contract: the evening reopen drift (+0.42 pt a day), morning momentum into the 13:30 close (t 4.8) and following morning spikes (+$1–2 a trade). Each is about the size of the $3–5 round-trip cost. Every row is in [IDEA_LEDGER.md](IDEA_LEDGER.md), with its folder.

## Layout

- `IDEA_LEDGER.md`: every idea tested, with its folder, variant count and result
- `studies/<name>/`: one folder per study, with its scripts, spec and report
- Scripts point at data paths on the machine they were written on; the data itself is not in this repository

## Research agent (`research_agent/`): a LangGraph team that tests an idea end to end

Every study in this repo followed the same steps by hand: check the ledger, write a spec, code it, test it on
development data, compare with random entries, judge against a bar fixed in advance, and only then, with a
person's approval, open the holdout. The agent team runs those steps as a LangGraph state machine.

```
recall (ledger memory) → spec writer (LLM or offline parser) → guardrail → development test
   → statistician (bootstrap CI, t, Deflated Sharpe vs all prior trials, random-entry placebo) → judge
   → passes?  PAUSE for a named human approval → holdout test → report
   → fails?   report
```

| Part | File | What it does |
|---|---|---|
| Memory | `research_agent/ledger.py` | Reads `IDEA_LEDGER.md`, finds earlier tests of similar ideas, counts every prior trial for the Deflated Sharpe |
| Spec writer | `research_agent/llm.py` | OpenAI or Anthropic turns plain English into a JSON spec; the offline parser does the same without a key |
| Guardrail | `research_agent/spec.py` | Rejects unknown rule types, out-of-range parameters and unrealistic costs, whoever wrote the spec. An idea it cannot express is refused, not guessed |
| Engine | `research_agent/backtest.py` | Signal on bar close, entry next open, ATR stop/target, time exit, costs in R, one position at a time; random-entry placebo with the same exits |
| Statistics | `research_agent/stats.py` | Bootstrap interval, t-statistic, Deflated Sharpe (Bailey & López de Prado) |
| Graph | `research_agent/graph.py` | LangGraph `StateGraph` with a checkpointer and `interrupt_before=["holdout"]` |
| Data vault | `research_agent/data.py` | The holdout cannot be read without a named approval; every attempt is logged |

### First run on gold (MGC 5m resampled to 1h, development data 2023-01 → 2025-06, holdout untouched)
| Idea | Trades | Mean R after costs | 95 % CI | Beats random entries | Verdict |
|---|---|---|---|---|---|
| 20-bar breakout, stop 1.5 ATR, target 3 ATR | 696 | −0.106 | [−0.204, −0.011] | 15 % | FAILS |
| Fade the 20-bar 2-SD Bollinger band | 767 | −0.094 | [−0.189, −0.000] | 20 % | FAILS |
| Moving-average cross 10 / 50 | 334 | −0.038 | [−0.172, +0.102] | 76 % | FAILS |
| Follow the 6-bar move at the 13:00 open | 564 | −0.073 | [−0.178, +0.036] | 55 % | FAILS |
| "Spike scalp with a 2 ATR target" | — | — | — | — | REFUSED: not expressible in the supported rule types |

Same conclusion as the hand-run studies above, reached in seconds, with the holdout still sealed. The pipeline tests
(15) include a planted-edge market where only the breakout has an edge: the agent passes it, pauses, and opens
the holdout only after a name is given; on pure random walks it fails every time.

```bash
pip install -r requirements-agent.txt
python -m research_agent.cli --data mgc5m.csv "20-bar breakout, stop 1.5 ATR target 3 ATR"
python -m research_agent.cli --data mgc5m.csv --backend anthropic "your idea in plain English"   # needs a key
pytest -q
```
### Multi-agent team with tool calling (`research_agent/team.py`, `tools.py`)
The pipeline above is fixed: the code decides each step. The team version lets LLMs decide:

```
supervisor ──route()──▶ researcher (LLM + tools: search_ledger, run_backtest; ReAct loop)
     ▲                       │
     └──────────── critic (LLM, no tools: attacks the conclusion, PASS / FAIL) ──▶ FINISH
```
- **Tool calling:** the researcher model chooses which tool to call and with what arguments; LangGraph's `ToolNode` runs it.
- **Guardrails by capability:** there is *no* holdout tool, so no prompt can make an agent open sealed data; every
  spec the model writes still goes through the same validator ("REJECTED BY GUARDRAIL" comes back as the tool result).
- **Limits:** a cap on supervisor rounds and on tool calls stops runaway loops.
- **Tests (6) use a scripted chat model**, so routing, tool calls, the guardrail and both limits are tested without
  an API key. A real run needs `--backend openai|anthropic --team` and a key; **it has not been run with a real model yet.**

Price data is not included (vendor licence).

## About

Built by Jitheandra Subramaniam with AI coding agents (Claude Code), directed and reviewed by me. Part of my portfolio: [github.com/Jitheandra98](https://github.com/Jitheandra98).

---
© 2026 Jitheandra Subramaniam. All rights reserved. This code is shared for viewing; no license to copy, modify or redistribute it is granted.
