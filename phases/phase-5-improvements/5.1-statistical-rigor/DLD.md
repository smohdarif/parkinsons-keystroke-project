# DLD — Detailed-Level Design

**Statistical Rigor**
Module: *planned* `scripts/run_baselines_rigorous.py`
Status: 🔲 Not started

---

## Planned functions

### `repeated_group_cv(X, y, groups, model_factory, n_repeats=20)`
Runs 5-fold `GroupKFold` `n_repeats` times, each with a different seed. Returns
the array of per-seed AUCs and the pooled OOF probability matrix
`(n_repeats, n_subjects)`.

### `bootstrap_ci(y_true, y_prob, groups, metric, n_boot=1000, alpha=0.05)`
Resamples **subjects** (not rows) with replacement `n_boot` times, recomputes
`metric` on each resample, returns the (lower, upper) percentile bounds. Uses
bias-corrected and accelerated (BCa) intervals when the metric is skewed.

### `permutation_pvalue(X, y, groups, model_factory, n_perm=1000)`
Shuffles `y` while preserving `groups` (subject-level shuffle, not row-level).
For each permutation, runs the outer CV and stores the AUC. Empirical p-value =
`(1 + n_perm_ge_observed) / (1 + n_perm)`.

### `nested_cv(X, y, groups, model_factory, param_grid, outer_splits=5, inner_splits=3)`
For each outer split, runs `GridSearchCV(cv=GroupKFold(inner_splits))` on the
outer training fold, refits with best params, predicts on the outer test fold.
Returns pooled OOF predictions + the winning param set per outer fold.

### `leave_one_cohort_out(df_cs1, df_cs2, model_factory)`
Two trains and two tests: CS1 → CS2, and CS2 → CS1. Returns AUC + all metrics
for each direction, plus the mean.

### `calibrate_and_score(X, y, groups, model_factory)`
Wraps the model in `CalibratedClassifierCV(method="isotonic")` inside the outer
CV. Returns Brier score, reliability-diagram data, and
**sensitivity @ 90% specificity** (interpolated on the ROC).

### `build_model_factory(name)`
Returns a callable that produces a fresh un-fit `Pipeline([StandardScaler, model])`
for the given name. Names: `"LR_L2"`, `"LR_ElasticNet"`, `"RF"`,
`"XGB_regularised"`.

### `build_param_grid(name)`
Returns the grid appropriate for that model (see `PRD.md` R4).

---

## Main block

1. Load and combine `cs1_enhanced_features.csv` + `cs2_enhanced_features.csv`.
2. Build session-level and subject-level tables (reuse Phase 3 helpers).
3. For each model in `["LR_L2", "LR_ElasticNet", "RF", "XGB_regularised"]`:
   1. `repeated_group_cv` → per-seed AUCs.
   2. `bootstrap_ci` on the pooled OOF from the median seed.
   3. `nested_cv` → tuned OOF and winning params.
   4. `calibrate_and_score` → Brier, reliability, sensitivity@90 spec.
4. `permutation_pvalue` on the best model only (cheapest sane variant).
5. `leave_one_cohort_out` on the best model.
6. Save the four result files listed in `HLD.md`.

---

## Pseudo Logic

1. Load enhanced features; make session-level and subject-level tables.
2. For every model:
   1. Repeat 5-fold GroupKFold 20 times with different seeds; collect AUCs and
      pooled OOF probabilities.
   2. Bootstrap 1,000 times over subjects on the OOF probabilities to get
      95% CIs on AUC, Sensitivity, Specificity, PPV, NPV, Brier.
   3. Run nested CV once with an inner GroupKFold GridSearch, keep the OOF
      predictions and the best params.
   4. Fit `CalibratedClassifierCV(isotonic)` inside the outer CV; compute
      Brier, sensitivity@90-specificity, and reliability-diagram data.
3. Permute subject labels 1,000 times, rerun the outer CV each time on the
   best model, record AUC; the empirical p-value is the fraction of permuted
   AUCs ≥ the observed AUC.
4. Retrain-and-test cross-cohort (CS1 ↔ CS2); record AUC.
5. Save four result files and print the headline line.

---

## Data & CV safety rules (do not break)

1. **Group by `pID` in every splitter**, inner and outer. Never mix a subject
   across train and test.
2. **Bootstrap resamples subjects**, never rows.
3. **Permutation shuffles labels at the subject level** (keep all of a
   subject's sessions on one label).
4. **`StandardScaler` and `CalibratedClassifierCV` are inside the Pipeline** —
   never fit on data that leaks into the test fold.
5. **Nested CV**: the outer test fold is never seen by the tuner.
