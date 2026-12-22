# Smart irrigation prediction under missing IoT sensor data

**Author:** Mehdi Ben Hariz · **Supervisor:** Mme Olfa Besbes  

Reproducible software experiments on how **missing soil-moisture sensor readings** affect a simple **one-step irrigation proxy forecast** (ridge regression on an imputed sensor panel).

## Quick start

```bash
git clone https://github.com/mehdi-benhariz/smart-irrigation-missing-data.git
cd smart-irrigation-missing-data
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python scripts/run_experiment.py          # random missing readings
python scripts/run_outage_experiment.py   # contiguous sensor outages
```

On a slow connection, large wheels can time out. Use:

```bash
pip install -r requirements.txt --default-timeout=300 --retries 10
```

Reported results were produced with Python 3.9.6, NumPy 2.0.2, pandas 2.3.3 and scikit-learn 1.6.1.

Outputs:

- `experiments/results/forecast_metrics.csv` — mean and standard deviation over 20 random masks
- `experiments/results/forecast_metrics_repeats.csv` — every individual run
- `experiments/results/run_config.json`
- `figures/rmse_vs_missing_rate.png`
- `experiments/results/outage_*` and `figures/rmse_vs_outage_length.png` — outage experiment (100 masks per length)

## Main results

At 30% randomly missing readings, forecast RMSE rises by 16% with forward-fill, 74% with cluster-mean and 210% with column-mean imputation. Forward-fill is the most accurate method for these short, random gaps.

With 20% of readings lost in longer outages, forward-fill stays best up to one day, the two methods are similar at three days, and cluster-mean is better at one week (RMSE 0.0133 versus 0.0163).

 See `report/scientific_article.md` for the method and limitations.

## Repository layout

```text
scripts/run_experiment.py   # main entrypoint
scripts/run_outage_experiment.py
src/data/                   # synthetic panel + missingness injection
src/methods/                # imputation baselines + cluster-mean variant
src/evaluation/             # metrics + one-step forecast
report/scientific_article.md
research/literature_review.md
notebooks/01_dataset_audit.ipynb   # data and missingness checks
PROJECT_STATUS.md
```

## Data note

The default run uses **synthetic** correlated hourly soil-moisture series so anyone can reproduce results without downloading external data. To use real park data, add CSVs under `data/raw/` and adapt the loader (see `data/README.md`).

## Reference reproduction target

Method ideas align with cluster-based sensor replacement in [SIMPaCT-clust](https://github.com/nghadiri/SIMPaCT-clust) and Ghadiri et al. (2024); this repo is a **student-scale** implementation, not a full paper reproduction.

## License

Code: MIT (add `LICENSE` if your university requires another notice). Cite Ghadiri et al. when using their ideas; see `research/references.bib`.
