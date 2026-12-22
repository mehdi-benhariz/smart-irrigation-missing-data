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