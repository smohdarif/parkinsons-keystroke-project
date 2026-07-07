# Test Cases — Data Diagnostics

These are the checks we use to prove the diagnostics module is working correctly.
Each row is one test: what we do, and what we expect to see.

| id | Check | Expected |
|---|---|---|
| T1 | Run the audit and look for `results/feature_audit.csv` | File exists, with one row per feature. |
| T2 | Confirm every feature has a `variance` value | No crash, even on constant (unchanging) features. |
| T3 | Read the `ks_p` values in `results/dataset_shift.csv` | Every p-value sits inside [0, 1] (they are valid probabilities). |
| T4 | Check that leakage columns were excluded from the feature list | `nqScore`, `updrs108`, `label`, `gt`, `pID`, `file`, `filename`, `file_1`, `file_2` are NOT treated as features. |
| T5 | Compare training accuracy vs. test accuracy for each model | Training accuracy ≥ test accuracy (sanity check; if test beats train, something is wrong). |
| T6 | Confirm `results/dataset_shift.csv` is produced | File exists, one row per feature, columns `feature`, `ks_stat`, `ks_p`. |
| T7 | Print class balance for CS1 and CS2 | Counts of healthy (0) vs. Parkinson's (1) are shown for each dataset. |
| T8 | Print missing-value totals for CS1 and CS2 | A number is shown (ideally 0, or a small count we understand). |
| T9 | Run `test-scripts/test_diagnostics.py` from the project root | Prints PASS; or cleanly SKIPS with a message if the CSVs are missing. |
| T10 | KS test on shared numeric features (in the test script) | Every returned p-value is within [0, 1]; assertion passes. |
