# Supporting study on synthetic data

A controlled experiment with eight synthetic sensors and simple imputation methods. It measures one-hour-ahead forecast error for random gaps and for outages of 1 hour to 1 week. See [report.md](report.md).

Its data, metric and units differ from the main study, so the numbers cannot be compared directly.

```bash
cd synthetic_study
python scripts/run_experiment.py          # random missing readings
python scripts/run_outage_experiment.py   # contiguous outages
```

The environment from the repository root works. `requirements.txt` here lists the minimum versions.
