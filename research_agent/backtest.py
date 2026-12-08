"""Bar-by-bar backtest: signal on bar close, entry at the next open, ATR stop and target, time exit, costs in R."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .spec import Spec


def atr(df: pd.DataFrame, n: int = 14) -> pd.Series:
    pc = df["close"].shift()
    tr = pd.concat([df["high"] - df["low"], (df["high"] - pc).abs(), (df["low"] - pc).abs()], axis=1).max(axis=1)
    return tr.rolling(n).mean()


def signals(spec: Spec, df: pd.DataFrame) -> pd.Series:
    """+1 long, -1 short, 0 none; computed only from data up to and including each bar's close."""
    c, p = df["close"], spec.params
    if spec.family == "breakout":
        hi = df["high"].rolling(int(p["lookback"])).max().shift()
        lo = df["low"].rolling(int(p["lookback"])).min().shift()
        s = np.where(c > hi, 1, np.where(c < lo, -1, 0))
    elif spec.family == "mean_reversion":
        m = c.rolling(int(p["lookback"])).mean()
        sd = c.rolling(int(p["lookback"])).std()
        s = np.where(c < m - p["band"] * sd, 1, np.where(c > m + p["band"] * sd, -1, 0))
    elif spec.family == "ma_cross":
        f, sl = c.rolling(int(p["fast"])).mean(), c.rolling(int(p["slow"])).mean()
        up = (f > sl) & (f.shift() <= sl.shift())
        dn = (f < sl) & (f.shift() >= sl.shift())
        s = np.where(up, 1, np.where(dn, -1, 0))
    elif spec.family == "session_drive":
        ret = c / c.shift(int(p["lookback"])) - 1
        at = df.index.hour == int(p["hour"])
        s = np.where(at & (ret > 0), 1, np.where(at & (ret < 0), -1, 0))
    else:
        raise ValueError(spec.family)
    s = pd.Series(s, index=df.index)
    if spec.direction == "long":
        s = s.clip(lower=0)
    elif spec.direction == "short":
        s = s.clip(upper=0)
    return s


def simulate(spec: Spec, df: pd.DataFrame, entries: list[tuple[int, int]]) -> np.ndarray:
    """Run exits for (bar_index, direction) entries; one position at a time; returns R per trade after costs."""
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    a = atr(df).to_numpy()
    out, busy_until = [], -1
    for i, d in entries:
        e = i + 1
        if e >= len(df) or i <= busy_until or not np.isfinite(a[i]) or a[i] <= 0:
            continue
        risk = spec.stop_atr * a[i]
        stop = o[e] - d * risk
        tgt = o[e] + d * spec.target_atr * a[i]
        exit_px, j = None, e
        for j in range(e, min(e + spec.max_hold, len(df))):
            hit_stop = l[j] <= stop if d > 0 else h[j] >= stop
            hit_tgt = h[j] >= tgt if d > 0 else l[j] <= tgt
            if hit_stop:                       # stop first when both touch in one bar (conservative)
                exit_px = stop
                break
            if hit_tgt:
                exit_px = tgt
                break
        if exit_px is None:
            exit_px = c[j]
        out.append((d * (exit_px - o[e]) - spec.cost_points) / risk)
        busy_until = j
    return np.asarray(out, dtype=float)


def run(spec: Spec, df: pd.DataFrame) -> np.ndarray:
    s = signals(spec, df).to_numpy()
    return simulate(spec, df, [(i, int(v)) for i, v in enumerate(s) if v != 0])


def placebo(spec: Spec, df: pd.DataFrame, n_trades: int, reps: int = 200, seed: int = 0) -> np.ndarray:
    """Mean R of random entries with random direction and the same exits: what luck alone produces."""
    rng = np.random.default_rng(seed)
    means = []
    for _ in range(reps):
        idx = np.sort(rng.choice(np.arange(20, len(df) - 2), size=min(n_trades * 3, len(df) - 30), replace=False))
        dirs = rng.choice([-1, 1], size=len(idx))
        if spec.direction == "long":
            dirs[:] = 1
        elif spec.direction == "short":
            dirs[:] = -1
        r = simulate(spec, df, list(zip(idx.tolist(), dirs.tolist())))[:n_trades]
        means.append(r.mean() if len(r) else 0.0)
    return np.asarray(means)
