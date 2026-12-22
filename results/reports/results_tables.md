# Results tables (auto-generated from results/metrics/*.csv)

Mean ± std over seeds 42, 123, 456. Errors in VWC percentage points, computed only at hidden positions.
Outage rows: each seed value is first averaged over the 13 target sensors.

## MCAR (random single hours)

| Method | Rate | MAE | RMSE | R² (per-sensor mean) | 24 h forecast MAE |
|---|---|---|---|---|---|
| Baseline – linear interpolation | 10 % | 0.049 ± 0.000 | 0.160 ± 0.002 | 0.997 ± 0.001 | 1.439 ± 0.001 |
| Baseline – linear interpolation | 20 % | 0.054 ± 0.001 | 0.181 ± 0.008 | 0.997 ± 0.000 | 1.441 ± 0.003 |
| Baseline – linear interpolation | 30 % | 0.063 ± 0.001 | 0.224 ± 0.009 | 0.995 ± 0.001 | 1.441 ± 0.001 |
| Original O1 – Ghadiri DTW-K-means cluster mean | 10 % | 3.801 ± 0.037 | 5.232 ± 0.024 | -2.584 ± 0.165 | 1.501 ± 0.008 |
| Original O1 – Ghadiri DTW-K-means cluster mean | 20 % | 3.893 ± 0.056 | 5.361 ± 0.087 | -2.906 ± 0.243 | 1.543 ± 0.020 |
| Original O1 – Ghadiri DTW-K-means cluster mean | 30 % | 3.951 ± 0.038 | 5.432 ± 0.055 | -3.012 ± 0.159 | 1.618 ± 0.020 |
| Original O1b – Ghadiri k-Shape cluster mean | 10 % | 6.429 ± 0.792 | 8.384 ± 0.763 | -9.774 ± 3.264 | 1.554 ± 0.031 |
| Original O1b – Ghadiri k-Shape cluster mean | 20 % | 6.537 ± 0.808 | 8.544 ± 0.774 | -10.376 ± 3.019 | 1.665 ± 0.051 |
| Original O1b – Ghadiri k-Shape cluster mean | 30 % | 6.605 ± 0.817 | 8.717 ± 0.853 | -12.281 ± 4.709 | 1.739 ± 0.032 |
| Original O2 – Koçyiğit MI top-1 + MLP | 10 % | 1.294 ± 0.041 | 1.879 ± 0.131 | 0.629 ± 0.033 | 1.440 ± 0.001 |
| Original O2 – Koçyiğit MI top-1 + MLP | 20 % | 1.211 ± 0.099 | 1.882 ± 0.125 | 0.663 ± 0.053 | 1.435 ± 0.007 |
| Original O2 – Koçyiğit MI top-1 + MLP | 30 % | 1.052 ± 0.023 | 1.711 ± 0.073 | 0.709 ± 0.009 | 1.454 ± 0.027 |
| **Improved – MNR-TRC (ours)** | 10 % | 0.071 ± 0.001 | 0.176 ± 0.002 | 0.997 ± 0.001 | 1.440 ± 0.001 |
| **Improved – MNR-TRC (ours)** | 20 % | 0.070 ± 0.001 | 0.182 ± 0.007 | 0.997 ± 0.000 | 1.444 ± 0.006 |
| **Improved – MNR-TRC (ours)** | 30 % | 0.077 ± 0.004 | 0.211 ± 0.013 | 0.996 ± 0.000 | 1.440 ± 0.005 |
| Ablation – MNR without residual correction | 10 % | 0.719 ± 0.009 | 1.024 ± 0.013 | 0.895 ± 0.007 | 1.446 ± 0.004 |
| Ablation – MNR without residual correction | 20 % | 0.725 ± 0.010 | 1.042 ± 0.010 | 0.892 ± 0.001 | 1.450 ± 0.001 |
| Ablation – MNR without residual correction | 30 % | 0.759 ± 0.029 | 1.073 ± 0.044 | 0.882 ± 0.010 | 1.448 ± 0.009 |

## Block outages (6–72 h bursts)

| Method | Rate | MAE | RMSE | R² (per-sensor mean) | 24 h forecast MAE |
|---|---|---|---|---|---|
| Baseline – linear interpolation | 10 % | 0.457 ± 0.143 | 0.883 ± 0.309 | 0.824 ± 0.102 | 1.441 ± 0.025 |
| Baseline – linear interpolation | 20 % | 0.529 ± 0.048 | 1.015 ± 0.125 | 0.852 ± 0.065 | 1.432 ± 0.034 |
| Baseline – linear interpolation | 30 % | 0.530 ± 0.089 | 0.981 ± 0.215 | 0.882 ± 0.048 | 1.431 ± 0.040 |
| Original O1 – Ghadiri DTW-K-means cluster mean | 10 % | 3.539 ± 0.264 | 4.878 ± 0.378 | -5.535 ± 3.252 | 1.635 ± 0.030 |
| Original O1 – Ghadiri DTW-K-means cluster mean | 20 % | 3.687 ± 0.220 | 5.036 ± 0.273 | -4.112 ± 1.959 | 1.824 ± 0.143 |
| Original O1 – Ghadiri DTW-K-means cluster mean | 30 % | 3.951 ± 0.209 | 5.370 ± 0.230 | -3.066 ± 0.773 | 1.974 ± 0.083 |
| Original O1b – Ghadiri k-Shape cluster mean | 10 % | 6.207 ± 0.266 | 7.966 ± 0.466 | -18.753 ± 10.729 | 1.773 ± 0.058 |
| Original O1b – Ghadiri k-Shape cluster mean | 20 % | 6.730 ± 0.681 | 8.794 ± 0.507 | -32.420 ± 23.344 | 1.972 ± 0.186 |
| Original O1b – Ghadiri k-Shape cluster mean | 30 % | 6.692 ± 0.989 | 8.561 ± 1.001 | -13.324 ± 7.052 | 2.239 ± 0.161 |
| Original O2 – Koçyiğit MI top-1 + MLP | 10 % | 1.685 ± 0.317 | 2.309 ± 0.515 | -1.519 ± 1.237 | 1.600 ± 0.071 |
| Original O2 – Koçyiğit MI top-1 + MLP | 20 % | 1.780 ± 0.201 | 2.614 ± 0.445 | 0.064 ± 0.172 | 1.594 ± 0.039 |
| Original O2 – Koçyiğit MI top-1 + MLP | 30 % | 1.523 ± 0.436 | 2.306 ± 0.864 | -0.139 ± 1.185 | 1.639 ± 0.127 |
| **Improved – MNR-TRC (ours)** | 10 % | 0.412 ± 0.061 | 0.721 ± 0.153 | 0.764 ± 0.159 | 1.449 ± 0.011 |
| **Improved – MNR-TRC (ours)** | 20 % | 0.426 ± 0.022 | 0.737 ± 0.093 | 0.919 ± 0.007 | 1.451 ± 0.022 |
| **Improved – MNR-TRC (ours)** | 30 % | 0.461 ± 0.030 | 0.801 ± 0.091 | 0.924 ± 0.021 | 1.437 ± 0.034 |
| Ablation – MNR without residual correction | 10 % | 0.853 ± 0.082 | 1.191 ± 0.135 | 0.319 ± 0.310 | 1.445 ± 0.059 |
| Ablation – MNR without residual correction | 20 % | 0.874 ± 0.076 | 1.226 ± 0.136 | 0.748 ± 0.051 | 1.460 ± 0.034 |
| Ablation – MNR without residual correction | 30 % | 0.949 ± 0.069 | 1.284 ± 0.136 | 0.796 ± 0.019 | 1.506 ± 0.013 |

## Extended single-sensor outage

| Method | Rate | MAE | RMSE | R² (per-sensor mean) | 24 h forecast MAE |
|---|---|---|---|---|---|
| Baseline – linear interpolation | 10 % | 0.618 ± 0.466 | 0.763 ± 0.618 | -0.551 ± 1.272 | 1.439 ± 0.001 |
| Baseline – linear interpolation | 20 % | 1.648 ± 0.498 | 1.984 ± 0.507 | -0.902 ± 1.186 | 1.444 ± 0.005 |
| Baseline – linear interpolation | 30 % | 1.883 ± 0.179 | 2.313 ± 0.254 | -0.312 ± 0.406 | 1.460 ± 0.006 |
| Original O1 – Ghadiri DTW-K-means cluster mean | 10 % | 4.261 ± 0.816 | 4.336 ± 0.756 | -104.327 ± 15.744 | 1.450 ± 0.010 |
| Original O1 – Ghadiri DTW-K-means cluster mean | 20 % | 3.358 ± 0.061 | 3.598 ± 0.155 | -15.213 ± 4.411 | 1.459 ± 0.008 |
| Original O1 – Ghadiri DTW-K-means cluster mean | 30 % | 3.337 ± 0.136 | 3.665 ± 0.214 | -9.263 ± 4.921 | 1.468 ± 0.015 |
| Original O1b – Ghadiri k-Shape cluster mean | 10 % | 5.742 ± 1.092 | 5.806 ± 1.122 | -399.905 ± 153.242 | 1.463 ± 0.012 |
| Original O1b – Ghadiri k-Shape cluster mean | 20 % | 5.696 ± 1.273 | 5.916 ± 1.234 | -114.953 ± 89.495 | 1.475 ± 0.010 |
| Original O1b – Ghadiri k-Shape cluster mean | 30 % | 6.046 ± 1.177 | 6.378 ± 1.097 | -41.633 ± 9.795 | 1.491 ± 0.007 |
| Original O2 – Koçyiğit MI top-1 + MLP | 10 % | 2.172 ± 0.269 | 2.304 ± 0.326 | -135.287 ± 96.027 | 1.449 ± 0.010 |
| Original O2 – Koçyiğit MI top-1 + MLP | 20 % | 2.286 ± 0.257 | 2.560 ± 0.234 | -42.384 ± 63.273 | 1.451 ± 0.009 |
| Original O2 – Koçyiğit MI top-1 + MLP | 30 % | 2.884 ± 0.721 | 3.259 ± 0.734 | -4.479 ± 2.419 | 1.485 ± 0.047 |
| **Improved – MNR-TRC (ours)** | 10 % | 0.480 ± 0.261 | 0.594 ± 0.338 | -2.283 ± 1.654 | 1.439 ± 0.002 |
| **Improved – MNR-TRC (ours)** | 20 % | 1.163 ± 0.103 | 1.446 ± 0.105 | -13.454 ± 18.366 | 1.445 ± 0.007 |
| **Improved – MNR-TRC (ours)** | 30 % | 1.446 ± 0.242 | 1.756 ± 0.256 | -1.685 ± 1.356 | 1.449 ± 0.005 |
| Ablation – MNR without residual correction | 10 % | 0.943 ± 0.061 | 1.057 ± 0.031 | -15.343 ± 15.688 | 1.439 ± 0.002 |
| Ablation – MNR without residual correction | 20 % | 1.573 ± 0.132 | 1.815 ± 0.142 | -25.684 ± 36.363 | 1.447 ± 0.005 |
| Ablation – MNR without residual correction | 30 % | 1.708 ± 0.074 | 2.033 ± 0.107 | -1.765 ± 1.062 | 1.453 ± 0.003 |

0 % missing (reference): no hidden values → reconstruction metrics undefined; 24 h-ahead kNN forecast MAE on clean data = **1.439**.

## Relative MAE change of MNR-TRC vs each reference (negative = better)

| Pattern | Rate | vs linear | vs Ghadiri DTW | vs Koçyiğit MI+MLP |
|---|---|---|---|---|
| mcar | 10 % | +44.4 % | -98.1 % | -94.5 % |
| mcar | 20 % | +31.0 % | -98.2 % | -94.2 % |
| mcar | 30 % | +22.6 % | -98.1 % | -92.7 % |
| block | 10 % | -9.9 % | -88.4 % | -75.5 % |
| block | 20 % | -19.5 % | -88.4 % | -76.1 % |
| block | 30 % | -13.1 % | -88.3 % | -69.7 % |
| outage | 10 % | -22.4 % | -88.7 % | -77.9 % |
| outage | 20 % | -29.4 % | -65.4 % | -49.1 % |
| outage | 30 % | -23.2 % | -56.7 % | -49.9 % |

## Repository 'handover' protocol on all 13 sensors (last 35 % hidden, causal)

| Method | MAE | RMSE |
|---|---|---|
| baseline_linear | 1.887 ± 0.000 | 2.556 ± 0.000 |
| ghadiri_dtw_kmeans | 3.392 ± 0.073 | 3.657 ± 0.062 |
| improved_mnr_trc | 1.625 ± 0.000 | 2.068 ± 0.000 |
| kocyigit_repo_exact | 1.817 ± 0.075 | 2.368 ± 0.115 |

Exact re-run of `virtual_sensor.py` (target SENS0021, neighbour SENS0012, handover 2022-12-26 09:00:00, 535 hidden hours): MAE = 0.597, RMSE = 0.823.

## Paired Wilcoxon tests, extended outage (39 pairs = 13 sensors × 3 seeds)

| Rate | MNR-TRC vs | wins / 39 | median ΔMAE | p-value |
|---|---|---|---|---|
| 10 % | baseline_linear | 23 | -0.072 | 0.15 |
| 10 % | kocyigit_mi_mlp | 37 | -1.296 | 2.5e-11 |
| 10 % | ghadiri_dtw_kmeans | 39 | -2.963 | 3.6e-12 |
| 20 % | baseline_linear | 28 | -0.509 | 0.0041 |
| 20 % | kocyigit_mi_mlp | 32 | -0.756 | 6.2e-07 |
| 20 % | ghadiri_dtw_kmeans | 33 | -2.144 | 5.4e-08 |
| 30 % | baseline_linear | 28 | -0.525 | 0.0028 |
| 30 % | kocyigit_mi_mlp | 34 | -0.906 | 8.9e-08 |
| 30 % | ghadiri_dtw_kmeans | 34 | -1.505 | 1.4e-08 |

MI top-1 neighbour reproduction: 13/13 targets match the authors' published JIDT graph.

## k selected by silhouette + occupancy (count of runs)

- ghadiri_dtw_kmeans: k=2: 132, k=3: 3
- ghadiri_kshape: k=2: 117, k=3: 11, k=4: 5, k=5: 2
