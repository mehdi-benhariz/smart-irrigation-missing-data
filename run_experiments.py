#!/usr/bin/env python3
"""End-to-end experiment runner (Phases 2-7).

    python run_experiments.py            # full run (~15-30 min on a laptop, 4 workers)
    python run_experiments.py --quick    # 1 seed, 20 % only (smoke test, ~2 min) -> results/metrics/quick/
    python run_experiments.py --figures-only

Outputs: results/metrics/*.csv, results/figures/*.png, data/processed/*.csv
"""
from __future__ import annotations

import argparse
import json
import os
import time
import warnings
from concurrent.futures import ProcessPoolExecutor

warnings.filterwarnings("ignore")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np
import pandas as pd

from src.baseline import linear_interpolation
from src.data_loader import PROCESSED_DIR, PROJECT_ROOT, RAW_DIR, load_pivot, load_raw
from src.evaluation import downstream_forecast_mae, masked_metrics, summarise
from src.improved_method import MultiNeighbourResidualImputer
from src.missing_data import apply_mask, make_mask
from src.original_method import (ClusterMeanImputer, MIVirtualSensorImputer, make_repo_mlp,
                                 mutual_information_matrix, reproduce_repo_handover, top1_neighbours)
from src.preprocessing import quality_report, raw_to_hourly, validate_pivot

METRICS = PROJECT_ROOT / "results" / "metrics"
SEEDS = (42, 123, 456)
RATES = (0.10, 0.20, 0.30)
PATTERNS = ("mcar", "block", "outage")
METHODS = ("baseline_linear", "ghadiri_dtw_kmeans", "ghadiri_kshape", "kocyigit_mi_mlp",
           "improved_mnr_trc", "ablation_spatial_only")
DEMO_CASES = {("block", 0.20, 42, None), ("outage", 0.30, 42, "SENS0021"), ("mcar", 0.20, 42, None)}


def reconstruct(method: str, obs: pd.DataFrame, seed: int, M: pd.DataFrame):
    info = {}
    if method == "baseline_linear":
        rec = linear_interpolation(obs)
    elif method in ("ghadiri_dtw_kmeans", "ghadiri_kshape"):
        imp = ClusterMeanImputer("dtw" if method.endswith("kmeans") else "kshape", seed=seed)
        rec = imp.fit_transform(obs)
        info = {"k": imp.k_, "labels": imp.labels_, "silhouette": imp.silhouette_}
    elif method == "kocyigit_mi_mlp":
        imp = MIVirtualSensorImputer(seed=seed, mi=M)
        rec = imp.fit_transform(obs)
        info = {"neighbours": imp.neighbours_}
    elif method == "improved_mnr_trc":
        rec = MultiNeighbourResidualImputer(seed=seed, mi=M).fit_transform(obs)
    elif method == "ablation_spatial_only":
        rec = MultiNeighbourResidualImputer(seed=seed, mi=M, residual_correction=False).fit_transform(obs)
    else:
        raise ValueError(method)
    return rec, info


def run_job(job):
    pattern, rate, seed, target = job
    df = load_pivot()
    mask = make_mask(df, pattern, rate, seed, target=target)
    obs = apply_mask(df, mask)
    M = mutual_information_matrix(obs, seed=seed)  # observed data only, shared by O2 and improved
    rows, clusters, recs = [], [], {}
    for method in METHODS:
        t0 = time.time()
        rec, info = reconstruct(method, obs, seed, M)
        m = masked_metrics(df, rec, mask)
        m["forecast_mae"] = downstream_forecast_mae(df, rec)
        rows.append({"pattern": pattern, "rate": rate, "seed": seed, "target": target or "all",
                     "method": method, **m, "runtime_s": round(time.time() - t0, 2)})
        if "k" in info:
            clusters.append({"pattern": pattern, "rate": rate, "seed": seed, "target": target or "all",
                             "method": method, "k": info["k"],
                             "silhouette_by_k": json.dumps({int(k): round(v, 4) for k, v in info["silhouette"].items()}),
                             "labels": json.dumps(info["labels"])})
        if (pattern, rate, seed, target) in DEMO_CASES:
            recs[method] = rec
    if recs:
        tag = f"{pattern}_{int(rate*100)}_{seed}" + (f"_{target}" if target else "")
        mask.astype(int).to_csv(PROCESSED_DIR / f"mask_{tag}.csv")
        for k, v in recs.items():
            v.to_csv(PROCESSED_DIR / f"recon_{tag}_{k}.csv")
    return rows, clusters


def handover_experiment(df: pd.DataFrame) -> pd.DataFrame:
    """Repository protocol (virtual_sensor.py) generalised to all 13 sensors: target hidden
    for the last 35 % (causal: nothing after the handover is used for the target)."""
    edges = pd.read_csv(RAW_DIR / "mi_top1_edges.csv").set_index("target")["source"].to_dict()
    n = len(df); split = int(np.floor(n * 0.65))
    rows = []
    for seed in SEEDS:
        for t in df.columns:
            mask = pd.DataFrame(False, index=df.index, columns=df.columns)
            mask.iloc[split:, df.columns.get_loc(t)] = True
            obs = apply_mask(df, mask)
            M = mutual_information_matrix(obs, seed=seed)
            # repo-exact: authors' published top-1 neighbour, MLP trained on first 65 %
            nb = edges[t]
            mlp = make_repo_mlp(seed).fit(df[[nb]].iloc[:split].values, df[t].iloc[:split].values)
            repo = obs.copy(); repo.loc[mask[t], t] = mlp.predict(df.loc[mask[t], [nb]].values)
            cands = {"baseline_linear": linear_interpolation(obs),  # = last value carried forward
                     "kocyigit_repo_exact": repo,
                     "ghadiri_dtw_kmeans": ClusterMeanImputer("dtw", seed=seed).fit_transform(obs),
                     "improved_mnr_trc": MultiNeighbourResidualImputer(seed=seed, mi=M).fit_transform(obs)}
            for meth, rec in cands.items():
                rows.append({"seed": seed, "target": t, "neighbour_repo": nb, "method": meth,
                             **masked_metrics(df, rec, mask)})
    return pd.DataFrame(rows)


def dataset_facts(df: pd.DataFrame) -> None:
    raw = load_raw()
    kinds = pd.crosstab(raw["sensor"], raw["kind"])
    kinds.to_csv(METRICS / "raw_stream_counts.csv")
    raw_h = raw_to_hourly(raw, "VWC")
    q_raw = quality_report(raw_h); q_raw.to_csv(METRICS / "raw_hourly_quality.csv", index=False)
    q_piv = quality_report(df); q_piv.to_csv(METRICS / "pivot_quality.csv", index=False)
    vw = raw[raw["kind"] == "VWC"].sort_values("datetime")
    cadence = vw.groupby("sensor")["datetime"].apply(lambda s: s.diff().dt.total_seconds().median() / 60)
    facts = {"raw_rows": int(len(raw)), "raw_sensors": sorted(raw["sensor"].unique().tolist()),
             "raw_stream_kinds": sorted(raw["kind"].unique().tolist()),
             "raw_first": str(raw["datetime"].min()), "raw_last": str(raw["datetime"].max()),
             "raw_median_cadence_min": float(cadence.median()),
             "pivot": validate_pivot(df),
             "pivot_sensors": df.columns.tolist(),
             "raw_hourly_missing_pct_max": float(q_raw["missing_pct"].max())}
    (METRICS / "dataset_facts.json").write_text(json.dumps(facts, indent=2))
    df.to_csv(PROCESSED_DIR / "simpact_hourly_vwc.csv")
    # MI reproduction check: our KSG top-1 (full data) vs the authors' JIDT top-1
    M = mutual_information_matrix(df, seed=0)
    ours = top1_neighbours(M)
    edges = pd.read_csv(RAW_DIR / "mi_top1_edges.csv").set_index("target")["source"].to_dict()
    pd.DataFrame([{"target": t, "authors_top1_jidt": edges[t], "ours_top1_sklearn_ksg": ours[t],
                   "match": edges[t] == ours[t]} for t in df.columns]).to_csv(METRICS / "mi_top1_reproduction.csv", index=False)
    M.to_csv(METRICS / "mi_matrix_ours_full_data.csv")
    df.corr().to_csv(METRICS / "pearson_correlation.csv")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--figures-only", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    METRICS.mkdir(parents=True, exist_ok=True); PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df = load_pivot()
    if not a.figures_only:
        t0 = time.time()
        dataset_facts(df)
        rep = reproduce_repo_handover(df)
        pd.DataFrame([{k: v for k, v in rep.items() if k not in ("yhat", "split")}]).to_csv(
            METRICS / "repo_virtual_sensor_reproduction.csv", index=False)
        seeds, rates = ((42,), (0.20,)) if a.quick else (SEEDS, RATES)
        jobs = []
        for p in PATTERNS:
            for r in rates:
                for s in seeds:
                    targets = df.columns if p == "outage" else [None]
                    jobs += [(p, r, s, t) for t in targets]
        rows, clusters = [], []
        with ProcessPoolExecutor(max_workers=a.workers) as ex:
            for i, (r_, c_) in enumerate(ex.map(run_job, jobs), 1):
                rows += r_; clusters += c_
                if i % 10 == 0 or i == len(jobs):
                    print(f"[{i}/{len(jobs)}] jobs done ({time.time()-t0:.0f}s)", flush=True)
        raw = pd.DataFrame(rows)
        # 0 % reference: nothing hidden -> reconstruction metrics undefined, forecast = clean base
        base = downstream_forecast_mae(df, df)
        raw = pd.concat([pd.DataFrame([{"pattern": p, "rate": 0.0, "seed": s, "target": "all", "method": m,
                                        "n_hidden": 0, "mae": np.nan, "rmse": np.nan, "r2": np.nan,
                                        "forecast_mae": base} for p in PATTERNS for s in seeds for m in METHODS]), raw])
        out = METRICS / "quick" if a.quick else METRICS  # quick mode never overwrites the full results
        out.mkdir(parents=True, exist_ok=True)
        raw.to_csv(out / "all_runs_raw.csv", index=False)
        pd.DataFrame(clusters).to_csv(out / "clustering_selection.csv", index=False)
        # per-seed pooled metrics: outage rows are first averaged over the 13 targets
        per_seed = raw.groupby(["pattern", "rate", "seed", "method"])[["mae", "rmse", "r2", "forecast_mae"]].mean().reset_index()
        per_seed.to_csv(out / "per_seed_metrics.csv", index=False)
        summ = summarise(per_seed, ["pattern", "rate", "method"])
        summ.to_csv(out / "summary_metrics.csv", index=False)
        if not a.quick:
            ho = handover_experiment(df)
            ho.to_csv(METRICS / "handover_runs_raw.csv", index=False)
            hs = ho.groupby(["seed", "method"])[["mae", "rmse"]].mean().reset_index()
            summarise(hs, ["method"], cols=("mae", "rmse")).to_csv(METRICS / "handover_summary.csv", index=False)
        print(f"experiments done in {time.time()-t0:.0f}s")
    if a.quick:
        print("quick mode: results in results/metrics/quick/ (figures not regenerated)")
        return
    from src import visualization
    visualization.make_all()


if __name__ == "__main__":
    main()
