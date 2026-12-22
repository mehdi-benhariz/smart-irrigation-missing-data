"""Data-quality checks and hourly resampling."""
from __future__ import annotations

import numpy as np
import pandas as pd


def raw_to_hourly(raw: pd.DataFrame, kind: str = "VWC") -> pd.DataFrame:
    """Resample one stream kind of the raw long table to an hourly mean grid (sensors as columns)."""
    sub = raw[raw["kind"] == kind]
    wide = (sub.set_index("datetime").groupby("sensor")["value"].resample("h").mean().unstack(0))
    wide.index = wide.index.tz_convert(None)
    full = pd.date_range(wide.index.min(), wide.index.max(), freq="h")
    return wide.reindex(full)


def longest_run(mask: np.ndarray) -> int:
    best = cur = 0
    for v in mask:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    return best


def quality_report(df: pd.DataFrame) -> pd.DataFrame:
    """Per-sensor descriptive statistics and natural missingness of an hourly matrix."""
    rows = []
    for c in df.columns:
        s = df[c]
        rows.append({
            "sensor": c,
            "n_hours": len(s),
            "missing_pct": round(100 * s.isna().mean(), 3),
            "longest_gap_h": longest_run(s.isna().values),
            "mean": s.mean(), "std": s.std(), "min": s.min(), "max": s.max(),
        })
    return pd.DataFrame(rows)


def validate_pivot(df: pd.DataFrame) -> dict:
    """Assert the invariants the experiments rely on (regular hourly grid, no NaN, physical range)."""
    step = df.index.to_series().diff().dropna().unique()
    checks = {
        "regular_hourly_grid": len(step) == 1 and step[0] == pd.Timedelta("1h"),
        "no_nan": bool(df.notna().all().all()),
        "vwc_in_0_100": bool(((df >= 0) & (df <= 100)).all().all()),
        "n_sensors": df.shape[1],
        "n_hours": df.shape[0],
        "start": str(df.index.min()), "end": str(df.index.max()),
    }
    return checks
