"""The strategy specification and the guardrail that validates every spec, whoever (or whatever) wrote it."""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass

FAMILIES = {
    "breakout": {"lookback": (5, 200)},
    "mean_reversion": {"lookback": (5, 200), "band": (0.5, 4.0)},
    "ma_cross": {"fast": (2, 100), "slow": (5, 400)},
    "session_drive": {"hour": (0, 23), "lookback": (1, 48)},
}


@dataclass
class Spec:
    family: str
    params: dict
    direction: str = "both"          # long | short | both
    stop_atr: float = 1.5
    target_atr: float = 3.0
    max_hold: int = 24               # bars
    cost_points: float = 0.4         # round trip, in price points
    idea: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


class SpecError(ValueError):
    pass


def validate(d: dict) -> Spec:
    fam = d.get("family")
    if fam not in FAMILIES:
        raise SpecError(f"unknown family {fam!r}; allowed: {sorted(FAMILIES)}")
    params = dict(d.get("params") or {})
    for k, (lo, hi) in FAMILIES[fam].items():
        if k not in params:
            raise SpecError(f"{fam} needs parameter {k}")
        if not lo <= float(params[k]) <= hi:
            raise SpecError(f"{k}={params[k]} outside [{lo}, {hi}]")
    extra = set(params) - set(FAMILIES[fam])
    if extra:
        raise SpecError(f"unexpected parameters {sorted(extra)}")
    if fam == "ma_cross" and params["fast"] >= params["slow"]:
        raise SpecError("fast average must be shorter than slow")
    s = Spec(family=fam, params=params, **{k: d[k] for k in
             ("direction", "stop_atr", "target_atr", "max_hold", "cost_points", "idea") if k in d})
    if s.direction not in ("long", "short", "both"):
        raise SpecError("direction must be long, short or both")
    if not (0.25 <= s.stop_atr <= 10 and 0.25 <= s.target_atr <= 20 and 1 <= s.max_hold <= 500):
        raise SpecError("stop, target or holding period out of range")
    if s.cost_points < 0.1:
        raise SpecError("costs below 0.1 point are not realistic for gold; the bar cannot be lowered")
    return s


def _num(pattern: str, text: str, default: float) -> float:
    m = re.search(pattern, text)
    return float(m.group(1)) if m else default


def parse_offline(idea: str) -> dict:
    """Rule-based spec writer used when no LLM is configured (and in tests)."""
    t = idea.lower()
    d: dict = {"idea": idea,
               "stop_atr": _num(r"stop (?:of )?([\d.]+)\s*atr", t, 1.5),
               "target_atr": _num(r"target (?:of )?([\d.]+)\s*atr", t, 3.0),
               "max_hold": int(_num(r"(?:hold|exit after) (\d+) bars", t, 24)),
               "direction": "long" if re.search(r"\b(long only|buy only|only long)\b", t)
               else "short" if re.search(r"\b(short only|sell only|only short)\b", t) else "both"}
    if re.search(r"cross|moving average", t):
        d["family"] = "ma_cross"
        d["params"] = {"fast": int(_num(r"(\d+)[- ]?(?:bar|period)? ?fast", t, _num(r"(\d+) and \d+", t, 10))),
                       "slow": int(_num(r"(\d+)[- ]?(?:bar|period)? ?slow", t, _num(r"\d+ and (\d+)", t, 50)))}
    elif re.search(r"revert|reversion|fade|bollinger|band", t):
        d["family"] = "mean_reversion"
        d["params"] = {"lookback": int(_num(r"(\d+)[- ]bar", t, 20)), "band": _num(r"([\d.]+) (?:std|standard dev|sd)", t, 2.0)}
    elif re.search(r"session|open at|hour", t):
        d["family"] = "session_drive"
        d["params"] = {"hour": int(_num(r"(?:at|hour) (\d{1,2})", t, 13)), "lookback": int(_num(r"(\d+)[- ]bar", t, 6))}
    elif re.search(r"breakout|break out|break of|new high|new low", t):
        d["family"] = "breakout"
        d["params"] = {"lookback": int(_num(r"(\d+)[- ]bar", t, 20))}
    else:
        d["family"] = None   # the guardrail rejects it: better to refuse than to test a different idea
        d["params"] = {}
    return d
