"""Leakage-safe evaluation: errors are computed ONLY at deliberately hidden positions,
against the untouched ground truth, with identical masks for every method."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def masked_metrics(truth: pd.DataFrame, recon: pd.DataFrame, mask: pd.DataFrame) -> dict:
    """MAE / RMSE pooled over all hidden cells; R2 = mean of per-sensor R2 on hidden cells
    (per-sensor to avoid inflating R2 with between-sensor level differences)."""
    m = mask.values
    if m.sum() == 0:
        return {"n_hidden": 0, "mae": np.nan, "rmse": np.nan, "r2": np.nan}
    y, yh = truth.values[m], recon.values[m]
    if np.isnan(yh).any():
        raise ValueError("reconstruction left NaN at hidden positions")
    err = yh - y
    r2s = []
    for j, c in enumerate(truth.columns):
        mj = m[:, j]
        if mj.sum() < 2:
            continue
        yt, yp = truth[c].values[mj], recon[c].values[mj]
        ss_tot = np.sum((yt - yt.mean()) ** 2)
        if ss_tot > 0:
            r2s.append(1 - np.sum((yp - yt) ** 2) / ss_tot)
    return {"n_hidden": int(m.sum()), "mae": float(np.mean(np.abs(err))),
            "rmse": float(np.sqrt(np.mean(err ** 2))), "r2": float(np.mean(r2s)) if r2s else np.nan}


# ---------------------------------------------------------------- downstream forecast
LAGS = (0, 1, 2, 3, 6, 12, 24)
HORIZON = 24
TRAIN_FRAC = 0.65


def _features(s: pd.Series) -> pd.DataFrame:
    f = pd.DataFrame({f"lag{l}": s.shift(l) for l in LAGS})
    h = s.index.hour
    f["hsin"], f["hcos"] = np.sin(2 * np.pi * h / 24), np.cos(2 * np.pi * h / 24)
    return f


def downstream_forecast_mae(truth: pd.DataFrame, recon: pd.DataFrame, k: int = 5) -> float:
    """Proxy of the SIMPaCT per-sensor kNN forecaster (Kocyigit et al. 2025 use kNN):
    predict VWC(t+24h) from lagged values of the (reconstructed) series.
    Trained on the first 65 % of time, tested on the last 35 %; targets are ALWAYS the
    true values, so the score measures how imputation quality propagates to prediction.
    Returns MAE pooled over sensors (VWC %)."""
    errs = []
    n = len(truth)
    split = int(n * TRAIN_FRAC)
    for c in truth.columns:
        X = _features(recon[c])
        y = truth[c].shift(-HORIZON)
        ok = X.notna().all(axis=1) & y.notna()
        idx = np.arange(n)
        tr, te = ok.values & (idx < split - HORIZON), ok.values & (idx >= split)
        model = make_pipeline(StandardScaler(), KNeighborsRegressor(n_neighbors=k))
        model.fit(X.values[tr], y.values[tr])
        errs.append(np.abs(model.predict(X.values[te]) - y.values[te]))
    return float(np.mean(np.concatenate(errs)))


def summarise(df: pd.DataFrame, by: list[str], cols=("mae", "rmse", "r2", "forecast_mae")) -> pd.DataFrame:
    cols = [c for c in cols if c in df.columns]
    g = df.groupby(by)[cols].agg(["mean", "std"])
    g.columns = [f"{a}_{b}" for a, b in g.columns]
    g["n_seeds"] = df.groupby(by).size()
    return g.reset_index()
