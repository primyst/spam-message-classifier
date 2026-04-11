"""
models.py
Data types for the Data Validation & Simulation Engine.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Verdict(Enum):
    VALID       = "VALID"
    MISLEADING  = "MISLEADING"
    UNVERIFIABLE = "UNVERIFIABLE"


class DistributionType(Enum):
    NORMAL    = "normal"
    BIMODAL   = "bimodal"
    SKEWED    = "skewed"
    OUTLIER   = "outlier_heavy"


@dataclass
class DataStats:
    n:        int
    mean:     float
    median:   float
    std_dev:  float
    minimum:  float
    maximum:  float
    q1:       float
    q3:       float
    outliers: list[float] = field(default_factory=list)

    @property
    def iqr(self) -> float:
        return self.q3 - self.q1

    @property
    def mean_median_divergence_pct(self) -> float:
        if self.median == 0:
            return 0.0
        return abs(self.mean - self.median) / abs(self.median) * 100

    @property
    def outlier_pull_pct(self) -> float:
        """How much do outliers inflate the mean vs a clean dataset."""
        if not self.outliers:
            return 0.0
        return abs(self.mean - self.median) / abs(self.median) * 100


@dataclass
class ClaimVerdict:
    claim:       str
    verdict:     Verdict
    explanation: str
    expected:    Optional[str] = None
    actual:      Optional[str] = None


@dataclass
class AnalysisReport:
    scenario:     str
    description:  str
    stats:        DataStats
    verdicts:     list[ClaimVerdict] = field(default_factory=list)

    @property
    def overall_verdict(self) -> Verdict:
        if any(v.verdict == Verdict.MISLEADING for v in self.verdicts):
            return Verdict.MISLEADING
        if self.verdicts and all(v.verdict == Verdict.VALID for v in self.verdicts):
            return Verdict.VALID
        return Verdict.UNVERIFIABLE
