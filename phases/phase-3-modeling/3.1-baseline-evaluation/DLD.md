# DLD — Detailed-Level Design

**Baseline Modeling & Evaluation**
Module: `scripts/run_baselines.py`

---

This is the "under the hood" document. It walks through each function in the
script one at a time. Every technical term is explained in `learning.md`.

---

## Setup (top of the file)

Before any function runs, the script:

1. Turns off noisy warning messages so the output is clean.
2. Sets `RANDOM_STATE = 42` — a fixed "seed" so random choices come out the
   same every time you run it (results are repeatable).
3. Makes the folder `results/metrics/` if it does not exist yet.
4. **Tries** to import XGBoost. If XGBoost is not installed, the script still
   runs — it just skips that one model instead of crashing (`XGB_AVAILABLE`
   flag).
5. Reads the two enhanced CSVs, stacks them into `session_df`, picks the numeric
   feature columns (everything except `pID`, `filename`, `gt`, `label`), and
   fills any blank cells with `0`.

---

## Function: `aggregate_by_subject(df)`

**Job:** turn 116 session rows into 85 subject rows — one row per person.

- Groups the table by `pID` (patient ID).
- For each person, takes the **average** of every feature across all their
  sessions.
- Takes that person's **label** (their true answer: Parkinson's or not) — since
  it is the same on every session, we just take the first one.
- Returns the new, smaller table.

**Analogy:** if a student took the same quiz three times, instead of keeping
three separate scores we record their *average* score as their one true result.

---

## Function: `build_models()`

**Job:** create the three "guessers" (classifiers), each told to treat both
groups fairly (class-balanced).

| Model | Settings | Plain-English idea |
|---|---|---|
| `LogisticRegression` | `class_weight="balanced"`, `max_iter=2000` | draws the best straight dividing line between the two groups |
| `RandomForestClassifier` | `n_estimators=300`, `class_weight="balanced"` | asks 300 little "yes/no question trees" and takes a vote |
| `XGBClassifier` (XGBoost) | `n_estimators=300`, `scale_pos_weight=1.5` | builds trees one after another, each fixing the last one's mistakes |

- `class_weight="balanced"` (and `scale_pos_weight=1.5` for XGBoost) is how each
  model is told to care equally about both groups even if one group is bigger.
- XGBoost is only added if it is installed.

---

## Function: `cross_validate(df, groups_col, level)`

**Job:** the heart of the whole script — fair grading of every model.

- Pulls out `X` (the feature numbers), `y` (the true answers), and `groups`
  (the patient IDs used to keep each person together).
- Sets up `GroupKFold(n_splits=5)` — 5 folds, split by patient.
- For each model, it keeps two empty arrays: `oof_prob` (confidence scores) and
  `oof_pred` (final yes/no guesses), one slot per row.
- Loops over the 5 folds. In each fold it builds a fresh
  `Pipeline([StandardScaler, model])`, trains it on the 4 training folds, then
  fills in the held-out rows' predictions — these are the **out-of-fold**
  predictions (each row predicted by a model that never saw it).
- After all folds, it scores the pooled predictions **once** with all five
  report cards (AUC, accuracy, precision, recall, F1) and prints them.
- Returns the summary plus `X, y, groups, gkf` so the threshold sweep can reuse
  them.

---

## Function: `recall_threshold_sweep(X, y, groups, gkf)`

**Job:** show the precision-vs-recall trade-off as you move the decision line.

- Picks the model (XGBoost if available, else Random Forest).
- Re-runs the same GroupKFold loop to collect out-of-fold **probabilities**.
- For each threshold in `[0.3, 0.4, 0.5, 0.6]`, it converts probabilities into
  yes/no guesses (`prob >= threshold`) and prints precision, recall, and F1.

**Why:** a lower line catches more real patients (higher recall) but raises
false alarms (lower precision). For a screening tool, catching patients usually
matters more.

---

## Main block (`if __name__ == "__main__":`)

1. Run `cross_validate` on the **session-level** table (for comparison).
2. Build the **subject-level** table with `aggregate_by_subject`.
3. Run `cross_validate` on the subject-level table (the number to trust).
4. Run `recall_threshold_sweep`.
5. Save everything to `results/metrics/model_performance_cv.csv`.

---

## Pseudo Logic

Plain-English, numbered steps for the whole program:

1. Read the two enhanced CSV files from Phase 2 and stack them into one big
   table of typing sessions.
2. Decide which columns are the "features" (all the numeric measurement
   columns) and ignore id/label columns.
3. Fill any empty cells with 0 so nothing breaks.
4. **Session-level pass:** for each of the three models —
   1. Split the sessions into 5 folds, keeping all of one person's rows
      together (GroupKFold by patient).
   2. For each fold: scale the training data, train the model, then predict the
      held-out rows.
   3. Collect every prediction (out-of-fold) and compute AUC, accuracy,
      precision, recall, and F1. Print them.
5. **Make the subject-level table:** average each person's sessions into one
   row, and keep that person's true label.
6. **Subject-level pass:** repeat step 4 on the subject-level table. These are
   the numbers we trust and report.
7. **Threshold sweep:** take one model's out-of-fold confidence scores and, for
   decision lines 0.3, 0.4, 0.5, and 0.6, print how precision and recall trade
   off.
8. Save all the metrics to a CSV file and print where it was saved.
