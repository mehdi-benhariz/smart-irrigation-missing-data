# Data

This repository ships a **reproducible synthetic multi-sensor panel** so experiments run without hardware or a private SIMPaCT export.

For real data, a 13-sensor SIMPaCT dataset is openly available on [Zenodo](https://doi.org/10.5281/zenodo.16811020). Place its files under `data/raw/`; a loader is not included yet, so `scripts/run_experiment.py` would need adapting.

The bundled generator mimics correlated soil-moisture sensors (hourly, warm/cool seasonal drift) used in `src/data/synthetic.py`.