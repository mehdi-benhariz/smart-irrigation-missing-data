# Project status

**Updated:** 22 December 2026 · **Working deadline:** 27 December 2026 (to be confirmed with the supervisor)

## Completed

- Reproducible experiment: `python scripts/run_experiment.py`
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

## Open questions for the supervisor

1. Exact deadline and submission format (PDF, Word, template, page limit).
2. Is a presentation required?
3. Is a synthetic-only study acceptable?

## Decisions

- Synthetic data, MCAR missingness and no deep learning for this version.
- One audit notebook; the experiment itself lives in the script.

## Next actions

- [ ] Review the revised results and conclusion
- [ ] Confirm the open questions
- [ ] Export the article in the required format

## Optional extensions

- Contiguous sensor outages (the most useful next test for cluster-mean)
- Authorised SIMPaCT data
- K-shape/DTW clustering
