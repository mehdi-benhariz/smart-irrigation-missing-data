"""Reproducible missing-data masks.  ``True`` = value deliberately hidden.

Patterns
--------
* ``mcar``   : random individual hours hidden independently in every sensor.
* ``block``  : consecutive outages (6–72 h bursts) placed at random in every sensor.
* ``outage`` : one target sensor goes completely offline for a single contiguous
               window covering ``rate`` of the timeline; all other sensors intact.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

PATTERNS = ("mcar", "block", "outage")


def _mcar(n: int, rate: float, rng: np.random.Generator) -> np.ndarray:
    m = np.zeros(n, bool)
    k = int(round(rate * n))
    m[rng.choice(n, size=k, replace=False)] = True
    return m


def _blocks(n: int, rate: float, rng: np.random.Generator, min_len: int = 6, max_len: int = 72) -> np.ndarray:
    """Place random bursts of length U[min_len, max_len] h until exactly ``rate`` of hours are hidden."""
    m = np.zeros(n, bool)
    target = int(round(rate * n))
    while m.sum() < target:
        L = int(rng.integers(min_len, max_len + 1))
        start = int(rng.integers(0, n - L + 1))
        new = m.copy()
        new[start:start + L] = True
        if new.sum() > target:  # shorten this last burst so the rate is exact
            need = target - int(m.sum())
            free = [i for i in range(start, start + L) if not m[i]][:need]
            m[free] = True
        else:
            m = new
    return m


def make_mask(df: pd.DataFrame, pattern: str, rate: float, seed: int, target: str | None = None) -> pd.DataFrame:
    """Return a boolean mask (same shape as ``df``)."""
    rng = np.random.default_rng(seed)
    n = len(df)
    mask = pd.DataFrame(False, index=df.index, columns=df.columns)
    if rate <= 0:
        return mask
    if pattern == "mcar":
        for c in df.columns:
            mask[c] = _mcar(n, rate, rng)
    elif pattern == "block":
        for c in df.columns:
            mask[c] = _blocks(n, rate, rng)
    elif pattern == "outage":
        if target is None:
            raise ValueError("outage pattern needs a target sensor")
        L = int(round(rate * n))
        start = int(rng.integers(0, n - L + 1))
        col = np.zeros(n, bool)
        col[start:start + L] = True
        mask[target] = col
    else:
        raise ValueError(pattern)
    return mask


def apply_mask(df: pd.DataFrame, mask: pd.DataFrame) -> pd.DataFrame:
    return df.mask(mask)
