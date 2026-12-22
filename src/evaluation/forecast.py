"""One-step-ahead soil moisture forecast from imputed panel."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge


def train_test_split_time(
    df: pd.DataFrame,
    test_fraction: float = 0.2,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    n = len(df)
    split = int(n * (1 - test_fraction))
    return df.iloc[:split], df.iloc[split:]


def one_step_ridge_forecast(
    imputed: pd.DataFrame,
    target_col: str,
    train: pd.DataFrame,
    test: pd.DataFrame,
    seed: int = 42,
) -> tuple[np.ndarray, np.ndarray]:
    """
  Predict target at t+1 from all sensors at t (multivariate autoregressive step).
    """
    feature_cols = [c for c in imputed.columns if c != target_col]
    x_train = train[feature_cols].to_numpy()
    y_train = train[target_col].shift(-1).iloc[:-1].to_numpy()
    x_train = x_train[:-1]

    x_test = test[feature_cols].to_numpy()
    y_test = test[target_col].shift(-1).iloc[:-1].to_numpy()
    x_test = x_test[:-1]

    model = Ridge(alpha=1.0, random_state=seed)
    model.fit(x_train, y_train)
    preds = model.predict(x_test)
    return y_test, preds