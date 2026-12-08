"""LLM backends for the two language tasks: writing the spec and writing the report.

"offline" needs no key and is deterministic (used in tests). "openai" and "anthropic" are optional.
Whatever the backend returns, the spec still has to pass spec.validate(); the model cannot lower the bar.
"""
from __future__ import annotations

import json
import os

from .spec import FAMILIES, parse_offline

SPEC_PROMPT = (
    "Turn the trading idea into JSON with keys family, params, direction, stop_atr, target_atr, max_hold. "
    f"family must be one of {sorted(FAMILIES)} with these params: {json.dumps({k: list(v) for k, v in FAMILIES.items()})}. "
    "Use only what the idea says; use defaults stop_atr 1.5, target_atr 3, max_hold 24, direction both. Reply with JSON only."
)


def _chat(backend: str, system: str, user: str) -> str:
    if backend == "openai":
        from openai import OpenAI

        r = OpenAI().chat.completions.create(model=os.environ.get("AGENT_OPENAI_MODEL", "gpt-4o-mini"),
                                             messages=[{"role": "system", "content": system},
                                                       {"role": "user", "content": user}])
        return r.choices[0].message.content
    if backend == "anthropic":
        import anthropic

        r = anthropic.Anthropic().messages.create(model=os.environ.get("AGENT_ANTHROPIC_MODEL", "claude-haiku-4-5"),
                                                  max_tokens=1200, system=system,
                                                  messages=[{"role": "user", "content": user}])
        return r.content[0].text
    raise ValueError(backend)


def write_spec(idea: str, backend: str = "offline") -> dict:
    if backend == "offline":
        return parse_offline(idea)
    text = _chat(backend, SPEC_PROMPT, idea).strip().strip("`")
    d = json.loads(text[text.find("{"): text.rfind("}") + 1])
    d["idea"] = idea
    return d


def write_report(state: dict, backend: str = "offline") -> str:
    facts = {k: state.get(k) for k in ("idea", "spec", "similar", "dev", "verdict", "holdout")}
    if backend != "offline":
        return _chat(backend, "Write a short, plain research note from these facts only. Do not add numbers.",
                     json.dumps(facts, default=str))
    d, v = state.get("dev") or {}, state.get("verdict") or {}
    lines = [f"# Research note: {state.get('idea')}", "",
             f"**Spec:** `{json.dumps(state.get('spec'))}`", ""]
    if state.get("similar"):
        lines += ["**Tested before (ledger):**"] + [f"- {s['date']}: {s['idea']} → {s['result']}" for s in state["similar"]] + [""]
    if state.get("error"):
        lines += [f"**Rejected before testing:** {state['error']}"]
        return "\n".join(lines)
    lines += [f"**Development data:** {d.get('n')} trades, mean {d.get('mean_r', 0):+.3f} R after costs, "
              f"95% CI [{d.get('ci', [0, 0])[0]:+.3f}, {d.get('ci', [0, 0])[1]:+.3f}], t {d.get('t', 0):.2f}, "
              f"Deflated Sharpe {d.get('dsr', 0):.2f} (vs {d.get('trials')} prior trials), "
              f"beats {d.get('placebo_pct', 0):.0%} of random-entry placebos.", "",
              f"**Verdict:** {v.get('status')}. " + "; ".join(v.get("reasons", []))]
    if state.get("holdout"):
        h = state["holdout"]
        lines += ["", f"**Holdout (opened by {state.get('approved_by')}):** {h.get('n')} trades, mean {h.get('mean_r', 0):+.3f} R, "
                      f"95% CI [{h['ci'][0]:+.3f}, {h['ci'][1]:+.3f}] → {h.get('status')}"]
    return "\n".join(lines)
