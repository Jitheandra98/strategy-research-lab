"""Price data with a vault around the holdout period: nothing can read it without a recorded human approval."""
from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd


def load_csv(path: str, timeframe: str = "1h") -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["timestamp"]).set_index("timestamp").sort_index()
    agg = {"open": "first", "high": "max", "low": "min", "close": "last"}
    return df[list(agg)].resample(timeframe).agg(agg).dropna()


class HoldoutLocked(PermissionError):
    pass


@dataclass
class DataVault:
    bars: pd.DataFrame
    cutoff: pd.Timestamp
    access_log: list = field(default_factory=list)

    def dev(self) -> pd.DataFrame:
        return self.bars[self.bars.index < self.cutoff]

    def holdout(self, approved_by: str | None, reason: str = "") -> pd.DataFrame:
        if not approved_by:
            self.access_log.append(("DENIED", reason))
            raise HoldoutLocked("holdout requires a named human approval")
        self.access_log.append(("OPENED", approved_by, reason))
        return self.bars[self.bars.index >= self.cutoff]
