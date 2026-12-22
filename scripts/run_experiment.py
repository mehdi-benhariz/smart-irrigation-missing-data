#!/usr/bin/env python3
"""
End-to-end experiment: missing sensor data -> imputation -> irrigation proxy forecast.

Usage:
  python scripts/run_experiment.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.missingness import apply_missing
from src.data.synthetic import generate_sensor_panel
from src.evaluation.forecast import one_step_ridge_forecast, train_test_split_time
from src.evaluation.metrics import mae, rmse
from src.methods.imputation import cluster_mean_impute, column_mean, forward_fill

SEED = 42
TARGET = "sm_s00"
MISSING_RATES = (0.0, 0.1, 0.2, 0.3)
METHODS = {
    "forward_fill": forward_fill,
    "column_mean": column_mean,
    "cluster_mean": cluster_mean_impute,
}


def main() -> None:
    out_dir = ROOT / "experiments" / "results"
    fig_dir = ROOT / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)
    fig_dir.mkdir(parents=True, exist_ok=True)

    panel = generate_sensor_panel(seed=SEED)
    panel.to_csv(ROOT / "data" / "processed" / "synthetic_panel.csv")
    train, test = train_test_split_time(panel, test_fraction=0.2)

    rows: list[dict] = []
    for rate in MISSING_RATES:
        masked_train = apply_missing(train, rate, SEED + int(rate * 1000))
        masked_test = apply_missing(test, rate, SEED + 1 + int(rate * 1000))
        masked = pd.concat([masked_train, masked_test])

        for name, fn in METHODS.items():
            imputed = fn(masked)
            tr_imp = imputed.loc[train.index]
            te_imp = imputed.loc[test.index]
            y_true, y_pred = one_step_ridge_forecast(
                imputed, TARGET, tr_imp, te_imp, seed=SEED
            )
            rows.append(
                {
                    "missing_rate": rate,
                    "method": name,
                    "mae": mae(y_true, y_pred),
                    "rmse": rmse(y_true, y_pred),
                }
            )

    results = pd.DataFrame(rows)
    results.to_csv(out_dir / "forecast_metrics.csv", index=False)

    meta = {
        "seed": SEED,
        "target_sensor": TARGET,
        "n_sensors": panel.shape[1],
        "n_hours": len(panel),
        "missing_pattern": "MCAR",
        "task": "one-step-ahead ridge forecast after imputation",
    }
    (out_dir / "run_config.json").write_text(json.dumps(meta, indent=2))

    # Plot: RMSE vs missing rate per method
    fig, ax = plt.subplots(figsize=(7, 4))
    for name in METHODS:
        sub = results[results["method"] == name]
        ax.plot(sub["missing_rate"], sub["rmse"], marker="o", label=name)
    ax.set_xlabel("Simulated missing rate (MCAR)")
    ax.set_ylabel("Forecast RMSE")
    ax.set_title(f"Impact of missing IoT readings on {TARGET} forecast")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(fig_dir / "rmse_vs_missing_rate.png", dpi=150)
    plt.close(fig)

    print("Wrote", out_dir / "forecast_metrics.csv")
    print(results.to_string(index=False))


if __name__ == "__main__":
    main()