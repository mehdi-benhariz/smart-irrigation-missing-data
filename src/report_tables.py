"""Write markdown results tables from the CSVs (no hand-typed numbers).
Output: results/reports/results_tables.md"""
from __future__ import annotations

import pandas as pd

from .data_loader import PROJECT_ROOT

MET = PROJECT_ROOT / "results" / "metrics"
OUT = PROJECT_ROOT / "results" / "reports" / "results_tables.md"
ORDER = ["baseline_linear", "ghadiri_dtw_kmeans", "ghadiri_kshape", "kocyigit_mi_mlp",
         "improved_mnr_trc", "ablation_spatial_only"]
NAME = {"baseline_linear": "Baseline – linear interpolation", "ghadiri_dtw_kmeans": "Original O1 – Ghadiri DTW-K-means cluster mean",
        "ghadiri_kshape": "Original O1b – Ghadiri k-Shape cluster mean", "kocyigit_mi_mlp": "Original O2 – Koçyiğit MI top-1 + MLP",
        "improved_mnr_trc": "**Improved – MNR-TRC (ours)**", "ablation_spatial_only": "Ablation – MNR without residual correction"}
PAT = {"mcar": "MCAR (random single hours)", "block": "Block outages (6–72 h bursts)", "outage": "Extended single-sensor outage"}


def pm(m, s):
    return f"{m:.3f} ± {s:.3f}"


def main():
    s = pd.read_csv(MET / "summary_metrics.csv")
    lines = ["# Results tables (auto-generated from results/metrics/*.csv)", "",
             "Mean ± std over seeds 42, 123, 456. Errors in VWC percentage points, computed only at hidden positions.",
             "Outage rows: each seed value is first averaged over the 13 target sensors.", ""]
    for pat in ("mcar", "block", "outage"):
        lines += [f"## {PAT[pat]}", "", "| Method | Rate | MAE | RMSE | R² (per-sensor mean) | 24 h forecast MAE |", "|---|---|---|---|---|---|"]
        for meth in ORDER:
            for rate in (0.1, 0.2, 0.3):
                r = s[(s.pattern == pat) & (s.method == meth) & (s.rate.round(2) == rate)].iloc[0]
                lines.append(f"| {NAME[meth]} | {int(rate*100)} % | {pm(r.mae_mean, r.mae_std)} | {pm(r.rmse_mean, r.rmse_std)} | "
                             f"{pm(r.r2_mean, r.r2_std)} | {pm(r.forecast_mae_mean, r.forecast_mae_std)} |")
        lines.append("")
    base = s[(s.rate == 0)].forecast_mae_mean.iloc[0]
    lines += [f"0 % missing (reference): no hidden values → reconstruction metrics undefined; 24 h-ahead kNN forecast MAE on clean data = **{base:.3f}**.", ""]
    # relative improvement table
    lines += ["## Relative MAE change of MNR-TRC vs each reference (negative = better)", "", "| Pattern | Rate | vs linear | vs Ghadiri DTW | vs Koçyiğit MI+MLP |", "|---|---|---|---|---|"]
    for pat in ("mcar", "block", "outage"):
        for rate in (0.1, 0.2, 0.3):
            g = s[(s.pattern == pat) & (s.rate.round(2) == rate)].set_index("method").mae_mean
            f = lambda ref: f"{100*(g['improved_mnr_trc']-g[ref])/g[ref]:+.1f} %"
            lines.append(f"| {pat} | {int(rate*100)} % | {f('baseline_linear')} | {f('ghadiri_dtw_kmeans')} | {f('kocyigit_mi_mlp')} |")
    lines.append("")
    ho = pd.read_csv(MET / "handover_summary.csv")
    lines += ["## Repository 'handover' protocol on all 13 sensors (last 35 % hidden, causal)", "", "| Method | MAE | RMSE |", "|---|---|---|"]
    for _, r in ho.iterrows():
        lines.append(f"| {r.method} | {pm(r.mae_mean, r.mae_std)} | {pm(r.rmse_mean, r.rmse_std)} |")
    rep = pd.read_csv(MET / "repo_virtual_sensor_reproduction.csv").iloc[0]
    lines += ["", f"Exact re-run of `virtual_sensor.py` (target {rep.target}, neighbour {rep.neighbour}, handover {rep.split_time}, "
              f"{rep.n_hidden} hidden hours): MAE = {rep.mae:.3f}, RMSE = {rep.rmse:.3f}.", ""]
    pt = pd.read_csv(MET / "paired_tests_outage.csv")
    lines += ["## Paired Wilcoxon tests, extended outage (39 pairs = 13 sensors × 3 seeds)", "", "| Rate | MNR-TRC vs | wins / 39 | median ΔMAE | p-value |", "|---|---|---|---|---|"]
    for _, r in pt.iterrows():
        lines.append(f"| {int(r.rate*100)} % | {r.improved_vs} | {r.improved_wins} | {r.median_mae_diff:+.3f} | {r.wilcoxon_p:.2g} |")
    mi = pd.read_csv(MET / "mi_top1_reproduction.csv")
    lines += ["", f"MI top-1 neighbour reproduction: {int(mi.match.sum())}/{len(mi)} targets match the authors' published JIDT graph.", ""]
    c = pd.read_csv(MET / "clustering_selection.csv")
    lines += ["## k selected by silhouette + occupancy (count of runs)", ""]
    for meth, g in c.groupby("method"):
        lines.append(f"- {meth}: " + ", ".join(f"k={k}: {n}" for k, n in g.k.value_counts().sort_index().items()))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n")
    print(OUT.read_text())


if __name__ == "__main__":
    main()
