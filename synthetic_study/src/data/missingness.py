"""Inject missing values into sensor readings."""

from __future__ import annotations

import numpy as np
import pandas as pd


def mcar_mask(
    shape: tuple[int, ...],
    rate: float,
    seed: int,
) -> np.ndarray:
    """True where values should be kept; False where masked (missing)."""
    if not 0 <= rate < 1:
        raise ValueError("rate must be in [0, 1)")
    rng = np.random.default_rng(seed)
    keep = rng.random(shape) >= rate
    return keep


def apply_missing(
    df: pd.DataFrame,
    rate: float,
    seed: int,
) -> pd.DataFrame:
    """Return copy with NaN at randomly masked cells (MCAR)."""
    out = df.copy()
    mask = mcar_mask(df.shape, rate, seed)
    values = out.to_numpy(dtype=float).copy()
    values[~mask] = np.nan
    return pd.DataFrame(values, index=df.index, columns=df.columns)

def apply_outages(
    df: pd.DataFrame,
    rate: float,
    outage_hours: int,
    seed: int,
) -> pd.DataFrame:
    """
    Return copy with contiguous outages of fixed length, independent per sensor.

    Working periods between outages are random (geometric), with a mean chosen so
    that the expected missing fraction is `rate` for every outage length.
    """
    if not 0 < rate < 1:
        raise ValueError("rate must be in (0, 1)")
    if outage_hours < 1:
        raise ValueError("outage_hours must be at least 1")
    rng = np.random.default_rng(seed)
    p_fail = min(1.0, rate / (outage_hours * (1 - rate)))
    n = len(df)
    values = df.to_numpy(dtype=float).copy()
    for col in range(df.shape[1]):
        # Start in the long-run state, so early hours are not biased to working.
        if rng.random() < rate:
            t = int(rng.integers(1, outage_hours + 1))
            values[:t, col] = np.nan
        else:
            t = 0
        while True:
            t += int(rng.geometric(p_fail))
            if t >= n:
                break
            values[t : t + outage_hours, col] = np.nan
            t += outage_hours
    return pd.DataFrame(values, index=df.index, columns=df.columns)
