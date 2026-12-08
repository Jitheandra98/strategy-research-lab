"""Multi-agent team with tool calling, tested with scripted models (no API key)."""
import json

from langchain_core.messages import ToolMessage

from research_agent import ledger
from research_agent.scripted import ScriptedChatModel, call
from research_agent.team import make_team, run_team
from test_agent import bars, breakout_world, vault


def team_for(v, researcher_script, supervisor_script=None, critic_script=None, **kw):
    sup = ScriptedChatModel(script=supervisor_script or [call("route", {"next": "researcher"}, 0),
                                                         call("route", {"next": "critic"}, 1),
                                                         call("route", {"next": "FINISH"}, 2)])
    res = ScriptedChatModel(script=researcher_script)
    cri = ScriptedChatModel(script=critic_script or ["Sample is fine but the interval includes zero. FAIL"])
    return make_team(sup, res, cri, v, ledger.load("IDEA_LEDGER.md"), **kw)


def tool_results(msgs):
    return [m for m in msgs if isinstance(m, ToolMessage)]


def test_researcher_calls_tools_and_critic_reviews():
    v = vault(bars())
    msgs = run_team(team_for(v, [
        call("search_ledger", {"query": "spike follow breakout"}, 0),
        call("run_backtest", {"family": "breakout", "params": {"lookback": 20}}, 1),
        "20-bar breakout: mean R negative after costs; no edge."]), "20-bar breakout")
    tr = tool_results(msgs)
    assert [t.name for t in tr] == ["search_ledger", "run_backtest"]
    assert "spike" in tr[0].content.lower()
    result = json.loads(tr[1].content)
    assert result["trades"] > 50 and result["mean_r"] < 0
    names = [getattr(m, "name", None) for m in msgs]
    assert "critic" in names and names.index("critic") > names.index("researcher")
    assert v.access_log == []                           # nobody touched the holdout


def test_tool_finds_a_planted_edge():
    v = vault(breakout_world())
    msgs = run_team(team_for(v, [call("run_backtest", {"family": "breakout", "params": {"lookback": 20},
                                                       "direction": "long"}, 0), "Edge found on dev."]), "x")
    r = json.loads(tool_results(msgs)[0].content)
    assert r["mean_r"] > 0.5 and r["ci95"][0] > 0 and r["beats_random_entries"] >= 0.95


def test_guardrail_rejects_llm_spec_through_the_tool():
    msgs = run_team(team_for(vault(bars()), [call("run_backtest", {"family": "astrology", "params": {}}, 0),
                                             "The spec was rejected."]), "x")
    assert tool_results(msgs)[0].content.startswith("REJECTED BY GUARDRAIL")


def test_runaway_tool_loop_is_capped():
    loop = [call("search_ledger", {"query": "breakout"}, i) for i in range(50)]
    msgs = run_team(team_for(vault(bars()), loop, max_tool_steps=3,
                             supervisor_script=[call("route", {"next": "researcher"}, 0),
                                                call("route", {"next": "FINISH"}, 1)]), "x")
    assert len(tool_results(msgs)) == 3


def test_supervisor_round_limit():
    sup = [call("route", {"next": "critic"}, i) for i in range(20)]
    msgs = run_team(team_for(vault(bars()), ["unused"], supervisor_script=sup, max_rounds=4), "x")
    assert "round limit" in msgs[-1].content


def test_agents_have_no_holdout_tool():
    from research_agent.tools import make_tools

    names = {t.name for t in make_tools(vault(bars()), [])}
    assert names == {"search_ledger", "run_backtest"}
