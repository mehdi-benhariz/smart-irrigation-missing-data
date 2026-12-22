"""One-step-ahead soil moisture forecast from an imputed panel."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def train_test_split_time(
    df: pd.DataFrame,
    test_fraction: float = 0.2,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    n = len(df)
    split = int(n * (1 - test_fraction))
    return df.iloc[:split], df.iloc[split:]


def one_step_ridge_forecast(
    train: pd.DataFrame,
    test: pd.DataFrame,
    target_col: str,
    alpha: float = 1.0,
) -> np.ndarray:
    """
    Predict the target at t+1 from all sensors (target included) at t.

    Both panels are already imputed. Inputs are standardised with training
    statistics, because soil-moisture variances (~0.002) are otherwise tiny
    relative to the ridge penalty. Returns predictions for test rows 1..n-1;
    score them against the true readings, not the imputed ones.
    """
    model = make_pipeline(StandardScaler(), Ridge(alpha=alpha))
    # NumPy on macOS arm64 can raise spurious floating-point warnings in matmul even
    # for clean inputs, so silence them here and check the output explicitly.
    with np.errstate(divide="ignore", over="ignore", invalid="ignore"):
        model.fit(train.to_numpy()[:-1], train[target_col].to_numpy()[1:])
        preds = model.predict(test.to_numpy()[:-1])
    if not np.isfinite(preds).all():
        raise FloatingPointError("ridge forecast produced non-finite predictions")
    return preds
