# TRACKER — Statistical Rigor

Status key: ✅ Done · ⚠️ Partial / needs attention · 🔲 Planned

## Status

| Item | Status | Notes |
|---|---|---|
| Repeated grouped 5-fold CV (15 seeds) | ✅ Done | `repeated_cv` + custom `grouped_folds`. AUC mean 0.854, std 0.020, range [0.826, 0.893] |
| Bootstrap 95% CI on pooled OOF AUC | ✅ Done | `bootstrap_ci`, 2000 resamples → [0.78, 0.94] |
| Permutation test (500 label shuffles) | ✅ Done | `permutation_test` → p = 0.002 (signal is real) |
| Leave-One-Cohort-Out (CS1↔CS2) | ✅ Done | `loco`: CS2→CS1 = 0.906, CS1→CS2 = 0.617 (asymmetry documented) |
| ElasticNet LR variant | ✅ Done | `make_lr("elasticnet")`, l1_ratio=0.5 → 0.852 vs plain LR 0.854 |
| Brier score | ✅ Done | 0.144 |
| Sensitivity @ 90% specificity | ✅ Done | `sensitivity_at_specificity` → 0.738 |
| Honest headline reported | ✅ Done | "AUC ≈ 0.85, 95% CI [0.78–0.94], permutation p = 0.002" |
| Fast test script (no full CV / permutation) | ✅ Done | `test-scripts/test_rigor.py`: checks `grouped_folds` + `bootstrap_ci` |
| Nested CV with GridSearchCV | 🔲 Planned | Out of scope for this pass; fixed sensible settings used instead |
| Regularised XGB variant | 🔲 Planned | Deferred; LR is the strong model at this N |
| Isotonic calibration + reliability diagram PNG | ⚠️ Partial | Brier + operating point reported; formal isotonic wrap + PNG not yet added |
| CSV result files (rigorous / pvalue / loco) | 🔲 Planned | Currently printed to terminal, not written to `results/` |

## Key result

**AUC ≈ 0.85, 95% CI [0.78–0.94], permutation p = 0.002.** The previously
reported single-split AUC of 0.880 was optimistic. Reporting the uncertainty —
not chasing a bigger mean — is the single most valuable improvement in the
project. Known limitation: weak cross-cohort transfer CS1→CS2 (0.617).

## Changelog

- **2026-07-07** — Implemented the rigor harness in
  `scripts/phase5_experiments.py` (repeated grouped CV, bootstrap CI, permutation
  test, LOCO, calibration, ElasticNet). Recorded real results; rewrote PRD / HLD /
  DLD to match the implementation; added `learning.md`, `test-cases.md`,
  `CLAUDE.md`, and the fast `test-scripts/test_rigor.py`.
- **2026-07-07** — Module scaffolded (PRD / HLD / DLD / TRACKER) alongside
  `expert-review.md`.
