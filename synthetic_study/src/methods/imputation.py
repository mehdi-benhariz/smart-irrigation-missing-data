"""Imputation strategies for missing sensor readings.

Every method takes the masked train and test panels and returns both filled.
Statistics (means, clusters) are fitted on the training panel only, and a gap at
time t is filled using readings from time t or earlier, never from the future.
"""

from __future__ import annotations

import pandas as pd
from sklearn.cluster import KMeans

Panels = tuple[pd.DataFrame, pd.DataFrame]


def _split(filled: pd.DataFrame, train: pd.DataFrame) -> Panels:
    return filled.iloc[: len(train)], filled.iloc[len(train) :]


def forward_fill(train: pd.DataFrame, test: pd.DataFrame) -> Panels:
    """Carry the last observation forward; leading gaps use the train mean."""
    filled = pd.concat([train, test]).ffill().fillna(train.mean())
    return _split(filled, train)


def column_mean(train: pd.DataFrame, test: pd.DataFrame) -> Panels:
    """Replace gaps with each sensor's training mean."""
    means = train.mean()
    return train.fillna(means), test.fillna(means)


def fit_sensor_clusters(
    train: pd.DataFrame, n_clusters: int = 3, seed: int = 42
) -> dict[str, int]:
    """Group sensors by K-means on their training correlation profiles."""
    corr = train.corr(method="pearson", min_periods=50).fillna(0.0)
    km = KMeans(n_clusters=n_clusters, random_state=seed, n_init=10)
    labels = km.fit_predict(corr.to_numpy())
    return {sensor: int(label) for sensor, label in zip(corr.index, labels)}


def cluster_mean_impute(
    train: pd.DataFrame,
    test: pd.DataFrame,
    n_clusters: int = 3,
    seed: int = 42,
) -> Panels:
    """
    Fill each gap with the mean of the observed cluster mates at the same time.

    If no mate is observed, carry the last value forward. A sensor that is alone
    in its cluster falls back to its training mean.

    Simplified analogue of cluster-based replacement discussed in
    Ghadiri et al. (2024) / SIMPaCT-clust (see research/literature_review.md).
    """
    clusters = fit_sensor_clusters(train, n_clusters, seed)
    means = train.mean()
    masked = pd.concat([train, test])
    filled = masked.copy()
    for col in masked.columns:
        mates = [s for s in masked.columns if s != col and clusters[s] == clusters[col]]
        if mates:
            # Use observed mates only, so the result does not depend on column order.
            filled[col] = masked[col].fillna(masked[mates].mean(axis=1)).ffill()
        filled[col] = filled[col].fillna(means[col])
    return _split(filled, train)
