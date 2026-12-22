"""Baseline: per-sensor linear interpolation in time."""
from __future__ import annotations

import pandas as pd


def linear_interpolation(observed: pd.DataFrame) -> pd.DataFrame:
    """Linear interpolation between the nearest observed neighbours in time.

    Edge case: gaps touching the start/end of the series have only one observed side,
    so they are filled with the nearest observed value (constant extrapolation).
    """
    out = observed.interpolate(method="linear", limit_direction="both", axis=0)
    return out.ffill().bfill()
