# DLD — Data Diagnostics

**Detailed-Level Design**
Module: `scripts/diagnostic_audit.py`

This is the "under the hood" document. It spells out exactly what the code does,
line of thinking by line of thinking.

---

## 1. The Leakage Guard (excluded columns)

Before anything else, the script builds its list of features by throwing out any
column that would let the model **cheat** or that isn't a real typing measurement.
These excluded columns are:

```python
leakage_cols = ["label", "gt", "pID", "file", "filename",
                "file_1", "file_2", "nqScore", "updrs108"]
```

Why each one is banned:

| Column | What it is | Why it's excluded |
|---|---|---|
| `label` | the answer (0 = healthy, 1 = Parkinson's) | it IS the answer — the model must predict it, not read it |
| `gt` | "ground truth", another copy of the answer | same reason as `label` |
| `pID` | patient ID number | just a name tag, no medical meaning; could let the model memorise individuals |
| `file`, `filename` | which file the row came from | reveals the data *source* → the leakage trap (see PRD) |
| `file_1`, `file_2` | leftover file-tracking columns | same as above |
| `nqScore` | a clinical questionnaire score from a doctor | it is an *answer derived from a doctor*, not from typing → pure cheating |
| `updrs108` | the UPDRS clinical rating from a doctor | same — this is basically the diagnosis in disguise |

Everything else becomes a **feature**:
```python
features = [c for c in cs1.columns if c not in leakage_cols]
```

---

## 2. The Per-Feature Audit Metrics

For every feature `f`, the script records five numbers into
`results/feature_audit.csv`:

| Metric | Code | Plain-English meaning |
|---|---|---|
| `variance` | `cs1[f].var()` | how much the value spreads out; ~0 means it's a dead, useless feature |
| `mi` | `mutual_info_classif(...)` | mutual information — how much this feature tells us about the label, even in curvy ways |
| `correlation` | `cs1[f].corr(cs1['label'])` | straight-line relationship with the label, from −1 to +1 |
| `missing_pct` | `cs1[f].isnull().mean()` | fraction of rows where this value is blank |
| `unique_count` | `cs1[f].nunique()` | how many distinct values it takes |

Note: mutual information is computed on all features at once with blanks filled by
zero (`cs1[features].fillna(0)`), and a fixed `random_state=42` so the numbers come
out the same every run.

---

## 3. The Kolmogorov–Smirnov (KS) Dataset-Shift Test

For every feature, the script compares its distribution in CS1 against CS2:

```python
ks_stat, ks_p = ks_2samp(cs1[f], cs2[f])
```

- `ks_stat` — the biggest gap between the two datasets' distributions (0 = identical,
  1 = totally different).
- `ks_p` — the p-value: a **small p-value means the two datasets really do differ**
  on this feature (a warning sign for whether the model will generalise).

Results are saved to `results/dataset_shift.csv` (columns: `feature`, `ks_stat`,
`ks_p`).

---

## 4. Generalisation + Overfit Check

Three models are trained and evaluated:
`LogisticRegression`, `RandomForest`, and `XGBoost`.

For each model:

1. **Generalisation (the honest exam):** train on CS1, then predict on CS2 (data
   the model has never seen). Print the **AUC** and **accuracy**.
   ```python
   model.fit(cs1[features], cs1['label'])
   y_pred_cs2 = model.predict(cs2[features])
   auc_cs2 = roc_auc_score(cs2['label'], model.predict_proba(cs2[features])[:, 1])
   ```
2. **Overfit check (the practice test):** predict on CS1 — the very data it trained
   on — and print that accuracy.
   ```python
   y_pred_cs1 = model.predict(cs1[features])
   ```
   If the CS1 (train) accuracy is *much* higher than the CS2 (test) accuracy, the
   model is **overfitting** — it memorised CS1 instead of learning the disease.

---

## Pseudo Logic

Plain-English, numbered steps of what the script does from top to bottom:

1. Load the two feature tables, `cs1_advanced_features.csv` and
   `cs2_advanced_features.csv`.
2. Build the feature list by removing every leakage/ID column (the guard from
   Section 1).
3. Print the shape (rows × columns) of each dataset.
4. Print the class balance (healthy vs. Parkinson's counts) for CS1 and CS2.
5. Print the total number of missing (blank) values in CS1 and CS2.
6. **For each feature:** record its variance, mutual information with the label,
   correlation with the label, missing percentage, and unique-value count.
7. Save all of those rows to `results/feature_audit.csv`.
8. **For each feature:** run the Kolmogorov–Smirnov test between CS1 and CS2,
   recording `ks_stat` and `ks_p`.
9. Save all of those rows to `results/dataset_shift.csv`.
10. **For each model** (Logistic Regression, Random Forest, XGBoost):
    a. Train on CS1, predict CS2, and print AUC and accuracy (generalisation).
    b. Predict CS1 (the training data) and print accuracy (overfit check).
11. Print "Audit Complete" and remind the user to look in `results/`.
