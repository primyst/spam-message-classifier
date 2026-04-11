# Data Validation Engine

## Objective
A Python system that generates synthetic business data and evaluates whether statistical conclusions are valid or misleading.

## Key Features
- Synthetic dataset generation with controlled bias
- Statistical analysis (mean, median, correlation, outlier detection)
- AI-style reasoning validation system
- Verdict engine (VALID / MISLEADING)

## Tech Stack
- Python
- Pandas
- NumPy

## Pipeline
1. Generate dataset → src/generate_data.py
2. Analyze data → src/analysis_engine.py
3. Evaluate conclusions → src/evaluation.py

## Insight Goal
Detect how outliers and skewed distributions can distort analytical conclusions.

## Output Example
See /reports/sample_report.txt
