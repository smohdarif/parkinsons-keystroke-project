# Tracker — Data Diagnostics

Status key: ✅ Done  ⚠️ Needs attention / partial  🔲 Planned (not started yet)

## Status

| Item | Status | Notes |
|---|---|---|
| Balance & missing-value report | ✅ | Printed for CS1 and CS2. |
| Feature audit (variance, MI, correlation, missing %, unique count) | ✅ | Saved to `results/feature_audit.csv`. |
| Dataset-shift KS test (CS1 vs CS2) | ✅ | Saved to `results/dataset_shift.csv`. |
| Cross-dataset generalisation (CS1 → CS2) | ✅ | AUC + accuracy printed for 3 models. |
| Overfit check (train CS1 accuracy vs test CS2 accuracy) | ✅ | Printed per model. |
| Leakage guard (exclude answer/ID columns) | ✅ | `nqScore`, `updrs108`, ids, filenames excluded. |
| Master-dataset leakage finding documented | ✅ | 533 healthy (IKDD) vs 116 patients (MIT) → source-leakage trap. See PRD. |
| Test script (`test-scripts/test_diagnostics.py`) | ✅ | Plain asserts, KS p-value range check, class balance print. |
| Re-run audit on ENHANCED features | 🔲 | Currently uses `*_advanced_features.csv`; enhanced files exist. |
| Formal written leakage report for master dataset | ⚠️ | Conclusion captured in PRD/learning; a standalone report is still recommended. |

## Changelog

- **2026-07-03** — Created the 4.1 Data-Diagnostics documentation set (PRD, HLD,
  DLD, learning, test-cases, tracker, CLAUDE) and the runnable test script.
  Documented the master-dataset source-leakage trap and the conclusion to trust
  the MIT-only, subject-split Phase 3 evaluation over the mixed master dataset.
