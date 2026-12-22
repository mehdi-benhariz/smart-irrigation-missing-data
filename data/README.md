# Data

This repository ships a **reproducible synthetic multi-sensor panel** so experiments run without hardware or a private SIMPaCT export.

For work on real SIMPaCT-style data, obtain authorised sensor CSVs from the [SIMPaCT project](https://www.simpact-australia.com/) and place them under `data/raw/`, then point `scripts/run_experiment.py` at your file.

The bundled generator mimics correlated soil-moisture sensors (hourly, warm/cool seasonal drift) used in `src/data/synthetic.py`.