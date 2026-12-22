"""Reproductions of the two "original" approaches tied to the SIMPaCT dataset.

O1  Ghadiri et al. (2024, IEEE IUCC) - cluster sensors' time series with DTW-based
    K-means (or k-Shape), choose k with the silhouette score + cluster occupancy, and
    replace a missing sensor by the *average of the other members of its cluster*
    (Sec. III-F of the paper).  This is our re-implementation from the paper text
    (tslearn). The authors' notebooks are at github.com/nghadiri/SIMPaCT-clust (GPL-3.0;
    not used here), but their 202-sensor dataset is not public.

O2  Kocyigit et al. (2025, arXiv:2508.11700) - the method actually shipped in the
    ``simpact-demo-data`` repository / Zenodo record: pairwise mutual information
    (KSG k-NN estimator) -> keep the top-1 most informative neighbour -> train a small
    MLP (1 hidden layer, 10 ReLU) mapping neighbour -> target -> "virtual sensor".
    The MLP hyper-parameters are copied verbatim from ``code/virtual_sensor.py``.
    MI is estimated with scikit-learn's KSG estimator instead of JIDT (Java).
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.feature_selection import mutual_info_regression
from sklearn.neural_network import MLPRegressor
from tslearn.clustering import KShape, TimeSeriesKMeans, silhouette_score
from tslearn.preprocessing import TimeSeriesScalerMeanVariance

from .baseline import linear_interpolation

# ----------------------------------------------------------------- O1: clustering


def _cluster_input(observed: pd.DataFrame, agg_hours: int) -> np.ndarray:
    """Observed values only: gaps bridged by linear interpolation, then block-averaged
    (``agg_hours``) to keep DTW tractable. Shape (n_sensors, T, 1)."""
    filled = linear_interpolation(observed)
    if agg_hours > 1:
        filled = filled.resample(f"{agg_hours}h").mean()
    return filled.T.values[:, :, None]


def _occupancy_ok(labels: np.ndarray, k: int) -> bool:
    counts = np.bincount(labels, minlength=k)
    return bool((counts > 0).all() and (counts == 1).sum() <= 1)


def cluster_sensors(observed: pd.DataFrame, method: str = "dtw", k_range=range(2, 7),
                    seed: int = 0, agg_hours: int = 6) -> tuple[dict[str, int], int, dict[int, float]]:
    """Cluster sensors. Returns (labels by sensor, chosen k, silhouette by k).

    k selection follows the paper: maximise the silhouette score but reject
    solutions with empty clusters / poor occupancy (here: >1 singleton).
    """
    X = _cluster_input(observed, agg_hours)
    metric = "dtw"
    if method == "kshape":
        X = TimeSeriesScalerMeanVariance().fit_transform(X)
        metric = "euclidean"  # SBD not exposed; z-normalised euclidean used for silhouette
    scores, sols = {}, {}
    for k in k_range:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            if method == "dtw":
                model = TimeSeriesKMeans(n_clusters=k, metric="dtw", max_iter=20, random_state=seed, n_init=1)
            else:
                model = KShape(n_clusters=k, max_iter=50, random_state=seed, n_init=1)
            labels = model.fit_predict(X)
        if len(np.unique(labels)) < 2:
            continue
        s = float(silhouette_score(X, labels, metric=metric))
        scores[k] = s
        sols[k] = labels
    valid = [k for k in scores if _occupancy_ok(sols[k], k)] or list(scores)
    best = max(valid, key=lambda k: scores[k])
    return dict(zip(observed.columns, sols[best].tolist())), best, scores


def cluster_mean_impute(observed: pd.DataFrame, labels: dict[str, int]) -> pd.DataFrame:
    """Replace each hidden value by the mean of the *other* cluster members observed at
    the same timestamp (raw VWC, no rescaling - as described in the paper).
    Fallback when no member is available (singleton cluster or all members missing):
    linear interpolation."""
    out = observed.copy()
    fallback = linear_interpolation(observed)
    for c in observed.columns:
        members = [m for m in observed.columns if m != c and labels[m] == labels[c]]
        miss = observed[c].isna()
        if not miss.any():
            continue
        est = observed[members].mean(axis=1) if members else pd.Series(np.nan, index=observed.index)
        fill = est.where(est.notna(), fallback[c])
        out.loc[miss, c] = fill[miss]
    return out


class ClusterMeanImputer:
    """O1 - Ghadiri et al. (2024) cluster-based sensor replacement."""

    def __init__(self, method: str = "dtw", seed: int = 0, agg_hours: int = 6):
        self.method, self.seed, self.agg_hours = method, seed, agg_hours
        self.labels_, self.k_, self.silhouette_ = None, None, None

    def fit_transform(self, observed: pd.DataFrame) -> pd.DataFrame:
        self.labels_, self.k_, self.silhouette_ = cluster_sensors(
            observed, self.method, seed=self.seed, agg_hours=self.agg_hours)
        return cluster_mean_impute(observed, self.labels_)


# ------------------------------------------------------- O2: MI + MLP virtual sensor


def mutual_information_matrix(observed: pd.DataFrame, n_neighbors: int = 4, seed: int = 0) -> pd.DataFrame:
    """Pairwise MI (nats) on jointly observed hours with the KSG k-NN estimator.
    ``M.loc[target, source]`` = I(target; source)."""
    cols = list(observed.columns)
    M = pd.DataFrame(0.0, index=cols, columns=cols)
    for t in cols:
        for s in cols:
            if s == t:
                continue
            ok = observed[[t, s]].dropna()
            M.loc[t, s] = float(mutual_info_regression(ok[[s]].values, ok[t].values,
                                                       n_neighbors=n_neighbors, random_state=seed)[0])
    return M


def top1_neighbours(M: pd.DataFrame) -> dict[str, str]:
    return {t: M.loc[t].drop(t).idxmax() for t in M.index}


def make_repo_mlp(seed: int) -> MLPRegressor:
    """Hyper-parameters copied from simpact-demo-data/code/virtual_sensor.py."""
    return MLPRegressor(hidden_layer_sizes=(10,), activation="relu", solver="adam",
                        random_state=seed, max_iter=4000, early_stopping=True,
                        n_iter_no_change=20, tol=1e-5)


class MIVirtualSensorImputer:
    """O2 - Kocyigit et al. (2025) / simpact-demo-data virtual sensor.

    For every sensor with hidden values: neighbour = top-1 MI sensor (MI estimated on
    the observed data only), MLP trained on hours where both are observed, prediction
    at hidden hours where the neighbour is observed; otherwise linear interpolation.
    """

    def __init__(self, seed: int = 0, mi: pd.DataFrame | None = None):
        self.seed, self.mi = seed, mi
        self.neighbours_ = None

    def fit_transform(self, observed: pd.DataFrame) -> pd.DataFrame:
        M = self.mi if self.mi is not None else mutual_information_matrix(observed, seed=self.seed)
        self.neighbours_ = top1_neighbours(M)
        out = observed.copy()
        fallback = linear_interpolation(observed)
        for t in observed.columns:
            miss = observed[t].isna()
            if not miss.any():
                continue
            nb = self.neighbours_[t]
            train = observed[[t, nb]].dropna()
            mlp = make_repo_mlp(self.seed).fit(train[[nb]].values, train[t].values)
            pred = pd.Series(np.nan, index=observed.index)
            have_nb = observed[nb].notna()
            pred[have_nb] = mlp.predict(observed.loc[have_nb, [nb]].values)
            fill = pred.where(pred.notna(), fallback[t])
            out.loc[miss, t] = fill[miss]
        return out


def reproduce_repo_handover(df: pd.DataFrame, target: str = "SENS0021", neighbour: str = "SENS0012",
                            pred_frac: float = 0.35, seed: int = 42) -> dict:
    """Exact re-run of simpact-demo-data/code/virtual_sensor.py (Fig. 2 of Kocyigit et al.):
    train on the first 65 %, virtual sensor on the last 35 %. Returns errors on the
    hidden 35 % (the repo itself only plots, it reports no number)."""
    n = len(df)
    split = int(np.floor(n * (1.0 - pred_frac)))
    mlp = make_repo_mlp(seed).fit(df[[neighbour]].iloc[:split].values, df[target].iloc[:split].values)
    yhat = mlp.predict(df[[neighbour]].values)
    y = df[target].values
    err = yhat[split:] - y[split:]
    return {"target": target, "neighbour": neighbour, "split_time": str(df.index[split]),
            "n_hidden": int(n - split), "mae": float(np.mean(np.abs(err))),
            "rmse": float(np.sqrt(np.mean(err ** 2))), "yhat": yhat, "split": split}
