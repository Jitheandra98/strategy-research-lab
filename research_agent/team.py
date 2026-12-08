"""A multi-agent team with real tool calling (LangGraph).

    supervisor ──route──▶ researcher (LLM + tools: search_ledger, run_backtest, in a ReAct loop)
        ▲                   │
        └───────────────────┘
        └──route──▶ critic (LLM, no tools: attacks the researcher's conclusion)
        └──route──▶ FINISH

The supervisor decides who acts next by calling a `route` tool. Every agent's message goes into one shared
history. Hard limits stop runaway loops: at most `max_rounds` supervisor turns and `max_tool_steps` tool calls.
"""
from __future__ import annotations

import operator
from typing import Annotated, TypedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.graph import END, StateGraph
from langgraph.prebuilt import ToolNode

from .tools import make_tools

SUPERVISOR = ("You coordinate a research team testing trading ideas on development data. Call `route` with "
              "next='researcher' to gather evidence, next='critic' to have the evidence challenged, or "
              "next='FINISH' when the critic has reviewed a backtest. Never ask anyone to use holdout data.")
RESEARCHER = ("You are the researcher. Check the ledger for earlier tests, then turn the idea into one backtest "
              "with run_backtest. Report the numbers exactly as returned. Do not claim an edge unless the 95% "
              "interval is above zero AND deflated_sharpe >= 0.95 AND beats_random_entries >= 0.95.")
CRITIC = ("You are the critic. Using only the numbers in the conversation, list what could make the result "
          "misleading (costs, sample size, multiple testing, placebo) and give a one-word verdict: PASS or FAIL.")


@tool
def route(next: str, reason: str = "") -> str:
    """Choose who acts next: researcher, critic or FINISH."""
    return next


class TeamState(TypedDict, total=False):
    messages: Annotated[list[BaseMessage], operator.add]
    next: str
    rounds: int
    tool_steps: int


def make_team(supervisor_llm, researcher_llm, critic_llm, vault, ledger_entries,
              max_rounds: int = 6, max_tool_steps: int = 6):
    tools = make_tools(vault, ledger_entries)
    sup = supervisor_llm.bind_tools([route])
    res = researcher_llm.bind_tools(tools)
    tool_node = ToolNode(tools)

    def supervisor(s: TeamState) -> TeamState:
        rounds = s.get("rounds", 0) + 1
        if rounds > max_rounds:
            return {"next": "FINISH", "rounds": rounds,
                    "messages": [AIMessage("Stopped: supervisor round limit reached.", name="supervisor")]}
        msg = sup.invoke([SystemMessage(SUPERVISOR)] + s["messages"])
        nxt = "FINISH"
        for call in getattr(msg, "tool_calls", []) or []:
            if call["name"] == "route" and call["args"].get("next") in ("researcher", "critic", "FINISH"):
                nxt = call["args"]["next"]
        return {"next": nxt, "rounds": rounds,
                "messages": [AIMessage(f"[supervisor → {nxt}] {msg.content or ''}".strip(), name="supervisor")]}

    def researcher(s: TeamState) -> TeamState:
        msg = res.invoke([SystemMessage(RESEARCHER)] + s["messages"])
        msg.name = "researcher"
        return {"messages": [msg]}

    def tools_step(s: TeamState) -> TeamState:
        out = tool_node.invoke({"messages": s["messages"]})
        return {"messages": out["messages"], "tool_steps": s.get("tool_steps", 0) + 1}

    def after_researcher(s: TeamState) -> str:
        last = s["messages"][-1]
        if getattr(last, "tool_calls", None):
            return "tools" if s.get("tool_steps", 0) < max_tool_steps else "supervisor"
        return "supervisor"

    def critic(s: TeamState) -> TeamState:
        msg = critic_llm.invoke([SystemMessage(CRITIC)] + s["messages"])
        msg.name = "critic"
        return {"messages": [msg]}

    g = StateGraph(TeamState)
    g.add_node("supervisor", supervisor)
    g.add_node("researcher", researcher)
    g.add_node("tools", tools_step)
    g.add_node("critic", critic)
    g.set_entry_point("supervisor")
    g.add_conditional_edges("supervisor", lambda s: END if s["next"] == "FINISH" else s["next"])
    g.add_conditional_edges("researcher", after_researcher)
    g.add_edge("tools", "researcher")
    g.add_edge("critic", "supervisor")
    return g.compile()


def run_team(team, idea: str) -> list[BaseMessage]:
    out = team.invoke({"messages": [HumanMessage(f"Test this idea: {idea}")]}, {"recursion_limit": 60})
    return out["messages"]


def make_chat(backend: str):
    """Real models for real runs (needs an API key)."""
    if backend == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(model="gpt-4o-mini", temperature=0)
    if backend == "anthropic":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(model="claude-haiku-4-5", temperature=0)
    raise ValueError(backend)
