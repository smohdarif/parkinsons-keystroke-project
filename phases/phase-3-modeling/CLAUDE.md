# Phase 3 — Modeling & Evaluation

Trains models on Phase 2 features and measures them **honestly** (no leakage).

## Modules
- **3.1-baseline-evaluation** — `scripts/run_baselines.py`: StandardScaler +
  model pipelines, GroupKFold split by patient, subject-level aggregation, and
  full metrics (AUC / accuracy / precision / recall / F1) plus a threshold sweep.

## Key point
Best result: **subject-level Logistic Regression AUC ≈ 0.88**. Grouping folds by
patient (so the same person is never in both train and test) is what makes the
number trustworthy rather than inflated.
