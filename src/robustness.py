"""Robustness of MNR-TRC vs linear interpolation over many outage windows and burst masks.

In the main study the outage window depends only on the seed, so the 13 sensors share the
same three windows per rate and the 39 paired differences are not independent. Here the
comparison is repeated over 100 windows and summarised per window and per sensor. Seeds
differ from the test (42, 123, 456) and tuning (7, 8) seeds.

Output: results/metrics/robustness_runs.csv, robustness_summary.csv
"""
from __future__ import annotations

import argparse
import os
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault("OMP_NUM_THREADS", "1")

import pandas as pd
from scipy.stats import wilcoxon
from sklearn.feature_selection import mutual_info_regression

from .baseline import linear_interpolation
from .data_loader import PROJECT_ROOT, load_pivot
from .improved_method import MultiNeighbourResidualImputer
from .missing_data import apply_mask, make_mask
from .original_method import mutual_information_matrix

MET = PROJECT_ROOT / "results" / "metrics"
RATES = (0.10, 0.20, 0.30)
OUTAGE_SEEDS = range(1000, 1100)
BLOCK_SEEDS = range(1000, 1030)


def _target_mi(obs: pd.DataFrame, target: str, seed: int) -> pd.DataFrame:
    """Only the target's row of the MI matrix, which is all a single outage needs."""
    M = pd.DataFrame(0.0, index=[target], columns=obs.columns)
    for s in obs.columns.drop(target):
        ok = obs[[target, s]].dropna()
        M.loc[target, s] = mutual_info_regression(ok[[s]].values, ok[target].values,
                                                  n_neighbors=4, random_state=seed)[0]
    return M


def run(job):
    pattern, rate, seed = job
    df = load_pivot()
    rows = []
    for target in (df.columns if pattern == "outage" else [None]):
        mask = make_mask(df, pattern, rate, seed, target=target)
        obs = apply_mask(df, mask)
        M = _target_mi(obs, target, seed) if target else mutual_information_matrix(obs, seed=seed)
        lin = (linear_interpolation(obs) - df).abs()
        mnr = (MultiNeighbourResidualImputer(seed=seed, mi=M).fit_transform(obs) - df).abs()
        for s in ([target] if target else df.columns):
            m = mask[s]
            rows.append({"pattern": pattern, "rate": rate, "seed": seed, "sensor": s,
                         "mae_linear": lin.loc[m, s].mean(), "mae_mnr_trc": mnr.loc[m, s].mean()})
    return rows


def summarise(r: pd.DataFrame) -> pd.DataFrame:
    out = []
    for (pattern, rate), g in r.groupby(["pattern", "rate"], sort=False):
        w = g.groupby("seed")[["mae_linear", "mae_mnr_trc"]].mean()
        s = g.groupby("sensor")[["mae_linear", "mae_mnr_trc"]].mean()
        out.append({"pattern": pattern, "rate": rate, "n_masks": len(w),
                    "mae_linear": w.mae_linear.mean(), "mae_mnr_trc": w.mae_mnr_trc.mean(),
                    "change_pct": 100 * (w.mae_mnr_trc.mean() / w.mae_linear.mean() - 1),
                    "masks_won": int((w.mae_mnr_trc < w.mae_linear).sum()),
                    "sensors_won": int((s.mae_mnr_trc < s.mae_linear).sum()), "n_sensors": len(s),
                    "runs_won_pct": 100 * (g.mae_mnr_trc < g.mae_linear).mean(),
                    "sensor_wilcoxon_p": wilcoxon(s.mae_mnr_trc, s.mae_linear).pvalue})
    return pd.DataFrame(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    jobs = [("block", r, s) for r in RATES for s in BLOCK_SEEDS]
    jobs += [("outage", r, s) for r in RATES for s in OUTAGE_SEEDS]
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        runs = pd.DataFrame([row for rows in ex.map(run, jobs) for row in rows])
    runs.to_csv(MET / "robustness_runs.csv", index=False)
    summary = summarise(runs)
    summary.to_csv(MET / "robustness_summary.csv", index=False)
    print(summary.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
