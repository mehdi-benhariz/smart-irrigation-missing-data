# Project status

**Updated:** 22 December 2026 · **Working deadline:** 27 December 2026 (confirmed by Mehdi)

## Completed

- Reproducible experiment: `python scripts/run_experiment.py`
- Outage experiment: `python scripts/run_outage_experiment.py` (20% missing, outages of 1 hour to 1 week)
- Results, configuration and figure in `experiments/results/` and `figures/`
- Article draft in `report/scientific_article.md`, matching those results
- Dataset audit notebook, executed
- Main reference checked against Crossref and arXiv

## Corrections made on 22 December 2026

These changed the numbers and reversed the earlier conclusion that cluster-mean was the best method.

| Problem in the first version | Correction |
|---|---|
| Forecasts were scored against imputed test readings | Scored against the true readings |
| Imputers used test-period statistics and back-filled from the future | Fitted on training data; no future readings used |
| The target sensor's own reading was left out of the inputs, unlike the article | All eight sensors are inputs |
| Ridge penalty applied to unscaled inputs, so the model lost to repeating the last value | Inputs standardised; persistence added as a reference |
| Cluster-mean fills depended on column order | Only observed cluster mates are used |
| One random mask per missing rate | 20 masks, reported as mean ± standard deviation |

The scikit-learn `matmul` warnings were false alarms: the same warnings appear for clean random data with correct results on macOS arm64. The code now checks that predictions are finite.

## Confirmed requirements

- Deadline: 27 December 2026.
- A synthetic-only study is acceptable.
- The presentation has no format constraints.

## Decisions

- Synthetic data, random and contiguous missingness, and no deep learning for this version.
- One audit notebook; the experiment itself lives in the script.

## Next actions

- [ ] Review the revised results and conclusion
- [ ] Align the presentation with the revised results
- [ ] Export the article for submission

## Optional extensions

- Hybrid imputation that switches by gap length
- Outages that affect several sensors at once
- Open 13-sensor SIMPaCT dataset (Zenodo, doi:10.5281/zenodo.16811020)
- K-shape/DTW clustering
