# Improving soil moisture prediction under missing IoT sensor data

**Mehdi Ben Hariz** — supervised by **Mme Olfa Besbes**  
*ISSATSO, University of Sousse — Master 2 Intelligent Pervasive Systems (SPI), 2026–2027*

---

## Abstract

Smart irrigation relies on soil-moisture sensors, but sensor failures and network outages leave gaps in the data. We study how to reconstruct missing readings using the public SIMPaCT dataset (13 sensors, 1,528 hourly readings, Sydney). We reimplement two approaches from the SIMPaCT programme, cluster-mean replacement (Ghadiri *et al.*, 2024) and a single-neighbour virtual sensor (Koçyiğit *et al.*, 2025), and compare them with linear interpolation and a proposed method, **MNR-TRC**: ridge regression on several neighbouring sensors, corrected with the target sensor's own readings at the edges of the gap. Readings are hidden artificially at rates of 10–30% as isolated hours, 6–72 h bursts, or one long outage, and errors are measured only on hidden values. MNR-TRC has a lower mean absolute error (MAE) than both reimplemented methods in every scenario. Compared with linear interpolation, it reduces MAE by 10–20% for bursts and 22–29% for long outages. In a wider test over 100 outage windows the reduction is 23–24%, with 10 of 13 sensors improving. Linear interpolation remains better for isolated missing hours, and better reconstruction does not measurably improve a 24-hour-ahead forecast. The appropriate method therefore depends on the length of the gap.

**Keywords:** smart irrigation, IoT, soil moisture, missing data, imputation, virtual sensor, ridge regression.

---

## 1. Introduction

Smart irrigation systems use soil-moisture sensors to decide when and how much to water. Long-running deployments inevitably lose readings through device faults and communication failures. Forecasts and irrigation decisions based on incomplete data become less reliable.

This work addresses the following question:

> *How can we improve soil-moisture prediction reliability when some IoT sensor measurements are missing?*

We focus on **reconstructing the missing readings**, then check whether better reconstruction improves a downstream forecast. The contributions are:

1. a reimplementation of two published SIMPaCT approaches, evaluated on the same public data and the same gaps;
2. MNR-TRC, a lightweight method that addresses limitations observed in both;
3. an evaluation by gap type, including the cases where the proposed method does not help.

The study uses software only. Gaps are simulated on real sensor data, and no hardware was deployed.

## 2. Related work

**Ghadiri *et al.* (2024)** [1] group sensors with similar time series using DTW-based K-means and k-Shape [5], and replace a missing sensor with the average of the other members of its cluster. They also emulate robotic data collection, which is outside our scope. They evaluate the error of the SIMPaCT forecasting model rather than reconstruction error. For the two sensors reported, replacement changed forecast MAE by −5.4% in the best case and by +10.3% to +64.9% in the other three. Their notebooks are public [2], but the full sensor dataset is not.

**Koçyiğit *et al.* (2025)** [3] describe the operational SIMPaCT system. When a sensor fails, the most informative neighbour is selected by mutual information (MI) [6], and a small neural network maps that neighbour to the failed sensor, forming a "virtual sensor". The authors published a 13-sensor dataset and code [4]. They illustrate the virtual sensor with a figure but report no error for it.

These approaches leave two gaps that motivate our method. A cluster mean averages absolute moisture levels, although levels differ greatly between sensors. A single-neighbour model depends on one sensor being available. Neither uses the failed sensor's own readings just before and after the gap.

## 3. Data

We use the SIMPaCT Soil Moisture Sensor Dataset v1.0 [4] (data licence CC BY 4.0), collected in Bicentennial Park, Sydney Olympic Park. The preprocessed file contains **13 sensors and 1,528 hourly readings**, from 15 November 2022 to 17 January 2023. The variable is volumetric water content (VWC, in %), and all errors below are in VWC percentage points.

The hourly grid has no missing values, so every hidden reading has a known true value. Mean levels range from 11.2% (SENS0008) to 37.3% (SENS0010). The series show sharp rises followed by slow drying (Figure 1).

![Figure 1](../results/figures/01_original_sensors.png)

**Figure 1.** Hourly soil moisture for the 13 SIMPaCT sensors [4].

## 4. Methods

### 4.1 Simulated gaps

Readings are hidden at rates of 10%, 20% and 30% in three patterns (Figure 2):

- **Isolated hours:** random hours, drawn independently for each sensor (missing completely at random, MCAR).
- **Bursts:** consecutive gaps of 6 to 72 hours, placed at random on every sensor.
- **Outage:** one sensor is offline for a single continuous period (153, 306 or 458 hours) while the others keep working. This is repeated for each of the 13 sensors.

Each configuration uses three random seeds (42, 123 and 456). All methods receive exactly the same gaps.

![Figure 2](../results/figures/02_missing_data_mask.png)

**Figure 2.** The three gap patterns, illustrated on one sensor.

### 4.2 Compared methods

- **Linear interpolation** between the last reading before and the first reading after the gap.
- **O1, cluster mean** (after Ghadiri *et al.*): sensors are clustered with DTW-K-means or k-Shape (tslearn [8]), and a gap is filled with the mean of the other cluster members. The number of clusters, from 2 to 6, is chosen by silhouette score [7] with a check against near-empty clusters.
- **O2, virtual sensor** (after Koçyiğit *et al.*): the neighbour with the highest MI feeds a neural network with one hidden layer of 10 units, using the published settings.

O1 and O2 fall back to linear interpolation when no neighbour reading is available.

### 4.3 Proposed method: MNR-TRC

MNR-TRC stands for *multi-neighbour regression with temporal residual correction*. For each sensor with gaps:

1. **Select neighbours.** Rank the other sensors by MI with the target and keep the best eight. Gaps in the neighbours are bridged by linear interpolation.
2. **Estimate from neighbours.** Fit a ridge regression on the hours when the target is observed. This gives an estimate *S(t)* that accounts for each sensor's own level and scale.
3. **Correct with the sensor's own readings.** Compute the residual *e(t) = y(t) − S(t)* where the target is observed, and interpolate it linearly across the gap. The final estimate is

   *ŷ(t) = S(t) + e*<sub>interp</sub>*(t)*.

The correction ties the estimate to the sensor's true level at both edges of the gap, while the neighbours supply the variation inside it. If the gap reaches the end of the series, the last residual is held constant.

The number of neighbours (8) and the ridge penalty (α = 100) were chosen from a small grid using separate gap seeds (7 and 8).

### 4.4 Evaluation

Errors are computed **only on hidden readings**, against the true values. Models see observed readings only. We report MAE and root mean square error (RMSE) as mean ± standard deviation over the three seeds. For outages, each seed's value is first averaged over the 13 sensors.

Three further tests complete the evaluation:

- **Wider robustness test.** In the main experiment, the outage window depends only on the seed, so all 13 sensors share the same three windows at each rate. We therefore compare MNR-TRC and linear interpolation again over **100 outage windows** and **30 burst masks** per rate, with new seeds. We test significance at sensor level (Wilcoxon signed-rank test on 13 sensor averages), because results from the same sensor or window are not independent.
- **Handover test.** Following the published virtual-sensor example, the last 35% of each sensor is hidden. No later reading of the target is available, as in live operation. Linear interpolation then reduces to repeating the last value.
- **Downstream forecast.** A k-nearest-neighbours model (*k* = 5) predicts moisture 24 hours ahead from the reconstructed series. It is trained on the first 65% of the period and scored against true values on the rest. It is a simple stand-in for the SIMPaCT forecasting model.

## 5. Results

### 5.1 Reimplementation checks

- **O2:** rerunning the published virtual-sensor example (SENS0021 predicted from SENS0012) gives an MAE of 0.597 and an RMSE of 0.823. Our MI estimator selects the same best neighbour as the authors for all 13 sensors. This example is not typical: with the same random seed (42), the other 12 sensors have higher errors (0.98 to 3.45), and SENS0021 itself varies between 0.54 and 1.86 across three seeds.
- **O1:** the published values cannot be reproduced, because the 202-sensor dataset and the forecasting model are not public. We reproduce the method only. With 13 sensors, two clusters are selected in almost all runs. DTW gives lower errors than k-Shape in every scenario, so only DTW is shown below.

### 5.2 Reconstruction error

**Table 1.** MAE on hidden readings (VWC percentage points, mean ± standard deviation over three seeds). The last column compares MNR-TRC with linear interpolation; negative values are better.

| Gap pattern | Rate | Linear | O1 cluster mean (DTW) | O2 virtual sensor | MNR-TRC | Change vs linear |
|---|---:|---:|---:|---:|---:|---:|
| Isolated hours | 10% | **0.049 ± 0.000** | 3.801 ± 0.037 | 1.294 ± 0.041 | 0.071 ± 0.001 | +44.4% |
| Isolated hours | 20% | **0.054 ± 0.001** | 3.893 ± 0.056 | 1.211 ± 0.099 | 0.070 ± 0.001 | +31.0% |
| Isolated hours | 30% | **0.063 ± 0.001** | 3.951 ± 0.038 | 1.052 ± 0.023 | 0.077 ± 0.004 | +22.6% |
| Bursts (6–72 h) | 10% | 0.457 ± 0.143 | 3.539 ± 0.264 | 1.685 ± 0.317 | **0.412 ± 0.061** | −9.9% |
| Bursts (6–72 h) | 20% | 0.529 ± 0.048 | 3.687 ± 0.220 | 1.780 ± 0.201 | **0.426 ± 0.022** | −19.5% |
| Bursts (6–72 h) | 30% | 0.530 ± 0.089 | 3.951 ± 0.209 | 1.523 ± 0.436 | **0.461 ± 0.030** | −13.1% |
| Outage | 10% | 0.618 ± 0.466 | 4.261 ± 0.816 | 2.172 ± 0.269 | **0.480 ± 0.261** | −22.4% |
| Outage | 20% | 1.648 ± 0.498 | 3.358 ± 0.061 | 2.286 ± 0.257 | **1.163 ± 0.103** | −29.4% |
| Outage | 30% | 1.883 ± 0.179 | 3.337 ± 0.136 | 2.884 ± 0.721 | **1.446 ± 0.242** | −23.2% |

![Figure 3](../results/figures/04_mae_comparison.png)

**Figure 3.** MAE by gap pattern and missing rate. Vertical scales differ between panels.

MNR-TRC has a lower MAE than O1 and O2 in all nine configurations, with reductions of 49% to 98% against the versions shown in Table 1. Compared with linear interpolation, the result depends on the gap:

- **Isolated hours:** linear interpolation is better. Both errors are very small (below 0.08), because moisture changes little within an hour or two.
- **Bursts:** MNR-TRC reduces MAE by 10–20%.
- **Outages:** MNR-TRC reduces MAE by 22–29%.

RMSE leads to the same conclusion for bursts and outages. For example, at 30% outage it is 1.756 for MNR-TRC, against 2.313 for linear interpolation and 3.259 for O2.

### 5.3 Robustness

**Table 2.** MNR-TRC against linear interpolation over many more gaps.

| Gap pattern | Rate | Gap sets | Linear MAE | MNR-TRC MAE | Change | Sets won | Sensors improved | *p* (sensor level) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bursts (6–72 h) | 10% | 30 | 0.467 | 0.412 | −11.8% | 27/30 | 8/13 | 0.305 |
| Bursts (6–72 h) | 20% | 30 | 0.497 | 0.433 | −12.9% | 25/30 | 7/13 | 0.191 |
| Bursts (6–72 h) | 30% | 30 | 0.517 | 0.443 | −14.4% | 30/30 | 9/13 | 0.068 |
| Outage | 10% | 100 | 0.899 | 0.679 | −24.5% | 73/100 | 10/13 | 0.017 |
| Outage | 20% | 100 | 1.273 | 0.963 | −24.4% | 75/100 | 10/13 | 0.021 |
| Outage | 30% | 100 | 1.562 | 1.202 | −23.1% | 83/100 | 10/13 | 0.013 |

The outage result holds over 100 windows: MAE falls by 23–24%, and 10 of 13 sensors improve at every rate (*p* < 0.05 at sensor level, without correction for multiple tests). MNR-TRC is better in 60–67% of individual sensor-window cases, so it helps on average but not every time.

The burst result is less uniform. The average reduction is 12–14%, but only 7 to 9 of 13 sensors improve, and the sensor-level test is not significant at the 5% level. The average gain comes from large improvements on some sensors.

### 5.4 Effect of the residual correction

Without step 3, MAE rises to 0.72–0.76 for isolated hours, 0.85–0.95 for bursts and 0.94–1.71 for outages. The regression alone is worse than linear interpolation for isolated hours and bursts, so the correction is essential to the method.

### 5.5 Handover test

With no later readings from the target sensor, MNR-TRC has the lowest MAE: **1.625**, against 1.817 for the published virtual sensor, 1.887 for repeating the last value and 3.392 for the cluster mean. The gain (11% against the virtual sensor) is smaller than in the outage experiment.

### 5.6 Downstream forecast

With complete data, the 24-hour forecast has an MAE of 1.439. With data reconstructed by linear interpolation or MNR-TRC it stays between 1.431 and 1.460 in every scenario. O1 raises it to as much as 1.974. **The better reconstruction from MNR-TRC therefore gives no measurable forecast gain over linear interpolation** with this model.

### 5.7 A case where the method fails

Figure 4 (top) shows SENS0021 during a 30% outage. Its moisture rises slowly and smoothly during the hidden period, while the estimates built from neighbouring sensors fall and then jump sharply. Linear interpolation reaches an MAE of 0.80, against 1.71 for MNR-TRC. When neighbours behave differently from the failed sensor, their information is misleading.

![Figure 4](../results/figures/03_reconstructed_curves.png)

**Figure 4.** True and reconstructed values during an outage (top) and bursts (bottom).

## 6. Discussion

**Gap length determines the best method.** For isolated hours, the readings on either side are almost sufficient. As the gap grows, interpolation misses sudden rises that neighbouring sensors often record. A practical system could interpolate short gaps and use MNR-TRC for gaps longer than several hours. The exact threshold was not studied.

**Why the original methods have higher errors here.** The cluster mean carries over the moisture level of other sensors, which can differ by more than 25 percentage points. This does not contradict the original paper, which used 202 sensors, finer clusters and a different metric. The virtual sensor depends on one neighbour and is not adjusted to the target's level at the edges of the gap.

**Supporting experiment on synthetic data.** We also ran a controlled experiment with eight synthetic sensors, using simple methods only and measuring one-hour-ahead forecast error. With 20% of readings missing, carrying the last value forward was best for outages of up to one day, and a cluster mean was better for one-week outages (RMSE 0.0133 against 0.0163, as a volume fraction). MNR-TRC was not part of this experiment. It uses different data and metrics, so its values cannot be compared with Table 1, but it also shows that information from neighbours becomes useful as outages get longer. Details are in `synthetic_study/report.md`.

### Limitations

- **One site and season:** 13 sensors over two months of an Australian summer. Results may not transfer to other soils, climates or seasons.
- **Simulated gaps:** real failures may affect several sensors at once or depend on weather.
- **Uses readings after the gap:** except in the handover test, linear interpolation and MNR-TRC use the first reading after the gap. These results describe repairing historical data, not live operation.
- **Tuning on the same series:** tuning used different gaps but the same sensor data as the test. The selected settings are also the largest values in the grid, so better ones may exist.
- **Three seeds in the main comparison:** the robustness test covers only MNR-TRC and linear interpolation.
- **Fixed linear relationship:** the regression does not adapt if the relationship between sensors changes.

## 7. Conclusion

We compared four ways to reconstruct missing soil-moisture readings on public SIMPaCT data. The proposed method, MNR-TRC, combines several neighbouring sensors with a correction based on the failed sensor's own readings. It outperforms both reimplemented SIMPaCT methods in all tested scenarios, and reduces error by about 23–24% against linear interpolation for long outages. It does not help for isolated missing hours, its benefit for bursts varies between sensors, and it does not improve the 24-hour forecast tested here.

Future work should test real outages and other sites, adapt the regression over time, choose the method automatically from the gap length, and include weather and irrigation data.

## Reproducibility

Code, results and instructions: https://github.com/mehdi-benhariz/smart-irrigation-missing-data

## References

1. Ghadiri, N.; Javadi, B.; Obst, O.; Pfautsch, S. Data Optimisation of Machine Learning Models for Smart Irrigation in Urban Parks. *2024 International Conference on Ubiquitous Computing and Communications (IUCC)*, IEEE, 2024, pp. 70–77. https://doi.org/10.1109/IUCC65928.2024.00012
2. Ghadiri, N. *SIMPaCT-clust* (code repository). https://github.com/nghadiri/SIMPaCT-clust
3. Koçyiğit, M.; Javadi, B.; Thomson, R.; Pfautsch, S.; Obst, O. Operational machine learning for park-scale irrigation to support urban cooling. arXiv:2508.11700, 2025.
4. Koçyiğit, M.; Javadi, B.; Thomson, R.; Pfautsch, S.; Obst, O. *SIMPaCT Soil Moisture Sensor Dataset* (v1.0). Zenodo, 2025. https://doi.org/10.5281/zenodo.16811020
5. Paparrizos, J.; Gravano, L. k-Shape: Efficient and Accurate Clustering of Time Series. *ACM SIGMOD*, 2015, pp. 1855–1870. https://doi.org/10.1145/2723372.2737793
6. Kraskov, A.; Stögbauer, H.; Grassberger, P. Estimating mutual information. *Physical Review E*, 69, 066138, 2004. https://doi.org/10.1103/PhysRevE.69.066138
7. Rousseeuw, P. J. Silhouettes: a graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics*, 20, 1987, pp. 53–65. https://doi.org/10.1016/0377-0427(87)90125-7
8. Tavenard, R. *et al.* Tslearn, A Machine Learning Toolkit for Time Series Data. *Journal of Machine Learning Research*, 21(118), 2020, pp. 1–6.
