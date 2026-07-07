# DLD — Detailed-Level Design

**Statistical Rigor**
Module: `scripts/phase5_experiments.py`
Status: ✅ Implemented

---

This is the zoomed-in blueprint: the exact functions that produce the rigor
numbers, what goes in, what comes out, and — at the end — the whole algorithm in
plain English (**Pseudo Logic**).

All functions below live in `scripts/phase5_experiments.py`.

---

## The functions

### `grouped_folds(groups, n_splits, seed)`
**What it does.** Splits the list of subjects into `n_splits` folds, but shuffles
*whole subjects* first using `seed`, so different seeds give genuinely different
splits.

- **In:** `groups` (an array with one subject ID per row), `n_splits` (5),
  `seed` (an integer).
- **Out:** yields `(train_index, test_index)` pairs, one per fold.
- **How:** finds the unique subject IDs, shuffles them with
  `np.random.default_rng(seed)`, deals them round-robin into `n_splits` buckets
  (`i % n_splits`), then for each fold returns the rows *not* in that fold as
  train and the rows *in* it as test.
- **Why not `GroupKFold`?** scikit-learn's `GroupKFold` is **deterministic** — it
  ignores any random seed and always returns the same split. If we used it, our
  "15 seeds" would produce 15 *identical* results and a standard deviation of
  zero, hiding the very wobble we are trying to measure. This custom splitter is
  the fix. It still guarantees the group rule: **no subject ever appears in both
  the train and test side of the same fold.**

### `oof_probabilities(df, cols, seed, kind="elasticnet")`
**What it does.** Produces one **out-of-fold (OOF)** probability per subject: each
subject is scored by a model that never saw them during training.

- **In:** the subject-level table `df`, the feature column names `cols`, a
  `seed`, and `kind` (which Logistic Regression to use).
- **Out:** `(oof, y)` — the array of predicted PD-probabilities and the array of
  true labels.
- **How:** loops over `grouped_folds(...)`; for each fold it fits a fresh model
  on the training rows and writes its predicted probabilities into the held-out
  test rows. Every subject ends up scored exactly once, always by a model blind
  to them.

### `repeated_cv(df, cols, seeds=range(15), kind="elasticnet")`
**What it does.** Repeats the whole OOF procedure across many seeds to measure
the wobble.

- **In:** the table, feature columns, a range of seeds (default 15), and `kind`.
- **Out:** `(aucs, last_oof, last_y)` — an array of 15 AUC scores plus the OOF
  predictions from the final seed.
- **How:** for each seed, calls `oof_probabilities`, scores it with
  `roc_auc_score`, and collects the AUCs. Reporting `aucs.mean()` and
  `aucs.std()` gives the headline **0.854 ± 0.020** (range [0.826, 0.893]).

### `bootstrap_ci(y, prob, n=2000, seed=0)`
**What it does.** Builds a **95% confidence interval** on the AUC by resampling.

- **In:** true labels `y`, predicted probabilities `prob`, number of bootstrap
  rounds `n` (2000), and a `seed`.
- **Out:** `(lo, hi)` — the 2.5th and 97.5th percentile AUCs.
- **How:** each round draws `len(y)` indices *with replacement*, and if that draw
  happens to contain both classes, computes the AUC on it. After 2000 rounds it
  returns the 2.5% and 97.5% percentiles: roughly **[0.78, 0.94]**.

### `permutation_test(df, cols, observed_auc, n=500, seed=0)`
**What it does.** Proves the signal is real by scrambling the answers.

- **In:** the table, feature columns, the real `observed_auc`, number of shuffles
  `n` (500), and a `seed`.
- **Out:** a single **p-value**.
- **How:** `n` times, it randomly permutes the `label` column, reruns
  `oof_probabilities`, and counts how often the scrambled AUC reaches or beats
  the real one (`ge`). The p-value is `(ge + 1) / (n + 1)`. Result: **p ≈ 0.002**.
- **Note:** this is the slow part — it reruns the whole CV 500 times (~minutes).

### `sensitivity_at_specificity(y, prob, target_spec=0.90)`
**What it does.** Finds the best **sensitivity** (patients caught) achievable
while holding **specificity** at or above 90% (healthy people rarely
false-flagged).

- **In:** labels, probabilities, and the target specificity (0.90).
- **Out:** the best sensitivity meeting that bar — here **0.738**.
- **How:** sweeps every unique probability as a possible cut-off; for each, if
  specificity ≥ 0.90 it records the sensitivity, then returns the maximum.

### `loco(df, cols)`
**What it does.** The **Leave-One-Cohort-Out** test: train on one recruitment
cohort, test on the other.

- **In:** the combined table (which has a `cohort` column: CS1 or CS2) and the
  feature columns.
- **Out:** a dict of AUCs — `{"CS1->CS2": ..., "CS2->CS1": ...}`.
- **How:** for each direction, fits an ElasticNet LR on the whole training cohort
  and scores the whole test cohort. Result is asymmetric: **CS2→CS1 = 0.906**
  (strong), **CS1→CS2 = 0.617** (weak) — a real, documented limitation.

### Supporting helpers
- `make_lr(kind)` — builds the model pipeline: `StandardScaler` + Logistic
  Regression. `kind="plain"` is a normal LR; `kind="elasticnet"` adds ElasticNet
  regularisation (`penalty="elasticnet", solver="saga", l1_ratio=0.5`). Plain
  scores 0.854, ElasticNet 0.852 — a tie, but ElasticNet is sparser and easier
  to interpret.
- `subject_table(df, cols)` — collapses the session rows down to **one row per
  subject** by averaging features, keeping each subject's label and cohort.
- `feature_list(df)` — lists the numeric feature columns, excluding ID/label/
  cohort columns so they can never leak into the model.
- `report(df, cols, title, kind)` — runs items 1–5 and prints the block for one
  model configuration.

---

## Pseudo Logic

Plain-English, numbered steps for the whole module:

1. **Load and combine.** Read the CS1 and CS2 enhanced feature files, tag each
   with its cohort, and stack them together.
2. **Collapse to people.** Average each subject's sessions into a single row, so
   we have exactly one row per person (85 rows) with their features, their true
   label, and their cohort.
3. **Pick a model.** Build a scale-then-classify pipeline — either a plain
   Logistic Regression or the sparser ElasticNet version.
4. **Measure the wobble (repeated CV).** For each of 15 random seeds:
   a. Shuffle the 85 people and deal them into 5 folds (whole people only —
      never split one person across folds).
   b. For each fold, train on the other 4 folds and predict this fold, so every
      person gets one honest "unseen" score.
   c. Compute the AUC for this seed.
   Then report the mean (0.854) and standard deviation (0.020) across the 15.
5. **Draw the error bars (bootstrap CI).** Take the pooled unseen predictions,
   resample the people with replacement 2000 times, recompute the AUC each time,
   and report the middle 95% as the confidence interval [0.78, 0.94].
6. **Check the probabilities (calibration).** Compute the Brier score (0.144)
   and the sensitivity at 90% specificity (0.738).
7. **Test cross-cohort transfer (LOCO).** Train on CS1, test on CS2 (0.617);
   then train on CS2, test on CS1 (0.906). Report both, and flag the gap.
8. **Prove it is not luck (permutation test).** 500 times: scramble the true
   labels, rerun the whole cross-validation, and see if the scrambled score can
   match the real one. It almost never can, giving p = 0.002.
9. **Compare plain vs ElasticNet.** They score about the same (0.854 vs 0.852),
   so we keep ElasticNet for its simpler, more interpretable model.
10. **Print the honest headline:**
    *"AUC ≈ 0.85, 95% CI [0.78–0.94], permutation p = 0.002."*

---

## Data & CV safety rules (do not break)

1. **Group by `pID` in every split** — via `grouped_folds`. A subject's rows
   never straddle train and test.
2. **`grouped_folds` must shuffle by seed** — otherwise repeated CV reports a
   fake std of 0.
3. **`StandardScaler` lives inside the Pipeline** — it is fit only on training
   rows, never on the held-out fold.
4. **The bootstrap resamples the pooled subject-level predictions**, and the
   permutation test shuffles labels then reruns the *entire* CV — no shortcut
   that reuses a single fit.
