# Literature review

## Problem

Smart irrigation depends on soil-moisture sensors. Device and communication failures create gaps that weaken forecasts and irrigation decisions.

## Main sources

| Source | Method | Evaluation | Limits for this project |
|---|---|---|---|
| Ghadiri *et al.* (2024), [doi](https://doi.org/10.1109/IUCC65928.2024.00012), [arXiv](https://arxiv.org/abs/2410.02335), [code](https://github.com/nghadiri/SIMPaCT-clust) | DTW-K-means and k-Shape clustering; a missing sensor is replaced by its cluster mean | MAE of the SIMPaCT forecast model: −5.4% in one case, +10.3% to +64.9% in three | Full sensor dataset not public; mean of absolute levels |
| Koçyiğit *et al.* (2025), [arXiv](https://arxiv.org/abs/2508.11700), [data and code](https://doi.org/10.5281/zenodo.16811020) | Best neighbour by mutual information, then a small neural network ("virtual sensor") | Figure only, no error reported for the virtual sensor | Depends on one neighbour |

## Gap addressed

Neither method uses the failed sensor's own readings around the gap. MNR-TRC combines several neighbours with a correction based on those readings.

## Supporting references

- k-Shape clustering: Paparrizos and Gravano (2015)
- Mutual information estimator: Kraskov *et al.* (2004)
- Silhouette score: Rousseeuw (1987)
- tslearn: Tavenard *et al.* (2020)
