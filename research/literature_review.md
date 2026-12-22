# Literature review (working notes)

## Problem

Smart irrigation depends on soil moisture and weather IoT streams. Link failures and sensor faults create **missing values** that weaken monitoring and ML-based recommendations.

## Reference line for reproduction

| Source | Contribution | Link |
|--------|--------------|------|
| Ghadiri, N. et al. (2024) | Time-series clustering (K-shape, DTW) to group sensors and **replace missing/redundant** probes; evaluate via downstream moisture forecast MAE | [DOI 10.1109/IUCC65928.2024.00012](https://doi.org/10.1109/IUCC65928.2024.00012), [arXiv:2410.02335](https://arxiv.org/abs/2410.02335) |
| SIMPaCT-clust code | Reference notebooks for clustering + replacement on SIMPaCT-style data | https://github.com/nghadiri/SIMPaCT-clust |
| SIMPaCT project | Real urban-park irrigation sensor network (data access via project, not bundled here) | https://www.simpact-australia.com/ |

## Gap targeted in this repo

Full DTW/K-shape clustering at SIMPaCT scale is heavy for a solo laptop deadline. This project implements a **lightweight cluster-mean imputer** (K-means on sensor correlation profiles) under controlled **MCAR** missingness, then measures **forecast RMSE/MAE** degradation—same evaluation spirit as the reference work, smaller scope.

## Threats to validity

- Synthetic data only; an open 13-sensor SIMPaCT dataset exists (Zenodo, doi:10.5281/zenodo.16811020) but is not used here
- Outages are independent per sensor; simultaneous multi-sensor failures are not modelled
- Clusters are weakly separated because all synthetic sensors are similarly correlated
