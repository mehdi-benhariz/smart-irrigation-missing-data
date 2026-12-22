# Supporting study: imputation and outage length on synthetic data

> Supporting material for the main article, [`report/scientific_article.md`](../report/scientific_article.md). Paths and commands below are relative to `synthetic_study/`.

**Mehdi Ben Hariz** — supervised by **Mme Olfa Besbes**  
*ISSATSO, University of Sousse — Master 2 Intelligent Pervasive Systems — draft 22 December 2026*

---

## Abstract

Smart irrigation systems depend on continuous soil-moisture measurements from distributed IoT sensors. In practice, readings are lost to link outages and hardware faults, which degrades monitoring and model-based irrigation advice. We study how **missing completely at random (MCAR)** gaps and **contiguous sensor outages** affect a one-step-ahead soil-moisture forecast built from a multivariate sensor panel. On a reproducible synthetic dataset (eight correlated sensors, 90 days hourly), we compare forward-fill, column-mean imputation, and a **cluster-mean** strategy inspired by sensor grouping in SIMPaCT research. Imputers are fitted on training data only, and forecasts are scored against the true readings over repeated random masks. At 30% MCAR missingness, forecast RMSE rises from 0.0082 to 0.0095 with forward-fill (+16%), 0.0143 with cluster-mean (+74%), and 0.0254 with column-mean (+210%). With 20% of readings missing in outages of increasing length, forward-fill is best up to one day, the two methods are similar at three days, and cluster-mean is better at one week (0.0133 versus 0.0163). The best imputation method therefore **depends on outage length**. Limitations include synthetic data and simplified clustering compared with K-shape/DTW pipelines.

**Keywords:** smart irrigation, IoT, missing data, imputation, soil moisture, time series.

---

## 1. Introduction

Urban and park-scale irrigation increasingly uses soil-moisture sensor networks to limit water waste while protecting vegetation. Machine-learning models map environmental inputs to moisture or irrigation need, but their inputs are only as reliable as the sensor stream. Missing values are routine: batteries fail, radios drop packets, and maintenance leaves gaps in historical archives.

The research question addressed here is:

> *How much does random sensor loss hurt short-horizon soil-moisture prediction, and can lightweight imputation based on correlated neighbours recover accuracy?*

This aligns with Mme Olfa Besbes’s project scope: laptop-only, public or reproducible data, no physical testbed. We do **not** claim a new irrigation controller; we quantify forecast degradation and compare imputation baselines under controlled missingness.

## 2. Related work

The **SIMPaCT** programme (Bicentennial Park, Sydney) deploys large soil-moisture networks for smart irrigation. Ghadiri *et al.* (2024) optimise the **sensor layer** itself: time-series clustering (K-shape, DTW K-means) groups probes with similar behaviour, then missing or redundant sensors are replaced by cluster mates or robotic sampling paths, scored by downstream moisture-forecast MAE. Open code (`SIMPaCT-clust`) documents the workflow but does not include the full dataset.

Our work is a **reduced reproduction in spirit**: we implement correlation-based K-means grouping and cluster-mean imputation, then measure forecast error under MCAR masks at 10–30%, comparable to exploratory settings in the project plan. We defer full DTW/K-shape and robotic path emulation to future work.

## 3. Method

### 3.1 Data

We generate an eight-sensor hourly panel for April–June 2023 using a shared seasonal driver plus sensor-specific autoregressive noise, clipped to volumetric water content 0.12–0.38. The generator (`src/data/synthetic.py`, seed 42) is bundled so experiments run without SIMPaCT credentials. A 13-sensor SIMPaCT dataset has been published openly [4]; it is used in the main article.

### 3.2 Missingness

For each rate *p* ∈ {0, 0.1, 0.2, 0.3}, each reading is masked independently with probability *p* (MCAR), in both the training and test periods. The train/test split is fixed (80/20 chronological). Each rate is repeated with 20 independent masks, and all methods see the same mask within a repeat.

In a second experiment we hold the expected missing share at 20% and vary the **outage length**: 1, 6, 24, 72 or 168 hours. Each sensor fails independently, with outages of fixed length separated by random working periods. Long outages are few in any one panel, so each length is repeated with 100 masks.

### 3.3 Imputation

1. **Forward-fill** — carry the last observation forward (a simple, common baseline).
2. **Column mean** — replace gaps with the sensor's training mean (ignores time and spatial correlation).
3. **Cluster mean** — K-means (*k*=3) on the training-period Pearson correlation matrix; fill gaps with the mean of the observed cluster mates at time *t*. If no mate is observed, the last value is carried forward; a sensor alone in its cluster uses its training mean.

Means and clusters are fitted on the **training period only**, and no fill uses readings from after the gap.

### 3.4 Forecast (irrigation proxy)

The target is sensor `sm_s00`. After imputation, we fit **ridge regression** (α = 1, inputs standardised with training statistics) to predict moisture at *t+1* from all eight sensors at *t*, including the target sensor itself. The model is trained on the first 80% of hours, using imputed values for both inputs and training targets, and evaluated on the held-out tail.

We report **MAE** and **RMSE** against the **true, unmasked** test readings. Scoring against imputed readings would reward methods that smooth the evaluation target. As a reference without a trained model, we include **persistence**: the forecast for *t+1* is the last observed target value.

## 4. Results

### 4.1 Random missing readings

Table 1 gives test RMSE in volumetric water content units (mean ± standard deviation over 20 masks).

**Table 1.** One-step-ahead forecast RMSE by missing rate and imputation method.

| Missing rate | Forward-fill | Column mean | Cluster mean | Persistence (reference) |
|---:|---:|---:|---:|---:|
| 0% | 0.0082 | 0.0082 | 0.0082 | 0.0083 |
| 10% | **0.0086 ± 0.0002** | 0.0161 ± 0.0008 | 0.0098 ± 0.0003 | 0.0088 ± 0.0002 |
| 20% | **0.0090 ± 0.0002** | 0.0207 ± 0.0006 | 0.0122 ± 0.0026 | 0.0093 ± 0.0002 |
| 30% | **0.0095 ± 0.0004** | 0.0254 ± 0.0007 | 0.0143 ± 0.0034 | 0.0098 ± 0.0004 |

At 30% missingness, RMSE increases by 16% with forward-fill, 74% with cluster-mean and 210% with column-mean, relative to the intact panel. Forward-fill has a lower RMSE than cluster-mean in all 20 masks at every non-zero missing rate. Cluster-mean lies between the other two methods, and its variability grows with the missing rate.

The ridge forecast with forward-fill is only slightly better than persistence (about 2–3% lower RMSE), so most of the predictable signal at this horizon comes from the target sensor's own latest reading.

![Figure 1. Forecast RMSE versus missing rate; error bars show one standard deviation over 20 masks.](figures/rmse_vs_missing_rate.png)

**Figure 1.** Forecast RMSE versus missing rate (mean ± one standard deviation over 20 masks).

### 4.2 Contiguous outages

**Table 2.** Forecast RMSE over all test hours at 20% missing readings (mean ± standard deviation over 100 masks).

| Outage length | Forward-fill | Column mean | Cluster mean | Persistence (reference) |
|---:|---:|---:|---:|---:|
| 1 h | 0.0088 ± 0.0002 | 0.0219 ± 0.0006 | 0.0118 ± 0.0011 | 0.0090 ± 0.0002 |
| 6 h | 0.0102 ± 0.0007 | 0.0218 ± 0.0028 | 0.0120 ± 0.0031 | 0.0106 ± 0.0008 |
| 24 h | 0.0116 ± 0.0020 | 0.0224 ± 0.0059 | 0.0135 ± 0.0052 | 0.0121 ± 0.0022 |
| 72 h | 0.0140 ± 0.0053 | 0.0217 ± 0.0100 | 0.0138 ± 0.0070 | 0.0147 ± 0.0059 |
| 168 h | 0.0163 ± 0.0087 | 0.0215 ± 0.0142 | 0.0133 ± 0.0081 | 0.0170 ± 0.0094 |

Column-mean error stays roughly constant because the missing share does not change. Forward-fill error almost doubles between 1-hour and 168-hour outages, while cluster-mean changes little. Forward-fill has the lower RMSE in 100, 90, 61, 41 and 28 of the 100 masks at 1, 6, 24, 72 and 168 hours respectively. At 72 hours the average difference is well within its uncertainty, so we do not identify a winner there.

**Table 3.** Forecast RMSE only for hours when the target sensor itself is down, pooled over the 100 masks.

| Outage length | Forward-fill | Column mean | Cluster mean | Persistence (reference) |
|---:|---:|---:|---:|---:|
| 1 h | 0.0110 | 0.0287 | 0.0183 | 0.0114 |
| 6 h | 0.0158 | 0.0461 | 0.0222 | 0.0169 |
| 24 h | 0.0206 | 0.0489 | 0.0277 | 0.0218 |
| 72 h | 0.0280 | 0.0483 | 0.0290 | 0.0299 |
| 168 h | 0.0362 | 0.0525 | 0.0292 | 0.0382 |

The same pattern appears when the target sensor is down: forward-fill degrades steadily as its last reading ages, whereas cluster-mean levels off after about one day and is better at one week.

![Figure 2. Forecast RMSE versus outage length at 20% missing readings.](figures/rmse_vs_outage_length.png)

**Figure 2.** Forecast RMSE versus outage length, over all test hours (left) and only while the target sensor is down (right).

## 5. Discussion and limitations

**Interpretation.** Under MCAR masking most gaps last only one or two hours, and hourly soil moisture changes slowly, so the last reading is a good substitute for a missing one. Cluster mates track the shared trend but have their own offset and noise, which cluster-mean imputation passes into the target sensor's history. All sensors in this panel are similarly correlated, so the clusters are weakly separated and can change from mask to mask; this probably contributes to the method's variability. During long outages the balance changes: the last reading becomes stale, while neighbouring sensors keep following the current trend. A practical rule suggested by these results is to carry the last value forward for short gaps and switch to neighbouring sensors for multi-day outages. The exact switching point depends on how quickly moisture changes and should be estimated on real data.

**Limitations.**

- **Synthetic panel** — correlations are engineered, and only one generated panel is reported; park data adds spatial heterogeneity and real failure modes.
- **Idealised outages** — each sensor fails independently and all outages in a run have the same length. A gateway failure that silences several sensors at once would weaken cluster-mean, and is not modelled.
- **Uncertainty at long outages** — the test period is only 18 days, so results at 72 and 168 hours vary strongly between masks.
- **Simplified clustering** — correlation-based K-means with a fixed *k*, not K-shape/DTW; the work of Ghadiri *et al.* is methodological inspiration, not a numerical reproduction, and our result does not contradict theirs.
- **Single target and horizon** — one sensor, one hour ahead, as a proxy for irrigation need rather than an irrigation decision.

## 6. Conclusion

Missing IoT readings can substantially inflate forecast error, and the choice of imputation method matters: at 30% random loss the RMSE increase ranges from 16% to 210%. Using correlated neighbours is much better than using a fixed mean, but for short gaps the simple forward-fill baseline is the most accurate method tested. For week-long outages the ranking reverses and cluster-mean is more accurate. The experiments can be reproduced with `python scripts/run_experiment.py` and `python scripts/run_outage_experiment.py`. Next steps are a hybrid method that switches by gap length, simultaneous multi-sensor failures, and validation of this forecasting protocol on the open SIMPaCT dataset [4].

## References

1. Ghadiri, N.; Javadi, B.; Obst, O.; Pfautsch, S. Data Optimisation of Machine Learning Models for Smart Irrigation in Urban Parks. *IUCC*, IEEE, 2024. https://doi.org/10.1109/IUCC65928.2024.00012  
2. SIMPaCT-clust repository. https://github.com/nghadiri/SIMPaCT-clust  
3. SIMPaCT project. https://www.simpact-australia.com/  
4. Koçyiğit, M.; Javadi, B.; Thomson, R.; Pfautsch, S.; Obst, O. SIMPaCT Soil Moisture Sensor Dataset (v1.0). Zenodo, 2025. https://doi.org/10.5281/zenodo.16811020

---

*Reproduction steps:* see `synthetic_study/README.md`.
