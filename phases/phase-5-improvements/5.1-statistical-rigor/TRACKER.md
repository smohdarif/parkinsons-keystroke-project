# TRACKER — Statistical Rigor

Status key: ✅ Done · ⚠️ Partial / needs attention · 🔲 Planned

## Status

| Item | Status | Notes |
|---|---|---|
| Repeated GroupKFold (10–20 seeds) | 🔲 | Reports mean ± std of AUC |
| Bootstrap 95% CI (subject-level resample) | 🔲 | BCa intervals |
| Permutation test (≥ 1,000 shuffles) | 🔲 | Subject-level label shuffle |
| Nested CV for hyper-parameter tuning | 🔲 | Inner GroupKFold, outer GroupKFold |
| ElasticNet LR variant | 🔲 | `l1_ratio ∈ {0.3, 0.5, 0.7}` |
| Regularised XGB (max_depth=2–3, early stop) | 🔲 | `scale_pos_weight = n_neg / n_pos` |
| Leave-One-Cohort-Out (CS1↔CS2) | 🔲 | Cross-cohort generalisation |
| Isotonic calibration | 🔲 | `CalibratedClassifierCV(method="isotonic")` |
| Brier score + reliability diagram | 🔲 | PNG + CSV |
| Sensitivity @ 90% specificity + PPV/NPV | 🔲 | Clinical operating point |
| Fix threshold-sweep target (LR, not XGB) | 🔲 | Small code fix in `run_baselines.py` |
| Save `model_performance_rigorous.csv` | 🔲 | With CI columns |
| Save `permutation_pvalue.csv` | 🔲 | One row per model |
| Save `loco.csv` | 🔲 | CS1→CS2 and CS2→CS1 rows |
| Runnable test script | 🔲 | `test-scripts/test_rigorous.py`: CI width < 0.15 sanity |

## Success criteria

- Subject-level best-model **95% CI lower bound ≥ 0.80**.
- Permutation p-value **< 0.001**.
- LOCO AUC **≥ 0.75** (drop from pooled CV ≤ 0.15).
- Brier score **≤ 0.20** after calibration.
- Sensitivity **≥ 0.80 at 90% specificity**.

## Changelog

- **2026-07-07** — Module scaffolded (PRD / HLD / DLD / TRACKER) alongside
  `expert-review.md`. No code yet.
