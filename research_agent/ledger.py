"""Memory: the idea ledger. Finds earlier tests of a similar idea and counts trials for the Deflated Sharpe."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

WORD = re.compile(r"[a-z]{3,}")
STOP = {"the", "and", "with", "from", "into", "only", "when", "then", "after", "bar", "bars", "idea", "own",
        "stop", "target", "atr", "entry", "exit", "trade", "trades", "rule", "rules", "buy", "sell", "long", "short"}


@dataclass
class Entry:
    date: str
    idea: str
    variants: int
    result: str


def _tokens(s: str) -> set[str]:
    return {w for w in WORD.findall(s.lower()) if w not in STOP}


def load(path: str | Path) -> list[Entry]:
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 5 and re.match(r"\d{4}-\d{2}-\d{2}", cells[0]):
            m = re.search(r"\d[\d,]*", cells[3])
            out.append(Entry(cells[0], cells[1], int(m.group().replace(",", "")) if m else 1, cells[4]))
    return out


def similar(idea: str, entries: list[Entry], threshold: float = 0.25) -> list[tuple[float, Entry]]:
    q = _tokens(idea)
    scored = []
    for e in entries:
        t = _tokens(e.idea)
        if q and t:
            j = len(q & t) / len(q | t)
            if j >= threshold:
                scored.append((round(j, 2), e))
    return sorted(scored, key=lambda x: -x[0])[:5]


def trial_count(entries: list[Entry]) -> int:
    return sum(e.variants for e in entries)
