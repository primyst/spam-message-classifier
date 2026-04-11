"""
evaluator.py
Evaluates natural-language AI claims against a DataStats profile.

This is what makes the engine an evaluation system, not just a stats calculator.
Each claim represents something an AI (or analyst) might assert about the data.
The evaluator checks whether that assertion is statistically defensible.

Supported claim patterns:
  "mean is a reliable measure"          → checks divergence + outlier count
  "mean represents the typical value"   → same check, different phrasing
  "data is normally distributed"        → checks skew via mean-median gap
  "no significant outliers"             → checks outlier count
  "median is more reliable than mean"   → checks if skew justifies this
  "mean and median are close"           → checks divergence threshold
"""

import re
from .models import DataStats, ClaimVerdict, Verdict

# Thresholds
_HIGH_DIVERGENCE_PCT  = 15.0   # mean-median gap above this = misleading
_MODERATE_DIV_PCT     = 5.0    # gap above this = worth noting
_OUTLIER_WARNING      = 5      # outlier count above this = significant


def evaluate_claim(claim: str, stats: DataStats) -> ClaimVerdict:
    c = claim.lower().strip()

    if _matches(c, ["mean is a reliable measure", "mean represents the typical",
                    "mean is a good measure", "average is reliable",
                    "average represents"]):
        return _check_mean_reliability(claim, stats)

    if _matches(c, ["data is normally distributed", "follows a normal distribution",
                    "normally distributed"]):
        return _check_normality(claim, stats)

    if _matches(c, ["no significant outliers", "outliers are negligible",
                    "no outliers"]):
        return _check_outliers(claim, stats)

    if _matches(c, ["median is more reliable than mean", "median better reflects",
                    "should use median"]):
        return _check_median_superiority(claim, stats)

    if _matches(c, ["mean and median are close", "mean is close to median",
                    "mean ≈ median"]):
        return _check_mean_median_proximity(claim, stats)

    return ClaimVerdict(
        claim       = claim,
        verdict     = Verdict.UNVERIFIABLE,
        explanation = "No evaluation rule matched this claim.",
    )


# ── Checkers ──────────────────────────────────────────────────────────────────

def _check_mean_reliability(claim: str, stats: DataStats) -> ClaimVerdict:
    div = stats.mean_median_divergence_pct
    n_out = len(stats.outliers)

    if div <= _MODERATE_DIV_PCT and n_out <= _OUTLIER_WARNING:
        return ClaimVerdict(
            claim       = claim,
            verdict     = Verdict.VALID,
            explanation = (
                f"Mean ({_fmt(stats.mean)}) and median ({_fmt(stats.median)}) diverge by only "
                f"{div:.1f}%. Distribution appears symmetric with {n_out} outlier(s). "
                "Mean is a reasonable measure here."
            ),
        )

    reasons = []
    if div > _HIGH_DIVERGENCE_PCT:
        reasons.append(
            f"mean ({_fmt(stats.mean)}) and median ({_fmt(stats.median)}) diverge by {div:.1f}% "
            f"— the mean is pulled {_direction(stats)} by the skew"
        )
    if n_out > _OUTLIER_WARNING:
        reasons.append(f"{n_out} outlier(s) detected (IQR method), distorting the mean")

    return ClaimVerdict(
        claim       = claim,
        verdict     = Verdict.MISLEADING,
        explanation = "Claim is statistically misleading: " + "; ".join(reasons) + "." if reasons else "Claim is statistically misleading.",
        expected    = f"divergence < {_MODERATE_DIV_PCT}%",
        actual      = f"{div:.1f}% divergence, {n_out} outliers",
    )


def _check_normality(claim: str, stats: DataStats) -> ClaimVerdict:
    div = stats.mean_median_divergence_pct

    if div <= _MODERATE_DIV_PCT:
        return ClaimVerdict(
            claim       = claim,
            verdict     = Verdict.VALID,
            explanation = (
                f"Mean-median divergence is only {div:.1f}%, consistent with a roughly "
                "symmetric distribution. Note: full normality testing requires additional tools."
            ),
        )
    return ClaimVerdict(
        claim       = claim,
        verdict     = Verdict.MISLEADING,
        explanation = (
            f"Mean-median divergence of {div:.1f}% indicates significant skew — "
            "inconsistent with a normal distribution."
        ),
        expected    = f"divergence < {_MODERATE_DIV_PCT}%",
        actual      = f"{div:.1f}% divergence",
    )


def _check_outliers(claim: str, stats: DataStats) -> ClaimVerdict:
    n_out = len(stats.outliers)
    if n_out <= _OUTLIER_WARNING:
        return ClaimVerdict(
            claim       = claim,
            verdict     = Verdict.VALID,
            explanation = f"Only {n_out} outlier(s) detected. Impact on mean is minimal.",
        )
    max_out = max(stats.outliers, default=0)
    return ClaimVerdict(
        claim       = claim,
        verdict     = Verdict.MISLEADING,
        explanation = (
            f"{n_out} outlier(s) detected (IQR method). "
            f"Largest: {_fmt(max_out)} vs median {_fmt(stats.median)}. "
            "These are not negligible."
        ),
        expected    = f"≤ {_OUTLIER_WARNING} outliers",
        actual      = f"{n_out} outliers",
    )


def _check_median_superiority(claim: str, stats: DataStats) -> ClaimVerdict:
    div   = stats.mean_median_divergence_pct
    n_out = len(stats.outliers)

    if div > _MODERATE_DIV_PCT or n_out > _OUTLIER_WARNING:
        return ClaimVerdict(
            claim       = claim,
            verdict     = Verdict.VALID,
            explanation = (
                f"Confirmed. Divergence of {div:.1f}% and {n_out} outlier(s) mean the median "
                f"({_fmt(stats.median)}) is a more robust central tendency than "
                f"the mean ({_fmt(stats.mean)})."
            ),
        )
    return ClaimVerdict(
        claim       = claim,
        verdict     = Verdict.MISLEADING,
        explanation = (
            f"Not necessarily. Divergence is only {div:.1f}% with {n_out} outlier(s) — "
            "both measures are close here. Mean is equally valid."
        ),
        expected    = f"divergence > {_MODERATE_DIV_PCT}%",
        actual      = f"{div:.1f}% divergence",
    )


def _check_mean_median_proximity(claim: str, stats: DataStats) -> ClaimVerdict:
    div = stats.mean_median_divergence_pct
    if div <= _MODERATE_DIV_PCT:
        return ClaimVerdict(
            claim       = claim,
            verdict     = Verdict.VALID,
            explanation = (
                f"Mean ({_fmt(stats.mean)}) and median ({_fmt(stats.median)}) "
                f"diverge by only {div:.1f}%. They are close."
            ),
        )
    return ClaimVerdict(
        claim       = claim,
        verdict     = Verdict.MISLEADING,
        explanation = (
            f"Mean ({_fmt(stats.mean)}) and median ({_fmt(stats.median)}) "
            f"diverge by {div:.1f}% — not close."
        ),
        expected    = f"< {_MODERATE_DIV_PCT}% divergence",
        actual      = f"{div:.1f}% divergence",
    )


# ── Helpers ───────────────────────────────────────────────────────────────────

def _matches(text: str, patterns: list[str]) -> bool:
    return any(p in text for p in patterns)


def _fmt(val: float) -> str:
    if abs(val) >= 1_000_000:
        return f"{val / 1_000_000:.2f}M"
    if abs(val) >= 1_000:
        return f"{val / 1_000:.1f}K"
    return f"{val:.2f}"


def _direction(stats: DataStats) -> str:
    return "upward" if stats.mean > stats.median else "downward"
