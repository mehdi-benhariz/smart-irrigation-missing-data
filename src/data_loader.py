"""Load the SIMPaCT Soil Moisture Sensor Dataset (Zenodo 10.5281/zenodo.16811020).

Two files are used:
* ``sopa.csv``         raw long-format readings (stream, value, UTC datetime), ~15 min cadence
* ``sopivot+idx.csv``  authors' preprocessed hourly pivot (13 sensors, day+hour index)
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "simpact-demo-data" / "data"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

STREAM_RE = r"(SENS\d+)-SM-SOPA\.(.*)$"


def load_pivot(path: Path | None = None) -> pd.DataFrame:
    """Return the authors' hourly pivot as a DataFrame indexed by naive-UTC DatetimeIndex.

    Columns are the 13 sensor ids (VWC, %).
    """
    path = Path(path) if path else RAW_DIR / "sopivot+idx.csv"
    df = pd.read_csv(path)
    idx = pd.to_datetime(df["day"]) + pd.to_timedelta(df["hour"], unit="h")
    df = df.drop(columns=["day", "hour"])
    df.index = pd.DatetimeIndex(idx, name="datetime")
    return df.sort_index().astype(float)


def load_raw(path: Path | None = None) -> pd.DataFrame:
    """Return raw long-format readings with parsed sensor id and stream kind.

    ``kind`` is one of ``VWC`` (raw device value), ``VWC.processed``,
    ``VWC.KNN-Predictions`` and ``VWC.KNN-Predictions.NO-IRRIGATION``.
    """
    path = Path(path) if path else RAW_DIR / "sopa.csv"
    df = pd.read_csv(path, encoding="utf-8-sig")
    df["datetime"] = pd.to_datetime(df["datetime"], format="ISO8601", utc=True)
    parts = df["stream"].str.extract(STREAM_RE)
    df["sensor"] = parts[0]
    df["kind"] = parts[1]
    return df
