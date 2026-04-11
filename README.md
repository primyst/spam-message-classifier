# Data Validation & Simulation Engine

A modular pipeline that generates synthetic datasets, computes statistical
profiles, then evaluates AI-style claims about that data — returning a
structured verdict on whether each claim is statistically defensible.

## What it does

**Simulation layer:** Generates controlled synthetic datasets —
bimodal, outlier-heavy, right-skewed, and normal — using only Python stdlib.
Seeded for reproducibility.

**Analysis layer:** Computes a full statistical profile: mean, median, std dev,
quartiles, IQR, and outlier detection via the IQR fencing method.

**Evaluation layer:** Takes a list of claims an AI or analyst might make
(e.g. *"mean is a reliable measure"*, *"no significant outliers"*) and
verifies each one against the computed stats. Returns a verdict per claim:
`VALID`, `MISLEADING`, or `UNVERIFIABLE`.

## Folder structure

```
data-validation-engine/
├── main.py                  ← CLI entry point
├── README.md
└── src/
    └── engine/
        ├── __init__.py      ← public API
        ├── models.py        ← DataStats, ClaimVerdict, AnalysisReport, Verdict
        ├── simulator.py     ← dataset generators (normal, bimodal, skewed, outlier)
        ├── analyzer.py      ← raw data → DataStats
        ├── evaluator.py     ← evaluates claims against DataStats
        └── engine.py        ← pipeline: analyze → evaluate → report
```

## Run

```bash
python main.py
```

No external packages required. Python 3.10+.

## Example output

```
SCENARIO 2/4: E-Commerce Revenue — Outlier Inflation

  Mean:      1.6K   ← what naive analysis reports
  Median:  803.71   ← middle of actual distribution
  Mean–Median gap:  98.6%  ❌ HIGH skew

  AI CLAIM EVALUATION
  ❌ MISLEADING  "Mean is a reliable measure"
     mean (1.6K) and median (803.71) diverge by 98.6%; 12 outliers distorting the mean.

  ❌ MISLEADING  "No significant outliers"
     12 outlier(s) detected. Largest: 80.0K vs median 803.71. Not negligible.

  ✅ VALID       "Median is more reliable than mean"
     Confirmed. Divergence of 98.6% and 12 outliers justify using the median.
```

## Scenario 4 is intentional

The fourth scenario uses a clean normal distribution — and deliberately includes
the claim *"Median is more reliable than mean"*, which correctly comes back
`MISLEADING`. This shows the system doesn't just pattern-match keywords:
it actually evaluates claims against the data.

## Alignment with Mindrift

The evaluator is the core signal. The engine doesn't just *compute* stats —
it *critiques claims* about them, producing a structured verdict with evidence.

| Module | Role |
|---|---|
| `simulator.py` | Generates controlled synthetic data |
| `analyzer.py` | Computes statistical profile from raw data |
| `evaluator.py` | Checks AI claims: valid / misleading / unverifiable |
| `engine.py` | Wires the pipeline together |
| `models.py` | Typed output at every stage |
