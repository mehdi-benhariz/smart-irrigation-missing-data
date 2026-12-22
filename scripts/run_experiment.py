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
N_REPEATS = 20  # independent random masks per missing rate
RIDGE_ALPHA = 1.0
METHODS = {
    "forward_fill": forward_fill,
    "column_mean": column_mean,
    "cluster_mean": cluster_mean_impute,
}


def forecast_all(
    masked_train: pd.DataFrame, masked_test: pd.DataFrame
) -> dict[str, np.ndarray]:
    """Test-period forecasts for every method, given one masked panel."""
    preds = {}
    for name, impute in METHODS.items():
        tr, te = impute(masked_train, masked_test)
        preds[name] = one_step_ridge_forecast(tr, te, TARGET, RIDGE_ALPHA)
    # Reference without a model: repeat the last observed target value.
    _, te = forward_fill(masked_train, masked_test)
    preds["persistence"] = te[TARGET].to_numpy()[:-1]
    return preds


def run_repeats(panel: pd.DataFrame) -> pd.DataFrame:
    """One row per (missing rate, mask repeat, method)."""
    train, test = train_test_split_time(panel, test_fraction=0.2)
    y_true = test[TARGET].to_numpy()[1:]  # true readings, never masked or imputed

    rows: list[dict] = []
    for rate in MISSING_RATES:
        for repeat in range(N_REPEATS):
            # All methods see the same mask within a repeat.
            masked = apply_missing(panel, rate, SEED + 1000 * repeat + int(rate * 100))
            preds = forecast_all(masked.iloc[: len(train)], masked.iloc[len(train) :])

            for name, y_pred in preds.items():
                rows.append(
                    {
                        "missing_rate": rate,
                        "repeat": repeat,
                        "method": name,
                        "mae": mae(y_true, y_pred),
                        "rmse": rmse(y_true, y_pred),
                    }
                )
    return pd.DataFrame(rows)


def summarise(repeats: pd.DataFrame) -> pd.DataFrame:
    return (
        repeats.groupby(["missing_rate", "method"], sort=False)
        .agg(
            mae=("mae", "mean"),
            mae_std=("mae", "std"),
            rmse=("rmse", "mean"),
            rmse_std=("rmse", "std"),
        )
        .reset_index()
    )


def main() -> None:
    out_dir = ROOT / "experiments" / "results"
    fig_dir = ROOT / "figures"
    processed_dir = ROOT / "data" / "processed"
    for d in (out_dir, fig_dir, processed_dir):
        d.mkdir(parents=True, exist_ok=True)

    panel = generate_sensor_panel(seed=SEED)
    panel.to_csv(processed_dir / "synthetic_panel.csv")

    repeats = run_repeats(panel)
    results = summarise(repeats)
    repeats.to_csv(out_dir / "forecast_metrics_repeats.csv", index=False)
    results.to_csv(out_dir / "forecast_metrics.csv", index=False)

    meta = {
        "seed": SEED,
        "target_sensor": TARGET,
        "n_sensors": panel.shape[1],
        "n_hours": len(panel),
        "test_fraction": 0.2,
        "missing_pattern": "MCAR",
        "missing_rates": list(MISSING_RATES),
        "n_mask_repeats": N_REPEATS,
        "ridge_alpha": RIDGE_ALPHA,
        "imputer_fit": "train only",
        "scored_against": "true (unmasked) target readings",
        "task": "one-step-ahead ridge forecast after imputation",
    }
    (out_dir / "run_config.json").write_text(json.dumps(meta, indent=2) + "\n")

    fig, ax = plt.subplots(figsize=(7, 4))
    for name in (*METHODS, "persistence"):
        sub = results[results["method"] == name]
        ax.errorbar(
            sub["missing_rate"],
            sub["rmse"],
            yerr=sub["rmse_std"],
            marker="o",
            capsize=3,
            label=name,
            linestyle="--" if name == "persistence" else "-",
            color="grey" if name == "persistence" else None,
        )
    ax.set_xlabel("Simulated missing rate (MCAR)")
    ax.set_ylabel("Forecast RMSE (true readings)")
    ax.set_title(f"Impact of missing IoT readings on {TARGET} forecast")
    ax.set_ylim(bottom=0)
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(fig_dir / "rmse_vs_missing_rate.png", dpi=150)
    plt.close(fig)

    print("Wrote", out_dir / "forecast_metrics.csv")
    print(results.round(5).to_string(index=False))


if __name__ == "__main__":
    main()
