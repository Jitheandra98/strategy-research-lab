import numpy as np
import pandas as pd
import pytest

from research_agent import backtest, graph as G, ledger, llm, stats
from research_agent.data import DataVault, HoldoutLocked
from research_agent.spec import SpecError, parse_offline, validate


def bars(n=6000, drift=0.0, noise=1.0, seed=1):
    rng = np.random.default_rng(seed)
    c = 2000 + np.cumsum(drift + noise * rng.standard_normal(n))
    o = np.r_[c[0], c[:-1]]
    hi = np.maximum(o, c) + abs(rng.normal(0, noise * 0.3, n))
    lo = np.minimum(o, c) - abs(rng.normal(0, noise * 0.3, n))
    idx = pd.date_range("2020-01-01", periods=n, freq="h")
    return pd.DataFrame({"open": o, "high": hi, "low": lo, "close": c}, index=idx)


def breakout_world(n=6000, seed=2, boost=0.9, look=20):
    """Random walk in which a new 20-bar high is followed by a push up: an edge only the breakout can see."""
    rng = np.random.default_rng(seed)
    c = np.empty(n)
    c[:look] = 2000 + np.cumsum(rng.standard_normal(look))
    push = 0
    for i in range(look, n):
        if c[i - 1] > c[i - look:i - 1].max():
            push = 6
        c[i] = c[i - 1] + rng.standard_normal() + (boost if push > 0 else 0.0)
        push -= 1
    o = np.r_[c[0], c[:-1]]
    hi = np.maximum(o, c) + abs(rng.normal(0, 0.3, n))
    lo = np.minimum(o, c) - abs(rng.normal(0, 0.3, n))
    return pd.DataFrame({"open": o, "high": hi, "low": lo, "close": c}, index=pd.date_range("2020-01-01", periods=n, freq="h"))


def vault(df):
    return DataVault(df, df.index[int(len(df) * 0.7)])


def test_offline_spec_parsing():
    d = parse_offline("Buy only on a 55-bar breakout, stop 2 ATR target 4 ATR")
    assert d["family"] == "breakout" and d["params"]["lookback"] == 55 and d["direction"] == "long"
    assert d["stop_atr"] == 2 and d["target_atr"] == 4
    assert parse_offline("fade the 20-bar 2.5 std bollinger band")["family"] == "mean_reversion"
    assert parse_offline("moving average cross 10 and 50")["params"] == {"fast": 10, "slow": 50}


@pytest.mark.parametrize("bad", [
    {"family": "astrology", "params": {}},
    {"family": "breakout", "params": {"lookback": 2}},
    {"family": "breakout", "params": {"lookback": 20, "secret": 1}},
    {"family": "ma_cross", "params": {"fast": 50, "slow": 10}},
    {"family": "breakout", "params": {"lookback": 20}, "cost_points": 0.0},
])
def test_guardrail_rejects_bad_specs(bad):
    with pytest.raises(SpecError):
        validate(bad)


def test_signals_do_not_look_ahead():
    df = bars(800)
    sp = validate({"family": "breakout", "params": {"lookback": 20}})
    a = backtest.signals(sp, df)
    future = df.copy()
    future.iloc[500:, :] = future.iloc[500:, :] * 1.5
    b = backtest.signals(sp, future)
    assert (a.iloc[:500] == b.iloc[:500]).all()


def test_costs_make_random_walk_lose():
    r = backtest.run(validate({"family": "breakout", "params": {"lookback": 20}, "cost_points": 2.0}), bars())
    assert len(r) > 50 and r.mean() < 0


def test_dsr_falls_as_trials_rise():
    r = np.random.default_rng(0).normal(0.15, 1, 300)
    assert stats.deflated_sharpe(r, 2) > stats.deflated_sharpe(r, 5000)


def test_random_walk_idea_fails_and_never_touches_holdout():
    v = vault(bars())
    g = G.make_graph(v, [])
    st = G.run_idea(g, "20-bar breakout", "t1")
    assert st.values["verdict"]["status"] == "FAILS" and st.next == ()
    assert "Verdict:** FAILS" in st.values["report"] and v.access_log == []


def test_planted_edge_pauses_for_human_then_opens_holdout():
    v = vault(breakout_world())
    g = G.make_graph(v, [])
    st = G.run_idea(g, "Buy only on a 20-bar breakout, stop 1.5 ATR target 3 ATR", "t2")
    assert st.values["verdict"]["status"] == "PASSES DEVELOPMENT"
    assert st.next == ("holdout",) and v.access_log == []
    st = G.approve_and_resume(g, "t2", "Jitheandra")
    assert st.values["holdout"]["status"] == "CONFIRMED"
    assert v.access_log[0][:2] == ("OPENED", "Jitheandra")


def test_holdout_without_name_is_refused():
    v = vault(bars())
    with pytest.raises(HoldoutLocked):
        v.holdout(None)
    assert v.access_log[0][0] == "DENIED"


def test_bad_llm_spec_is_stopped_by_guardrail(monkeypatch):
    monkeypatch.setattr(llm, "write_spec", lambda idea, backend: {"family": "breakout", "params": {"lookback": 20}, "cost_points": 0})
    st = G.run_idea(G.make_graph(vault(bars()), []), "anything", "t3")
    assert "costs below" in st.values["error"] and "dev" not in st.values


def test_ledger_memory_finds_earlier_tests():
    entries = ledger.load("IDEA_LEDGER.md")
    assert len(entries) > 15 and ledger.trial_count(entries) > 1000
    hits = ledger.similar("spike scalp with a dollar target", entries)
    assert hits and "spike" in hits[0][1].idea.lower()


def test_unrecognised_idea_is_refused_not_guessed():
    st = G.run_idea(G.make_graph(vault(bars()), []), "spike scalp with a 2 ATR target", "t4")
    assert "unknown family" in st.values["error"] and "dev" not in st.values
