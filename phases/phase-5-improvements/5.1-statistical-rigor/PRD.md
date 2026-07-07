# PRD — Statistical Rigor

**Product Requirements Document**
Module: *planned* `scripts/run_baselines_rigorous.py`
Status: 🔲 Not started

---

## What is this, in one sentence?

Take the current honest headline number (subject-level AUC ≈ 0.88) and **put a
confidence interval around it**, so we know whether it is really 0.88 — or
whether we just got lucky on one random split.

---

## The Problem

The Phase 3 baseline reports a single 5-fold GroupKFold AUC of **0.880**. At
**N = 85 subjects**, this single-split number has a standard error of roughly
±0.04–0.06. In practice, the true AUC could sit anywhere from about **0.79 to
0.94**. Two direct consequences:

1. Any Phase 5.2 feature gain of +0.01–0.02 is *inside the noise* of the
   current point estimate — we cannot tell if a new feature actually helped.
2. Reviewers and clinicians expect a **confidence interval, a permutation p-value,
   and an external-cohort check** on any medical-screening claim. The project
   does not report these yet.

Additionally, all three models today use library defaults; no hyper-parameter
tuning has been done under a leakage-safe protocol. And the current threshold
sweep runs on XGBoost — the *worst* of the three models — instead of on the
best model (LR).

---

## Requirements (numbered)

- **R1 — Repeated GroupKFold.** Run 5-fold GroupKFold across 10–20 different
  `random_state`s and report **mean ± std** of the out-of-fold AUC.
- **R2 — Bootstrap 95% CI.** Compute a bias-corrected bootstrap 95% CI on the
  subject-level OOF AUC (bootstrap over subjects, not over sessions).
- **R3 — Permutation test.** Shuffle labels ≥ 1,000 times, rerun CV, and report
  an empirical p-value. Must be < 0.001 for the headline claim to stand.
- **R4 — Nested cross-validation.** Inner GroupKFold on the training folds for
  hyper-parameter search; outer GroupKFold for unbiased evaluation. Applies to
  LR (`C`, `penalty`, `l1_ratio`), RF (`max_depth`, `min_samples_leaf`), and
  XGB (`max_depth`, `min_child_weight`, `learning_rate`, `n_estimators` via
  early stopping).
- **R5 — Leave-One-Cohort-Out (LOCO).** Train on CS1 → test on CS2 (and vice
  versa). Report the AUC drop as a cross-cohort generalisation sanity check.
- **R6 — Probability calibration.** Wrap each model in
  `CalibratedClassifierCV(method="isotonic", cv=inner_gkf)`. Report **Brier
  score** and a **reliability diagram**.
- **R7 — Clinical operating point.** Report **sensitivity at fixed 90%
  specificity**, plus PPV and NPV at that point.
- **R8 — Fix the threshold sweep target.** Sweep the best model per the CV
  results (LR today), not XGBoost. Or sweep all three.

---

## In Scope

- A new script (or an extended version of `run_baselines.py`) that produces
  point estimates **plus** 95% CIs, permutation p-values, LOCO metrics, and
  calibration curves.
- ElasticNet LR, regularised XGB, and calibrated variants inside nested CV.
- CSV + PNG output for the reliability diagram and CI tables.

## Out of Scope

- New features (that is Module 5.2).
- External dataset (that is Module 5.3).
- Any deep-learning model.

---

## Definition of Done

One command produces:

1. `results/metrics/model_performance_rigorous.csv` — mean, std, 95% CI on
   AUC, Accuracy, F1, Sensitivity, Specificity, Brier — for every model at
   both session and subject level.
2. `results/metrics/permutation_pvalue.csv` — p-values per model.
3. `results/metrics/loco.csv` — CS1→CS2 and CS2→CS1 AUC.
4. `results/figures/reliability_<model>.png` — calibration plots.
5. A single line in the terminal: **"Subject-level LR AUC = 0.XXX
   [95% CI 0.YYY – 0.ZZZ], permutation p = 0.WWW."**

Success criterion: the 95% CI's lower bound is **≥ 0.80**, and the permutation
p-value is **< 0.001**.
