"""
analyzer.py
Computes a DataStats profile from a raw list of floats.

Single responsibility: raw data → DataStats.
No claim evaluation logic lives here.
"""

import math
import statistics
from .models import DataStats


def analyze(data: list[float]) -> DataStats:
    d = sorted(data)
    n = len(d)

    if n == 0:
        raise ValueError("Cannot analyze an empty dataset.")

    mean    = sum(d) / n
    median  = statistics.median(d)
    std_dev = statistics.stdev(d) if n > 1 else 0.0
    q1      = statistics.median(d[:n // 2])
    q3      = statistics.median(d[n // 2:]) if n % 2 == 0 else statistics.median(d[n // 2 + 1:])
    iqr     = q3 - q1
    lower   = q1 - 1.5 * iqr
    upper   = q3 + 1.5 * iqr

    return DataStats(
        n        = n,
        mean     = mean,
        median   = median,
        std_dev  = std_dev,
        minimum  = d[0],
        maximum  = d[-1],
        q1       = q1,
        q3       = q3,
        outliers = [x for x in d if x < lower or x > upper],
    )
