"""
main.py
CLI entry point. Generates synthetic datasets, then evaluates
AI-style claims against each one.

Usage:
  python main.py
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from engine import run, Verdict
from engine.simulator import bimodal, with_outliers, skewed, normal

# ── Verdict display ───────────────────────────────────────────────────────────

_ICONS = {
    Verdict.VALID:        "✅",
    Verdict.MISLEADING:   "❌",
    Verdict.UNVERIFIABLE: "❓",
}


# ── Renderer ──────────────────────────────────────────────────────────────────

def _fmt(val: float) -> str:
    if abs(val) >= 1_000_000:
        return f"{val / 1_000_000:.2f}M"
    if abs(val) >= 1_000:
        return f"{val / 1_000:.1f}K"
    return f"{val:.2f}"


def _histogram(data: list[float], bins: int = 10, width: int = 38) -> str:
    lo, hi = min(data), max(data)
    if lo == hi:
        return "  (all values identical)"
    bw     = (hi - lo) / bins
    counts = [0] * bins
    for v in data:
        counts[min(int((v - lo) / bw), bins - 1)] += 1
    peak   = max(counts) or 1
    lines  = []
    for i, count in enumerate(counts):
        l = lo + i * bw
        r = l + bw
        bar = "█" * int(count / peak * width)
        lines.append(f"  {_fmt(l):>8} – {_fmt(r):<8}  |{bar:<{width}}  ({count})")
    return "\n".join(lines)


def print_report(report, index: int, total: int):
    sep  = "─" * 62
    s    = report.stats
    icon = _ICONS[report.overall_verdict]

    print(f"\n{'═' * 62}")
    print(f"  SCENARIO {index}/{total}: {report.scenario}")
    print(f"{'═' * 62}")
    print(f"\n  {report.description}")

    print(f"\n  STATISTICAL PROFILE  (n={s.n:,})")
    print(f"  {sep}")
    print(f"  Mean:      {_fmt(s.mean):>10}   ← what naive analysis reports")
    print(f"  Median:    {_fmt(s.median):>10}   ← middle of actual distribution")
    print(f"  Std Dev:   {_fmt(s.std_dev):>10}")
    print(f"  Min / Max: {_fmt(s.minimum):>10}  /  {_fmt(s.maximum)}")
    print(f"  Q1 / Q3:   {_fmt(s.q1):>10}  /  {_fmt(s.q3)}")
    print(f"  IQR:       {_fmt(s.iqr):>10}")
    print(f"  Outliers:  {len(s.outliers):>10,}")

    div = s.mean_median_divergence_pct
    flag = (
        "✅ low skew"         if div <= 5  else
        "⚠️  moderate skew"   if div <= 15 else
        "❌ HIGH skew"
    )
    print(f"  Mean–Median gap: {div:>6.1f}%  {flag}")

    print(f"\n  DISTRIBUTION")
    print(_histogram(report.stats.__dict__['n'] and
                     # pass raw data through the report — we store it for rendering
                     _get_raw(report), bins=10))

    print(f"\n  AI CLAIM EVALUATION")
    print(f"  {sep}")
    for v in report.verdicts:
        print(f"\n  {_ICONS[v.verdict]} {v.verdict.value}")
        print(f"     Claim:  \"{v.claim}\"")
        print(f"     Result: {v.explanation}")
        if v.expected:
            print(f"             Expected: {v.expected}   Actual: {v.actual}")

    print(f"\n  {sep}")
    print(f"  OVERALL  {icon} {report.overall_verdict.value}")


# Workaround: attach raw data to report for histogram rendering
def _get_raw(report) -> list[float]:
    return getattr(report, "_raw_data", [])


def attach_raw(report, data: list[float]):
    report._raw_data = data
    return report


# ── Scenarios ─────────────────────────────────────────────────────────────────

def build_scenarios():
    return [
        {
            "scenario":    "Salary Analysis — Bimodal Distribution",
            "description": "200 employee salaries: junior staff (~20K) and seniors (~90K). "
                           "Two distinct groups hidden inside one dataset.",
            "data": bimodal(200, mean_a=20_000, std_a=3_000, mean_b=90_000, std_b=8_000),
            "claims": [
                "Mean is a reliable measure",
                "Mean represents the typical value",
                "Mean and median are close",
                "Median is more reliable than mean",
            ],
        },
        {
            "scenario":    "E-Commerce Revenue — Outlier Inflation",
            "description": "500 orders with typical values 400–1,200. "
                           "5 whale orders at 80,000 injected to simulate real-world spikes.",
            "data": with_outliers(500, base_mean=800, base_std=200,
                                  n_outliers=5, outlier_value=80_000),
            "claims": [
                "Mean is a reliable measure",
                "No significant outliers",
                "Median is more reliable than mean",
                "Data is normally distributed",
            ],
        },
        {
            "scenario":    "User Payment Distribution — Right Skew",
            "description": "1,000 users on a freemium product. "
                           "Most pay little or nothing; a small group of power users pay a lot.",
            "data": skewed(1_000, scale=500),
            "claims": [
                "Mean represents the typical value",
                "Data is normally distributed",
                "Median is more reliable than mean",
                "Mean and median are close",
            ],
        },
        {
            "scenario":    "Symmetric Control — Normal Distribution",
            "description": "500 data points from a clean normal distribution. "
                           "Baseline to show when the mean IS reliable.",
            "data": normal(500, mean=1_000, std=100),
            "claims": [
                "Mean is a reliable measure",
                "Data is normally distributed",
                "Mean and median are close",
                "Median is more reliable than mean",   # ← should be MISLEADING here
            ],
        },
    ]


# ── Entry ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("\n" + "█" * 62)
    print("  DATA VALIDATION & SIMULATION ENGINE")
    print("  Mindrift Portfolio — Project 3")
    print("  Theme: Can averages mislead decision-making?")
    print("█" * 62)

    scenarios = build_scenarios()
    total     = len(scenarios)

    for i, s in enumerate(scenarios, start=1):
        report = run(
            scenario    = s["scenario"],
            description = s["description"],
            data        = s["data"],
            claims      = s["claims"],
        )
        attach_raw(report, s["data"])
        print_report(report, i, total)

    print(f"\n{'═' * 62}")
    print(f"  Done. {total} scenarios processed.")
    print(f"{'═' * 62}\n")
