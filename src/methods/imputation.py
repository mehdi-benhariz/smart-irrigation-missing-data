"""Simple imputation strategies for missing sensor readings."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans


def forward_fill(df: pd.DataFrame) -> pd.DataFrame:
    return df.ffill().bfill()


def column_mean(df: pd.DataFrame) -> pd.DataFrame:
    filled = df.copy()
    for col in filled.columns:
        mean = filled[col].mean(skipna=True)
        filled[col] = filled[col].fillna(mean)
    return filled


def cluster_mean_impute(
    df: pd.DataFrame,
    n_clusters: int = 3,
    seed: int = 42,
) -> pd.DataFrame:
    """
    Cluster sensors by correlation profile; fill each gap with cluster mean at t.

    Simplified analogue of cluster-based replacement discussed in
    Ghadiri et al. (2024) / SIMPaCT-clust (see research/literature_review.md).
    """
    corr = df.corr(method="pearson", min_periods=50).fillna(0.0)
    km = KMeans(n_clusters=n_clusters, random_state=seed, n_init=10)
    labels = km.fit_predict(corr.to_numpy())

    sensor_cluster = dict(zip(corr.index, labels))
    filled = df.copy()
    for col in filled.columns:
        c = sensor_cluster[col]
        mates = [s for s, lab in sensor_cluster.items() if lab == c and s != col]
        if not mates:
            filled[col] = filled[col].fillna(filled[col].mean(skipna=True))
            continue
        cluster_mean_series = filled[mates].mean(axis=1, skipna=True)
        filled[col] = filled[col].fillna(cluster_mean_series)
    return filled.ffill().bfill()