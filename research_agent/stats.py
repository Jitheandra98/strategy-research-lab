"""Statistics for the verdict: bootstrap interval, t-statistic, Deflated Sharpe Ratio."""
from __future__ import annotations

import math

import numpy as np
from scipy import stats as st


def bootstrap_ci(r: np.ndarray, reps: int = 2000, alpha: float = 0.05, seed: int = 0) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    m = rng.choice(r, size=(reps, len(r)), replace=True).mean(axis=1)
    return float(np.quantile(m, alpha / 2)), float(np.quantile(m, 1 - alpha / 2))


def t_stat(r: np.ndarray) -> float:
    return float(r.mean() / (r.std(ddof=1) / math.sqrt(len(r)))) if len(r) > 2 and r.std() > 0 else 0.0


def deflated_sharpe(r: np.ndarray, n_trials: int) -> float:
    """Bailey & Lopez de Prado (2014): probability the per-trade Sharpe beats the best of n_trials lucky draws.

    The variance of Sharpe across trials is approximated by 1/(T-1), the variance of a zero-mean estimate.
    """
    T = len(r)
    if T < 10 or r.std(ddof=1) == 0:
        return 0.0
    sr = r.mean() / r.std(ddof=1)
    g = 0.5772156649
    n = max(int(n_trials), 2)
    sr0 = math.sqrt(1 / (T - 1)) * ((1 - g) * st.norm.ppf(1 - 1 / n) + g * st.norm.ppf(1 - 1 / (n * math.e)))
    skew, kurt = st.skew(r), st.kurtosis(r, fisher=False)
    denom = math.sqrt(max(1 - skew * sr + (kurt - 1) / 4 * sr ** 2, 1e-12))
    return float(st.norm.cdf((sr - sr0) * math.sqrt(T - 1) / denom))
