"""Tools the LLM agents can call. Note what is NOT here: there is no tool that reads the holdout.
An agent cannot open sealed data, however it is prompted, because the capability does not exist."""
from __future__ import annotations

import json

from langchain_core.tools import tool

from . import backtest, ledger, stats
from .spec import SpecError, validate


def make_tools(vault, ledger_entries):
    @tool
    def search_ledger(query: str) -> str:
        """Find earlier tests of similar ideas in the idea ledger. Use before testing anything new."""
        hits = ledger.similar(query, ledger_entries, threshold=0.15)
        if not hits:
            return "No similar idea in the ledger."
        return json.dumps([{"date": e.date, "idea": e.idea, "result": e.result, "similarity": s} for s, e in hits])

    @tool
    def run_backtest(family: str, params: dict, direction: str = "both", stop_atr: float = 1.5,
                     target_atr: float = 3.0, max_hold: int = 24) -> str:
        """Backtest a rule on DEVELOPMENT data only, after costs, with a random-entry placebo and Deflated Sharpe.
        family is one of breakout, mean_reversion, ma_cross, session_drive."""
        try:
            sp = validate({"family": family, "params": params, "direction": direction, "stop_atr": stop_atr,
                           "target_atr": target_atr, "max_hold": max_hold})
        except SpecError as e:
            return f"REJECTED BY GUARDRAIL: {e}"
        df = vault.dev()
        r = backtest.run(sp, df)
        if len(r) < 3:
            return json.dumps({"trades": int(len(r)), "note": "too few trades"})
        pl = backtest.placebo(sp, df, len(r), reps=100)
        return json.dumps({"trades": int(len(r)), "mean_r": round(float(r.mean()), 4),
                           "ci95": [round(x, 4) for x in stats.bootstrap_ci(r)], "t": round(stats.t_stat(r), 2),
                           "deflated_sharpe": round(stats.deflated_sharpe(r, ledger.trial_count(ledger_entries) + 1), 3),
                           "beats_random_entries": round(float((pl < r.mean()).mean()), 2)})

    return [search_ledger, run_backtest]
