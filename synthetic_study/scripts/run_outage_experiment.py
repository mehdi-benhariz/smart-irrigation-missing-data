#!/usr/bin/env python3
"""
Outage experiment: same missing share, increasingly long contiguous gaps.

Usage:
  python scripts/run_outage_experiment.py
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

from scripts.run_experiment import METHODS, RIDGE_ALPHA, SEED, TARGET, forecast_all
from src.data.missingness import apply_outages
from src.data.synthetic import generate_sensor_panel
from src.evaluation.forecast import train_test_split_time
from src.evaluation.metrics import mae, rmse

MISSING_RATE = 0.2
OUTAGE_HOURS = (1, 6, 24, 72, 168)
N_REPEATS = 100  # more than the MCAR run: long outages are few per panel


def run_repeats(panel: pd.DataFrame, n_repeats: int = N_REPEATS) -> pd.DataFrame:
    """One row per (outage length, mask repeat, method)."""
    train, test = train_test_split_time(panel, test_fraction=0.2)
    y_true = test[TARGET].to_numpy()[1:]

    rows: list[dict] = []
    for hours in OUTAGE_HOURS:
        for repeat in range(n_repeats):
            masked = apply_outages(
                panel, MISSING_RATE, hours, SEED + 1000 * repeat + hours
            )
            masked_test = masked.iloc[len(train) :]
            # Forecast hours at which the target sensor itself is down.
            down = masked_test[TARGET].isna().to_numpy()[:-1]
            for name, y_pred in forecast_all(
                masked.iloc[: len(train)], masked_test
            ).items():
                rows.append(
                    {
                        "outage_hours": hours,
                        "repeat": repeat,
                        "method": name,
                        "missing_share": masked.isna().to_numpy().mean(),
                        "mae": mae(y_true, y_pred),
                        "rmse": rmse(y_true, y_pred),
                        "n_down": int(down.sum()),
                        "sse_down": float(((y_true - y_pred)[down] ** 2).sum()),
                    }
                )
    return pd.DataFrame(rows)


def summarise(repeats: pd.DataFrame) -> pd.DataFrame:
    out = (
        repeats.groupby(["outage_hours", "method"], sort=False)
        .agg(
            missing_share=("missing_share", "mean"),
            mae=("mae", "mean"),
            mae_std=("mae", "std"),
            rmse=("rmse", "mean"),
            rmse_std=("rmse", "std"),
            n_down=("n_down", "sum"),
            sse_down=("sse_down", "sum"),
        )
        .reset_index()
    )
    # Pooled over repeats, since some masks have no target outage in the test period.
    out["rmse_target_down"] = np.sqrt(out.pop("sse_down") / out.pop("n_down"))
    return out


def main() -> None:
    out_dir = ROOT / "experiments" / "results"
    repeats = run_repeats(generate_sensor_panel(seed=SEED))
    results = summarise(repeats)
    repeats.to_csv(out_dir / "outage_metrics_repeats.csv", index=False)
    results.to_csv(out_dir / "outage_metrics.csv", index=False)
    meta = {
        "seed": SEED,
        "target_sensor": TARGET,
        "missing_pattern": "contiguous outages, independent per sensor",
        "expected_missing_rate": MISSING_RATE,
        "outage_hours": list(OUTAGE_HOURS),
        "n_mask_repeats": N_REPEATS,
        "ridge_alpha": RIDGE_ALPHA,
        "imputer_fit": "train only",
        "scored_against": "true (unmasked) target readings",
    }
    (out_dir / "outage_run_config.json").write_text(json.dumps(meta, indent=2) + "\n")

    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    panels = (("rmse", "All test hours"), ("rmse_target_down", "Hours when target sensor is down"))
    for ax, (metric, title) in zip(axes, panels):
        for name in (*METHODS, "persistence"):
            sub = results[results["method"] == name]
            ax.plot(
                range(len(OUTAGE_HOURS)),
                sub[metric],
                marker="o",
                label=name,
                linestyle="--" if name == "persistence" else "-",
                color="grey" if name == "persistence" else None,
            )
        ax.set_xticks(range(len(OUTAGE_HOURS)), [str(h) for h in OUTAGE_HOURS])
        ax.set_xlabel("Outage length (hours)")
        ax.set_title(title)
        ax.grid(True, alpha=0.3)
    axes[0].set_ylabel("Forecast RMSE (true readings)")
    axes[0].set_ylim(bottom=0)
    axes[0].legend()
    fig.suptitle(f"Sensor outages at {MISSING_RATE:.0%} missing readings, {TARGET} forecast")
    fig.tight_layout()
    fig.savefig(ROOT / "figures" / "rmse_vs_outage_length.png", dpi=150)
    plt.close(fig)

    print("Wrote", out_dir / "outage_metrics.csv")
    print(results.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
