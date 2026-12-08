"""The agent team as a LangGraph state machine.

recall (memory) → spec writer → guardrail → development test → statistician → judge
   → if it passes: STOP for human approval → holdout test → report
   → otherwise: report
The holdout can only be read after a person's name is written into the state; the graph pauses there.
"""
from __future__ import annotations

from typing import Any, TypedDict

import numpy as np
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph

from . import backtest, ledger, llm, stats
from .data import DataVault
from .spec import SpecError, validate

BAR = {"min_trades": 60, "ci_low_above": 0.0, "dsr": 0.95, "placebo_pct": 0.95}  # fixed before any test


class S(TypedDict, total=False):
    idea: str
    backend: str
    similar: list
    trials: int
    raw_spec: dict
    spec: dict
    error: str
    dev: dict
    verdict: dict
    approved_by: str
    holdout: dict
    report: str


def make_graph(vault: DataVault, ledger_entries: list, checkpointer=None):
    def recall(s: S) -> S:
        sim = ledger.similar(s["idea"], ledger_entries)
        return {"similar": [{"score": sc, "date": e.date, "idea": e.idea, "result": e.result} for sc, e in sim],
                "trials": ledger.trial_count(ledger_entries)}

    def write_spec(s: S) -> S:
        return {"raw_spec": llm.write_spec(s["idea"], s.get("backend", "offline"))}

    def guardrail(s: S) -> S:
        try:
            return {"spec": validate(s["raw_spec"]).to_dict()}
        except SpecError as e:
            return {"error": str(e)}

    def dev_test(s: S) -> S:
        sp = validate(s["spec"])
        df = vault.dev()
        r = backtest.run(sp, df)
        if len(r) < 3:
            return {"dev": {"n": int(len(r)), "mean_r": 0.0, "ci": [0.0, 0.0], "t": 0.0, "dsr": 0.0,
                            "placebo_pct": 0.0, "trials": s.get("trials", 1)}}
        pl = backtest.placebo(sp, df, len(r), reps=200)
        return {"dev": {"n": int(len(r)), "mean_r": float(r.mean()), "ci": list(stats.bootstrap_ci(r)),
                        "t": stats.t_stat(r), "dsr": stats.deflated_sharpe(r, s.get("trials", 1) + 1),
                        "placebo_pct": float((pl < r.mean()).mean()), "trials": s.get("trials", 1)}}

    def judge(s: S) -> S:
        d, why = s["dev"], []
        if d["n"] < BAR["min_trades"]:
            why.append(f"only {d['n']} trades (< {BAR['min_trades']})")
        if d["ci"][0] <= BAR["ci_low_above"]:
            why.append("95% interval includes zero or less")
        if d["dsr"] < BAR["dsr"]:
            why.append(f"Deflated Sharpe {d['dsr']:.2f} < {BAR['dsr']}")
        if d["placebo_pct"] < BAR["placebo_pct"]:
            why.append(f"beats only {d['placebo_pct']:.0%} of random entries")
        return {"verdict": {"status": "PASSES DEVELOPMENT" if not why else "FAILS", "reasons": why or ["all bars cleared"]}}

    def holdout(s: S) -> S:
        sp = validate(s["spec"])
        df = vault.holdout(s.get("approved_by"), reason=s["idea"])
        r = backtest.run(sp, df)
        ci = list(stats.bootstrap_ci(r)) if len(r) > 2 else [0.0, 0.0]
        return {"holdout": {"n": int(len(r)), "mean_r": float(r.mean()) if len(r) else 0.0, "ci": ci,
                            "status": "CONFIRMED" if len(r) >= 30 and ci[0] > 0 else "NOT CONFIRMED"}}

    def report(s: S) -> S:
        return {"report": llm.write_report(dict(s), s.get("backend", "offline"))}

    g = StateGraph(S)
    for name, fn in [("recall", recall), ("write_spec", write_spec), ("guardrail", guardrail),
                     ("dev_test", dev_test), ("judge", judge), ("holdout", holdout), ("report", report)]:
        g.add_node(name, fn)
    g.set_entry_point("recall")
    g.add_edge("recall", "write_spec")
    g.add_edge("write_spec", "guardrail")
    g.add_conditional_edges("guardrail", lambda s: "report" if s.get("error") else "dev_test")
    g.add_edge("dev_test", "judge")
    g.add_conditional_edges("judge", lambda s: "holdout" if s["verdict"]["status"] == "PASSES DEVELOPMENT" else "report")
    g.add_edge("holdout", "report")
    g.add_edge("report", END)
    return g.compile(checkpointer=checkpointer or MemorySaver(), interrupt_before=["holdout"])


def run_idea(graph, idea: str, thread: str, backend: str = "offline") -> dict[str, Any]:
    cfg = {"configurable": {"thread_id": thread}}
    graph.invoke({"idea": idea, "backend": backend}, cfg)
    return graph.get_state(cfg)


def approve_and_resume(graph, thread: str, approved_by: str) -> dict[str, Any]:
    cfg = {"configurable": {"thread_id": thread}}
    graph.update_state(cfg, {"approved_by": approved_by})
    graph.invoke(None, cfg)
    return graph.get_state(cfg)
