"""Hyper-parameter selection for the improved method on VALIDATION seeds only (7, 8).
The reported experiments use different seeds (42, 123, 456), so the test masks are
never seen during tuning.  Output: results/metrics/validation_tuning.csv"""
from __future__ import annotations

import itertools

import pandas as pd

from .data_loader import PROJECT_ROOT, load_pivot
from .evaluation import masked_metrics
from .improved_method import MultiNeighbourResidualImputer
from .missing_data import apply_mask, make_mask
from .original_method import mutual_information_matrix

VAL_SEEDS = (7, 8)
GRID_M = (2, 4, 8)
GRID_ALPHA = (1.0, 10.0, 100.0)


def main(rate: float = 0.2) -> pd.DataFrame:
    df = load_pivot()
    rows = []
    for seed in VAL_SEEDS:
        jobs = [("mcar", None), ("block", None)] + [("outage", t) for t in df.columns]
        for pattern, tgt in jobs:
            mask = make_mask(df, pattern, rate, seed, target=tgt)
            obs = apply_mask(df, mask)
            M = mutual_information_matrix(obs, seed=seed)
            for m, a in itertools.product(GRID_M, GRID_ALPHA):
                rec = MultiNeighbourResidualImputer(n_neighbours=m, alpha=a, mi=M).fit_transform(obs)
                rows.append({"seed": seed, "pattern": pattern, "target": tgt, "m": m, "alpha": a,
                             **masked_metrics(df, rec, mask)})
    r = pd.DataFrame(rows)
    summary = r.groupby(["pattern", "m", "alpha"])["mae"].mean().unstack("pattern")
    summary["mean_over_patterns"] = summary.mean(axis=1)
    out = PROJECT_ROOT / "results" / "metrics" / "validation_tuning.csv"
    summary.reset_index().to_csv(out, index=False)
    print(summary.round(3).sort_values("mean_over_patterns"))
    return summary


if __name__ == "__main__":
    main()
