"""
engine.py
The full analysis pipeline.

Flow:
  data + claims
    → analyzer.analyze()            # compute DataStats
    → evaluator.evaluate_claim()    # verify each claim against the stats
    → AnalysisReport                # structured result
"""

from .analyzer  import analyze
from .evaluator import evaluate_claim
from .models    import AnalysisReport


def run(
    scenario:    str,
    description: str,
    data:        list[float],
    claims:      list[str],
) -> AnalysisReport:
    """
    Analyze the dataset and evaluate every claim against it.
    Returns a fully populated AnalysisReport.
    """
    stats    = analyze(data)
    verdicts = [evaluate_claim(claim, stats) for claim in claims]

    return AnalysisReport(
        scenario    = scenario,
        description = description,
        stats       = stats,
        verdicts    = verdicts,
    )
