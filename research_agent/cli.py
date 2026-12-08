"""python -m research_agent.cli --data mgc5m.csv "20-bar breakout, stop 1.5 ATR target 3 ATR" """
from __future__ import annotations

import argparse
import uuid

import pandas as pd

from . import graph as G
from . import ledger
from .data import DataVault, load_csv


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("ideas", nargs="+")
    ap.add_argument("--data", required=True, help="CSV with timestamp,open,high,low,close")
    ap.add_argument("--timeframe", default="1h")
    ap.add_argument("--cutoff", default="2025-07-01")
    ap.add_argument("--ledger", default="IDEA_LEDGER.md")
    ap.add_argument("--backend", default="offline", choices=["offline", "openai", "anthropic"])
    ap.add_argument("--team", action="store_true", help="multi-agent team with tool calling (needs an LLM backend)")
    a = ap.parse_args()

    vault = DataVault(load_csv(a.data, a.timeframe), pd.Timestamp(a.cutoff))
    if a.team:
        if a.backend == "offline":
            raise SystemExit("--team needs --backend openai or anthropic (the agents must be real LLMs)")
        from .team import make_chat, make_team, run_team

        team = make_team(make_chat(a.backend), make_chat(a.backend), make_chat(a.backend), vault, ledger.load(a.ledger))
        for idea in a.ideas:
            for m in run_team(team, idea):
                print(f"--- {getattr(m, 'name', None) or m.type}: {str(m.content)[:600]}")
        return
    g = G.make_graph(vault, ledger.load(a.ledger))
    for idea in a.ideas:
        st = G.run_idea(g, idea, str(uuid.uuid4()), a.backend)
        if st.next == ("holdout",):
            name = input(f"\n'{idea}' passed development. Type your name to open the holdout (blank = no): ").strip()
            st = G.approve_and_resume(g, st.config["configurable"]["thread_id"], name) if name else st
        print("\n" + (st.values.get("report") or "Stopped before the holdout; no report written."))


if __name__ == "__main__":
    main()
