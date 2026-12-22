# Improving smart irrigation prediction under missing IoT sensor data

**Mehdi Ben Hariz** — supervised by **Mme Olfa Besbes**  
*INSAT / university research project — draft 22 December 2026*

---

## Abstract

Smart irrigation systems depend on continuous soil-moisture measurements from distributed IoT sensors. In practice, readings are lost to link outages and hardware faults, which degrades monitoring and model-based irrigation advice. We study how **missing completely at random (MCAR)** gaps affect a one-step-ahead soil-moisture forecast built from a multivariate sensor panel. On a reproducible synthetic dataset (eight correlated sensors, 90 days hourly), we compare forward-fill, global mean imputation, and a **cluster-mean** strategy inspired by sensor grouping in recent SIMPaCT research. At 30% missingness, column-mean imputation raises forecast RMSE by **39%** (0.019 → 0.026) relative to the intact panel, whereas cluster-mean imputation **reduces** RMSE versus forward-fill and stays near the no-missing baseline (0.017). Results are implemented in an open repository with fixed random seeds. Limitations include synthetic data and simplified clustering versus full K-shape/DTW pipelines.

**Keywords:** smart irrigation, IoT, missing data, imputation, soil moisture, time series.

---

## 1. Introduction

Urban and park-scale irrigation increasingly uses soil-moisture sensor networks to limit water waste while protecting vegetation. Machine-learning models map environmental inputs to moisture or irrigation need, but their inputs are only as reliable as the sensor stream. Missing values are routine: batteries fail, radios drop packets, and maintenance leaves gaps in historical archives.

The research question addressed here is:

> *How much does random sensor loss hurt short-horizon soil-moisture prediction, and can lightweight imputation based on correlated neighbours recover accuracy?*

This aligns with Mme Olfa Besbes’s project scope: laptop-only, public or reproducible data, no physical testbed. We do **not** claim a new irrigation controller; we quantify forecast degradation and compare imputation baselines under controlled missingness.

## 2. Related work

The **SIMPaCT** programme (Bicentennial Park, Sydney) deploys large soil-moisture networks for smart irrigation. Ghadiri *et al.* (2024) optimise the **sensor layer** itself: time-series clustering (K-shape, DTW K-means) groups probes with similar behaviour, then missing or redundant sensors are replaced by cluster mates or robotic sampling paths, scored by downstream moisture-forecast MAE. Open code (`SIMPaCT-clust`) documents the workflow but does not ship the full proprietary dataset.

Our work is a **reduced reproduction in spirit**: we implement correlation-based K-means grouping and cluster-mean imputation, then measure forecast error under MCAR masks at 10–30%, comparable to exploratory settings in the project plan. We defer full DTW/K-shape and robotic path emulation to future work.

## 3. Method

### 3.1 Data

We generate an eight-sensor hourly panel for April–June 2023 using a shared seasonal driver plus sensor-specific autoregressive noise, clipped to volumetric water content 0.12–0.38. The generator (`src/data/synthetic.py`, seed 42) is bundled so experiments run without SIMPaCT credentials. Real SIMPaCT exports can replace `data/raw/` when available.

### 3.2 Missingness

For each rate *p* ∈ {0, 0.1, 0.2, 0.3}, we mask a fraction *p* of readings MCAR independently per cell, holding train/test split fixed (80/20 chronological).

### 3.3 Imputation

1. **Forward-fill** — carry last observation (common IoT default).  
2. **Column mean** — replace NaN with sensor-wide mean (ignores spatial correlation).  
3. **Cluster mean** — K-means (*k*=3) on the Pearson correlation matrix; fill gaps with the mean of cluster mates at time *t*.

### 3.4 Forecast (irrigation proxy)

Target sensor `sm_s00`. After imputation, we fit **Ridge regression** to predict moisture at *t+1* from all sensors at *t*, trained on the first 80% of hours and evaluated on the held-out tail. Metrics: **MAE** and **RMSE** on the test segment.

## 4. Results

Table 1 summarises test RMSE (volumetric water content units).

| Missing rate | Forward-fill | Column mean | Cluster mean |
|-------------:|-------------:|------------:|-------------:|
| 0% | 0.0189 | 0.0189 | 0.0189 |
| 10% | 0.0187 | 0.0229 | **0.0179** |
| 20% | 0.0189 | 0.0247 | **0.0171** |
| 30% | 0.0185 | 0.0262 | **0.0172** |

At 30% missingness, column-mean imputation is worst (RMSE 0.0262). Cluster-mean imputation stays at 0.0172, **below** the no-missing baseline (0.0189) on this synthetic draw—likely because masked noise is smoothed by correlated mates; this should be re-checked on real SIMPaCT data before over-interpreting.

Figure 1 (`figures/rmse_vs_missing_rate.png`) plots RMSE versus missing rate. Forward-fill is flat (MCAR does not create long gaps). Column mean degrades linearly. Cluster mean improves relative to baselines as missingness grows.

## 5. Discussion and limitations

- **Synthetic panel** — correlations are engineered; park data adds spatial heterogeneity and failure modes (block outages) not modelled here.  
- **MCAR only** — contiguous outages may hurt forward-fill more than our experiment shows.  
- **Leakage** — v1 imputation uses statistics from the concatenated train+test window; production systems must fit imputers on training data only.  
- **Simplified clustering** — not K-shape/DTW; citation to Ghadiri *et al.* is methodological inspiration, not a numerical reproduction.

## 6. Conclusion

Missing IoT readings can substantially inflate forecast error when imputation ignores sensor correlation structure. A lightweight cluster-mean approach, motivated by SIMPaCT sensor-optimisation research, mitigates MCAR damage on our synthetic network and is packaged for reproduction (`python scripts/run_experiment.py`). Next steps: authorised SIMPaCT data, block-missingness scenarios, and alignment with the presentation deck delivered for course requirements.

## References

1. Ghadiri, N.; Javadi, B.; Obst, O.; Pfautsch, S. Data Optimization of Machine Learning Models for Smart Irrigation in Urban Parks. *IUCC*, IEEE, 2024. https://doi.org/10.1109/IUCC65928.2024.00012  
2. SIMPaCT-clust repository. https://github.com/nghadiri/SIMPaCT-clust  
3. SIMPaCT project. https://www.simpact-australia.com/

---

*Repository:* `smart-irrigation-missing-data` — see `README.md` for reproduction steps.