"""Proposed improvement: multi-neighbour regression + temporal residual correction (MNR-TRC).

Limitations of the originals that this targets
---------------------------------------------
* O1 (cluster mean) averages *raw* VWC of cluster members: sensors at different
  depths/soils have very different levels (11 % vs 37 % here), so the mean is biased,
  and with few sensors clusters are small or singletons.
* O2 (MI top-1 + MLP) depends on a single neighbour: if that neighbour is also missing,
  or drifts, the virtual sensor fails; it also ignores the target's own observed
  values right before/after the gap.

Method (per target sensor, offline reconstruction)
--------------------------------------------------
1. Rank the other sensors by mutual information with the target (observed hours only)
   and keep the top ``m`` (default 8; m and alpha=100 chosen on validation seeds 7, 8 -
   see src/tuning.py, never on the reported test seeds).
2. Neighbour gaps are bridged with linear interpolation of the *neighbour's own*
   observed values (no hidden ground truth is used anywhere).
3. Spatial model: standardised Ridge regression  y_target(t) ~ neighbours(t), trained
   on hours where the target is observed -> estimate S(t) for all hours.
   (Learns per-sensor offsets/scales, unlike the cluster mean.)
4. Temporal residual correction: residual e(t) = y(t) - S(t) is known at observed hours;
   inside each gap it is linearly interpolated between the gap edges (held constant
   when the gap touches the series end).  Final estimate = S(t) + e_interp(t).
   Short gaps therefore behave like a level-corrected interpolation, long outages like
   a bias-corrected multi-sensor virtual sensor.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .baseline import linear_interpolation
from .original_method import mutual_information_matrix


class MultiNeighbourResidualImputer:
    def __init__(self, n_neighbours: int = 8, alpha: float = 100.0, residual_correction: bool = True,
                 seed: int = 0, mi: pd.DataFrame | None = None):
        self.m, self.alpha, self.residual_correction = n_neighbours, alpha, residual_correction
        self.seed, self.mi = seed, mi
        self.neighbours_: dict[str, list[str]] = {}

    def fit_transform(self, observed: pd.DataFrame) -> pd.DataFrame:
        M = self.mi if self.mi is not None else mutual_information_matrix(observed, seed=self.seed)
        filled_nb = linear_interpolation(observed)  # observed-only bridging for features
        out = observed.copy()
        for t in observed.columns:
            miss = observed[t].isna()
            if not miss.any():
                continue
            nbs = M.loc[t].drop(t).sort_values(ascending=False).index[: self.m].tolist()
            self.neighbours_[t] = nbs
            X = filled_nb[nbs].values
            obs = ~miss.values
            model = make_pipeline(StandardScaler(), Ridge(alpha=self.alpha))
            model.fit(X[obs], observed[t].values[obs])
            S = pd.Series(model.predict(X), index=observed.index)
            if self.residual_correction:
                resid = (observed[t] - S)  # NaN at hidden hours
                resid = resid.interpolate(method="linear", limit_direction="both").ffill().bfill()
                est = S + resid
            else:
                est = S
            out.loc[miss, t] = est[miss]
        return out
