# Smart irrigation prediction under missing IoT sensor data

**Author:** Mehdi Ben Hariz · **Supervisor:** Mme Olfa Besbes  

Reproducible software experiments on how **missing soil-moisture sensor readings** affect a simple **one-step irrigation proxy forecast** (ridge regression on an imputed sensor panel).

## Quick start

```bash
cd "/Users/mehdi/Documents/kraya/final project"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/run_experiment.py
```

Outputs:

- `experiments/results/forecast_metrics.csv`
- `experiments/results/run_config.json`
- `figures/rmse_vs_missing_rate.png`

## Repository layout

```text
scripts/run_experiment.py   # main entrypoint
src/data/                   # synthetic panel + missingness injection
src/methods/                # imputation baselines + cluster-mean variant
src/evaluation/             # metrics + one-step forecast
report/scientific_article.md
research/literature_review.md
notebooks/01_dataset_audit.ipynb
```

## Data note

The default run uses **synthetic** correlated hourly soil-moisture series so anyone can reproduce results without SIMPaCT credentials. To use real park data, add CSVs under `data/raw/` and adapt the loader (see `data/README.md`).

## Reference reproduction target

Method ideas align with cluster-based sensor replacement in [SIMPaCT-clust](https://github.com/nghadiri/SIMPaCT-clust) and Ghadiri et al. (2024); this repo is a **student-scale** implementation, not a full paper reproduction.

## License

Code: MIT (add `LICENSE` if your university requires another notice). Cite Ghadiri et al. when using their ideas; see `research/references.bib`.