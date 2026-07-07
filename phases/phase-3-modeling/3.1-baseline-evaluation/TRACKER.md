# TRACKER — Baseline Modeling & Evaluation

Status key: ✅ Done · ⚠️ Partial / needs attention · 🔲 Planned

## Status

| Item | Status | Notes |
|---|---|---|
| Combine CS1 + CS2 enhanced CSVs | ✅ | 116 session rows |
| StandardScaler inside every model's pipeline | ✅ | fixed Logistic Regression (0.60 → 0.75 AUC) |
| GroupKFold split by patient ID | ✅ | no identity leakage; same person never in train + test |
| Subject-level aggregation | ✅ | 85 subjects, one row each |
| Three models built & class-balanced | ✅ | LogReg, RandomForest, XGBoost |
| Report AUC / Accuracy / Precision / Recall / F1 | ✅ | all five, pooled out-of-fold |
| Threshold sweep (recall-focused) | ✅ | 0.3, 0.4, 0.5, 0.6 on XGBoost |
| Class weighting | ✅ | `class_weight="balanced"` / `scale_pos_weight` |
| Save metrics CSV | ✅ | `results/metrics/model_performance_cv.csv` |
| Runnable test script | ✅ | `test-scripts/test_baselines.py`, asserts AUC ≥ 0.80 + no leakage |
| Hyper-parameter tuning | 🔲 | planned in `optimize_pipeline.py` |
| Calibrated probabilities | 🔲 | idea: `CalibratedClassifierCV` |
| XGBoost optional-dependency handling | ⚠️ | works, but XGBoost must be installed to reproduce the sweep exactly |

## Headline result

Subject-level **Logistic Regression AUC ≈ 0.88** (Acc 0.871, Prec 0.878,
Rec 0.857, F1 0.867) — up from the original ~0.74, and above the published
~0.81 benchmark, with no data leakage.

## Changelog

- **2026-07-03** — Documentation set created (PRD, HLD, DLD, learning,
  test-cases, tracker, CLAUDE, runnable test script) for the baseline
  evaluation module.
- **Earlier** — Rewrote `run_baselines.py`: added StandardScaler pipeline,
  GroupKFold-by-patient, subject-level aggregation, five metrics, threshold
  sweep, and class balancing. Result: 0.74 → 0.88 subject-level AUC.
