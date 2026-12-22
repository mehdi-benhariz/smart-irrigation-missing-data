# Soil moisture prediction under missing IoT sensor data

**Author:** Mehdi Ben Hariz · **Supervisor:** Mme Olfa Besbes · ISSATSO, University of Sousse

How can missing soil-moisture readings be reconstructed when IoT sensors fail? This repository compares two published approaches, linear interpolation and a proposed method, **MNR-TRC**, on the public SIMPaCT dataset (13 sensors, Sydney).

Read the article: [report/scientific_article.md](report/scientific_article.md)

## Main results

Change in mean absolute error of MNR-TRC compared with linear interpolation (negative is better):

| Gap type | Main study (3 seeds) | Robustness test |
|---|---:|---:|
| Isolated hours | +23% to +44% | not tested |
| Bursts of 6–72 h | −10% to −20% | −12% to −14% (30 gap sets) |
| Long single-sensor outage | −22% to −29% | −23% to −24% (100 windows) |

MNR-TRC has lower error than both reimplemented methods in every scenario. It does not measurably improve a 24-hour-ahead forecast compared with linear interpolation.

## Quick start

Requires Python 3.12 or later.

```bash
git clone https://github.com/mehdi-benhariz/smart-irrigation-missing-data.git
cd smart-irrigation-missing-data
git clone --branch v1.0 --depth 1 https://github.com/OliverObst/simpact-demo-data data/raw/simpact-demo-data

python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python run_experiments.py --quick       # short check on one seed
python run_experiments.py --workers 6   # full study and figures (a few minutes)
python -m src.robustness --workers 6    # 100 outage windows, 30 burst masks per rate
python -m src.statistics                # paired tests of the main study
python -m src.report_tables             # full results tables
```

On a slow connection, add `--default-timeout=300 --retries 10` to the `pip install` command.

## Repository layout

```text
run_experiments.py     main study
src/                   data loading, gap simulation, methods, evaluation, figures
results/metrics/       all results as CSV
results/figures/       figures
results/reports/       full results tables (MAE, RMSE, R², forecast)
report/                article
research/              literature notes and bibliography
synthetic_study/       supporting experiment on synthetic data
```

## Licence and sources

Code: MIT. The SIMPaCT data are CC BY 4.0 (Koçyiğit *et al.*, 2025); see [data/README.md](data/README.md). References are in [research/references.bib](research/references.bib).
