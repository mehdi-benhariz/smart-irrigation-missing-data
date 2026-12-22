# Data

The study uses the **SIMPaCT Soil Moisture Sensor Dataset v1.0** (Koçyiğit, Javadi, Thomson, Pfautsch and Obst, 2025, [doi:10.5281/zenodo.16811020](https://doi.org/10.5281/zenodo.16811020)). The data are licensed CC BY 4.0 and are not copied into this repository.

From the repository root:

```bash
git clone --branch v1.0 --depth 1 https://github.com/OliverObst/simpact-demo-data data/raw/simpact-demo-data
```

| File | Content |
|---|---|
| `data/sopivot+idx.csv` | 13 sensors, 1,528 hourly readings, no missing values (used in all experiments) |
| `data/sopa.csv` | Raw readings, about every 15 minutes (used for quality checks) |
| `data/mi_top1_edges.csv` | Authors' best neighbour for each sensor |

`data/processed/` holds generated files and is not committed.
