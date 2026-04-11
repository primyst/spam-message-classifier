"""
simulator.py
Generates synthetic datasets for analysis.

All distributions are built from Python stdlib only (no NumPy).
Uses Box-Muller for normal distribution. Seed-controlled for reproducibility.
"""

import math
import random

SEED = 42
random.seed(SEED)


def normal(n: int, mean: float, std: float) -> list[float]:
    """Normally distributed data via Box-Muller transform."""
    data = []
    for _ in range(n // 2 + 1):
        u1 = random.random() or 1e-10
        u2 = random.random()
        z0 = math.sqrt(-2 * math.log(u1)) * math.cos(2 * math.pi * u2)
        z1 = math.sqrt(-2 * math.log(u1)) * math.sin(2 * math.pi * u2)
        data.extend([mean + z0 * std, mean + z1 * std])
    return data[:n]


def bimodal(n: int, mean_a: float, std_a: float, mean_b: float, std_b: float) -> list[float]:
    """Two distinct clusters merged into one dataset."""
    half = n // 2
    return normal(half, mean_a, std_a) + normal(n - half, mean_b, std_b)


def with_outliers(n: int, base_mean: float, base_std: float,
                  n_outliers: int, outlier_value: float) -> list[float]:
    """Normal base with injected extreme outliers."""
    base     = normal(n - n_outliers, base_mean, base_std)
    outliers = [outlier_value] * n_outliers
    return base + outliers


def skewed(n: int, scale: float = 500.0) -> list[float]:
    """Right-skewed data via exponential distribution."""
    return [random.expovariate(1 / scale) for _ in range(n)]
