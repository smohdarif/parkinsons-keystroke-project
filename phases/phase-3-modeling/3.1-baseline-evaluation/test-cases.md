# test-cases.md — What We Check

These are the checks that prove the modeling step works and is not cheating.
The runnable version lives in `test-scripts/test_baselines.py`.

| ID | Check | Expected |
|---|---|---|
| T1 | Both enhanced CSVs (CS1 + CS2) load and combine into one table | 116 session rows total |
| T2 | Averaging each person's sessions builds the subject-level table | 85 unique-subject rows (one per person) |
| T3 | Every feature column going into the model is numeric with no blanks | all numeric, no NaN (blanks filled with 0) |
| T4 | GroupKFold never puts the same patient ID in both train and test | zero overlap in every one of the 5 folds |
| T5 | Best subject-level AUC (Logistic Regression) is strong | AUC ≥ 0.80 (guards against regressions; actual ≈ 0.88) |
| T6 | Metrics file is written to disk | `results/metrics/model_performance_cv.csv` exists |
| T7 | Threshold sweep produces the recall/precision trade-off | lower threshold → higher recall, lower precision (e.g. 0.3 → recall 0.810) |
| T8 | XGBoost missing does not crash the run | script still runs with LogReg + RandomForest, prints a note |
