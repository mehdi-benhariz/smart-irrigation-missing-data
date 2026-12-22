"""Synthetic correlated soil-moisture sensor panel for reproducible experiments."""

from __future__ import annotations

import numpy as np
import pandas as pd


def generate_sensor_panel(
    n_sensors: int = 8,
    n_hours: int = 24 * 90,
    start: str = "2023-04-01",
    seed: int = 42,
) -> pd.DataFrame:
    """
    Build hourly multivariate series: shared weather driver + per-sensor noise.

    Values are scaled to a plausible volumetric water content range (0.12–0.38).
    """
    rng = np.random.default_rng(seed)
    index = pd.date_range(start=start, periods=n_hours, freq="h")
    t = np.arange(n_hours)

    # Seasonal + diurnal driver (warm months Apr–Sep in synthetic window)
    seasonal = 0.06 * np.sin(2 * np.pi * t / (24 * 30))
    diurnal = 0.02 * np.sin(2 * np.pi * t / 24)
    driver = 0.26 + seasonal + diurnal

    columns = {}
    for s in range(n_sensors):
        bias = rng.normal(0, 0.015)
        ar = 0.85 + rng.uniform(-0.05, 0.05)
        noise = rng.normal(0, 0.008, size=n_hours)
        series = np.zeros(n_hours)
        series[0] = driver[0] + bias + noise[0]
        for i in range(1, n_hours):
            series[i] = (
                ar * series[i - 1]
                + (1 - ar) * (driver[i] + bias)
                + noise[i]
            )
        series = np.clip(series, 0.12, 0.38)
        columns[f"sm_s{s:02d}"] = series

    return pd.DataFrame(columns, index=index)