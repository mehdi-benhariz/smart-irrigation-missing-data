"""Paired significance tests for the extended-outage scenario (13 targets x 3 seeds = 39 pairs
per rate, identical masks). Output: results/metrics/paired_tests_outage.csv"""
from __future__ import annotations

import pandas as pd
from scipy.stats import wilcoxon

from .data_loader import PROJECT_ROOT

MET = PROJECT_ROOT / "results" / "metrics"


def main():
    r = pd.read_csv(MET / "all_runs_raw.csv")
    r = r[(r.pattern == "outage") & (r.rate > 0)]
    rows = []
    for rate, g in r.groupby("rate"):
        p = g.pivot_table(index=["seed", "target"], columns="method", values="mae")
        for ref in ("baseline_linear", "kocyigit_mi_mlp", "ghadiri_dtw_kmeans"):
            d = p["improved_mnr_trc"] - p[ref]
            stat, pv = wilcoxon(p["improved_mnr_trc"], p[ref])
            rows.append({"rate": rate, "improved_vs": ref, "n_pairs": len(d),
                         "improved_wins": int((d < 0).sum()), "median_mae_diff": float(d.median()),
                         "wilcoxon_p": float(pv)})
    out = pd.DataFrame(rows)
    out.to_csv(MET / "paired_tests_outage.csv", index=False)
    print(out.round(4))


if __name__ == "__main__":
    main()
