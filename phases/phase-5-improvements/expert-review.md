# Phase 5 — Expert Review & Improvement Roadmap

**Author:** ML + Parkinson's-domain expert review
**Date:** 2026-07-07
**Scope:** End-to-end audit of the keystroke-based PD detection pipeline, with a
prioritised roadmap for lifting the honest subject-level AUC beyond the current
**0.880** and — more importantly — quantifying the uncertainty around it.

---

## Executive Verdict

The trustable metric today is **Subject-level Logistic Regression:
AUC = 0.880, Accuracy = 0.871, F1 = 0.867**, produced by `run_baselines.py`
with `GroupKFold` by `pID`, `StandardScaler` inside the pipeline, and
subject-level feature aggregation. That already **matches or slightly beats
Giancardo et al. 2016 (~0.81 AUC)** on the same MIT neuroQWERTY data. The
project is in a credible zone.

Three observations set the improvement strategy:

1. **N = 85 subjects, 34 features.** At this ratio a single 5-fold GroupKFold has
   an AUC standard error of roughly ±0.04–0.06. The reported 0.88 could
   plausibly be anywhere from **0.82 to 0.93**. The single most important
   improvement is not the mean — it is putting a confidence interval on it.
2. **LR (0.88) > RF (0.81) ≈ XGB (0.81) at subject level.** That inversion says
   tree models are overfitting at this N; linear-in-scaled-features is doing
   most of the work. Gains will therefore come from **better disease-specific
   features + regularisation + aggregation**, not "throw a bigger model at it."
3. **Real PD-domain signal is being left on the table.** Backspaces are filtered
   out before feature extraction (they carry error-rate signal); there are no
   digraph / bigram features; no within-session temporal-trend features
   (bradykinesia's core signature); no long-range-correlation features (DFA); no
   probability-level session aggregation; and the Tappy dataset is downloaded
   but unused.

---

## 1. Statistical Rigor (Do This First — "Free" Accuracy)

Before adding any features, quantify what the current 0.88 actually means. At
N = 85, several current numbers are within noise of each other.

### 1.1 Repeated GroupKFold + bootstrap CI
Wrap the CV loop in `run_baselines.py` with 10–20 different `random_state`s
(shuffle groups before splitting), then report **mean ± std** and a
**bias-corrected bootstrap 95% CI** on the out-of-fold AUC. Expect the true CI
to be roughly `[0.79, 0.94]`.

### 1.2 Nested CV for hyperparameter tuning
Currently `LogisticRegression()` uses defaults, `RandomForest` uses
`n_estimators=300` defaults, and `XGBoost` uses `scale_pos_weight=1.5`.
Add an *inner* GroupKFold with `GridSearchCV`:

- **LR:** `C ∈ {0.01, 0.1, 1, 10}`, `penalty ∈ {l2, l1, elasticnet}`,
  `l1_ratio ∈ {0.2, 0.5, 0.8}`
- **XGB:** `max_depth ∈ {2, 3}`, `min_child_weight ∈ {3, 5, 10}`,
  `learning_rate ∈ {0.03, 0.1}`, `subsample = 0.7`, `colsample_bytree = 0.7`,
  `n_estimators` via `early_stopping_rounds`

Never tune on the outer test fold.

### 1.3 Permutation test
Shuffle `y` 1,000 times and rerun CV. The empirical p-value on AUC should be
< 0.001 if the signal is real. This is the single strongest anti-leakage /
anti-overfit sanity check for a small-N study.

### 1.4 Leave-One-Cohort-Out (LOCO) evaluation
`results/dataset_shift.csv` already shows KS-significant shift between CS1 and
CS2 on `cv_flight` and `iqr_hold`. Report AUC when trained on CS1 → tested on
CS2 (and vice versa). If it drops from 0.88 to ~0.75, pooled GroupKFold is
optimistic; if it holds, the model has real cross-cohort generalisation.

### 1.5 Calibration + medical operating point
Add `CalibratedClassifierCV(method="isotonic", cv=inner_gkf)`. Report:

- Brier score
- **Sensitivity at fixed 90% specificity** (standard clinical benchmark)
- Reliability diagram

Also: the current threshold sweep uses XGB, the *worst* model. Sweep **LR**
instead, or all three.

---

## 2. Feature Engineering — Highest ROI Domain-Specific Features

The current 34 features are strong on **static aggregate statistics** but miss
most of the **temporal / dynamical** signal that neurologists actually target.
Bradykinesia and rigidity express themselves in **how the signal evolves within
a session**, not in its overall mean. Adding 5–10 well-chosen ones is the most
likely path from 0.88 → 0.90–0.93.

### 2.1 Within-session temporal-trend features (bradykinesia proxy)
Compute for hold-time and flight-time series `x[0..N-1]`:

- **Linear slope** `β` from `x ~ index` (seconds per keystroke)
- **First-third vs last-third ratio** of mean and std
- **Rolling-window CV** at window sizes 30, 60, 120 keys → mean, std, and slope
  of CV over windows
- **Detrended Fluctuation Analysis (DFA) exponent α** — PD keystroke series
  typically show altered long-range correlation (α closer to 0.5 or > 1 vs
  healthy ~0.75). Use `nolds.dfa`.
- **Multiscale Entropy (MSE)** at scales 1–5 — complements the single-scale
  SampEn already present.

### 2.2 Digraph / bigram-specific timing features
Every PD paper after 2016 uses these; the project has none. On the raw keystroke
stream, for the top-N most common bigrams (say the top 20 across the corpus):

- Mean and CV of press-to-press latency for each bigram
- Alternatively, group by hand transitions: **same-hand-same-finger,
  same-hand-different-finger, cross-hand** press latencies. The
  **same-hand-same-finger** category is especially sensitive to bradykinesia.

At N = 85 raw bigram counts risk overfitting — aggregating into 4–6
hand-transition-type buckets is safer than raw bigrams.

### 2.3 Backspace / error features (currently discarded!)
`FLT_NO_BACK` in `nqDataLoader.filtData()` drops backspaces before features run.
But **error rate and correction latency are documented PD signals** (Adams 2017,
Iakovakis 2018). Compute **before** filtering:

- `backspace_rate` = backspaces / total keys
- `mean_correction_latency` = time from erroneous key to backspace
- `mean_resume_latency` = time from backspace to next content key
- `backspace_burst_count` = runs of ≥ 2 consecutive backspaces

### 2.4 Enhanced pause structure
Current: `pause_count`, `pause_ratio`, `pause_mean` at threshold 0.5s. Add:

- Fractions at multiple thresholds: `> 1s`, `> 2s`, `> 3s`
- **Typing burst statistics** — segment the session by pauses; report
  `n_bursts`, `mean_burst_length_keys`, `mean_burst_duration`,
  `burst_length_cv`. PD patients tend to have shorter, more variable bursts.

### 2.5 Nonlinear dynamics on hold / flight series
Cheap, well-motivated additions:

- **Poincaré-plot SD1, SD2, SD1/SD2** of hold-time successive pairs
  (borrowed from HRV; captures short-term vs long-term variability)
- **RMSSD** — root-mean-square of successive differences
- **Permutation entropy** (order 3, delay 1) — cheap, robust, complements SampEn
- **Lag-1 autocorrelation** of hold and flight (already computed in
  `build_master_dataset.py` but not merged into the enhanced pipeline)

### 2.6 Between-session variability (only for CS1 subjects with 2 sessions)
The current subject-level aggregation is `groupby("pID").mean()` — which
discards session-to-session variance. But **on/off-medication fluctuation and
day-to-day motor variability are themselves PD-informative**. Compute per
subject:

- std of `mean_hold` across their sessions
- std of `hold_mean_asymmetry` across sessions

For single-session subjects (all of CS2), impute with cohort median or use a
boolean `has_repeat_session` flag.

### 2.7 Feature to deprioritise
**Typing speed / `keys_per_second`** correlates strongly with age, education,
and computer familiarity — it is a confound, not a symptom marker. Consider a
partial-residual version, or drop it as a sensitivity analysis.

---

## 3. Modeling Improvements

Given LR is the best model, the plan is not "bigger models" but "smarter linear
+ smarter aggregation."

### 3.1 Session-probability aggregation (instead of feature-mean aggregation)
Currently `aggregate_by_subject()` averages features → one row per subject → one
prediction. Better:

- Train a session-level model with GroupKFold (session AUC = 0.809 today).
- OOF probability per session, then aggregate per subject with `mean`, `max`,
  and `mean + std` — these three subject-scores usually beat feature-averaging
  by 0.01–0.03 AUC.
- For subjects with ≥ 2 sessions, `median` and `max` are more robust than
  `mean`.

Even better: **Multiple-Instance Learning (MIL)** — treat each subject as a bag
of sessions. `mi-svm` or a simple learned attention-weighted mean over sessions
works well at this N.

### 3.2 Regularised linear model with feature selection
34 features / 85 subjects ≈ 0.4 features-per-subject — tight. Use **ElasticNet
LR** (`penalty="elasticnet", l1_ratio ∈ {0.3, 0.5, 0.7}`) inside the pipeline.
Expect identical AUC with 8–12 non-zero coefficients, dramatically better
interpretability, and lower variance across seeds.

### 3.3 Stacked / calibrated ensemble
A tuned, calibrated LR + a heavily-regularised calibrated XGB (max_depth = 2,
subsample = 0.7) averaged at the probability level usually gains 0.005–0.015
over the best single model. Small but real.

### 3.4 Class weighting
Session-level split is 60 PD / 56 HC — barely imbalanced.
`class_weight="balanced"` is helpful but not critical. XGB's
`scale_pos_weight = 1.5` is arbitrary; compute it from the data:
`scale_pos_weight = n_neg / n_pos = 56 / 60 ≈ 0.93`.

### 3.5 Deep learning — recommendation: don't (yet)
At N = 85 with a 34-feature tabular input, any DL model will overfit unless the
task is sequence modelling on raw keystrokes with heavy augmentation. If you
try: a **1D-CNN over the raw hold/flight sequence with key-hand-embedding** and
augmentations (drop random keys, jitter timing by ±5%, reverse windows) is the
most viable path. Expected gain is small and validation cost is high.

---

## 4. External Validation & Cross-Dataset Transfer

### 4.1 Use Tappy as external test set (major project win)
`data/tappy(...)` already contains ~622 files. The Tappy dataset (Adams 2017)
has ~200+ subjects with self-reported PD and includes hold time, digraph
latency, and hand. It's mobile taps, so absolute timings aren't comparable, but
**relative / normalised features (asymmetry, CV, entropy) should transfer**.
Suggested protocol:

- Train on MIT (all 85 subjects)
- Evaluate zero-shot on Tappy (subject-level)
- Report AUC drop. Anything > 0.70 is a major result.

### 4.2 IKDD — keep it out
Phase 4.1 correctly identifies that IKDD synthesises timestamps → source-
signature leakage. Do **not** try to rehabilitate this. Consider deleting the
master-dataset build path so it cannot be accidentally run.

---

## 5. Code / Reproducibility Fixes

These are not accuracy improvements but they gate whether accuracy is
defensible.

### 5.1 Reproduce `cs1_features.csv` / `cs2_features.csv`
The entire pipeline consumes these two CSVs, but **no script in the repo
generates them**. This is a reproducibility blocker. Extract the generation
into `scripts/base_features.py` and add it to the canonical run order in
`phases/CLAUDE.md`.

### 5.2 Remove or fence off invalid scripts
Delete or move to `scripts/legacy/`:

- `build_master_dataset.py` (mislabels all MIT as PD; source confound)
- `run_80_20_split.py` (patient leakage via random session split)
- `optimize_pipeline.py` (session-level tuning with no groups)
- `run_robust_ensemble.py` (uses invalid master dataset)

### 5.3 Fix the threshold-sweep target
```132:133:scripts/run_baselines.py
    name = "XGBoost" if XGB_AVAILABLE else "RandomForest"
    clf = build_models()[name]
```
Sweeping on XGB when LR is the best model gives misleading operating points.
Sweep the best model per the CV results, or sweep all three.

### 5.4 Single canonical results file
Right now `results/metrics/model_performance_cv.csv` is the source of truth;
`results/model_performance.csv` and `results/split_80_20_performance.csv`
contain weaker / leaky numbers that could be misread. Delete them or move them
to `results/legacy/`.

---

## 6. Confounds Not Yet Addressed

- **Age & sex.** MIT GT files don't include age/sex, so adjustment isn't
  possible today. Contact the neuroQWERTY authors or accept as a limitation. If
  typing speed and hold time correlate with age > 0.4 in general populations,
  some of the "PD signal" could be age.
- **Cohort (CS1 vs CS2).** KS test says they differ. Add a `cohort` covariate
  to LR and see if effect sizes on the top features shrink. If they do, some of
  the signal is cohort artefact (different recruitment, different device).
- **Handedness.** `hold_mean_asymmetry` implicitly assumes right-handed touch
  typing (QWERTY LEFT_HAND / RIGHT_HAND assignment). Left-handed subjects and
  non-touch-typists violate this. The current `abs()` is sign-invariant (good);
  consider adding a "which hand is dominant hold-time-wise" flag.

---

## 7. Prioritised Roadmap (Expected AUC & Effort)

| # | Change | Est. AUC gain | Effort | Priority |
|---|---|---|---|---|
| 1 | Repeated GroupKFold + bootstrap CI + permutation test | 0 (but tells you the true CI) | 1 day | **Do first** |
| 2 | Nested CV + ElasticNet LR + tuned regularised XGB | +0.01–0.02 | 1 day | **Do first** |
| 3 | Session-probability aggregation (mean/max/std) + subject metamodel | +0.01–0.03 | 1 day | High |
| 4 | Within-session temporal features (slopes, DFA, MSE) | +0.02–0.04 | 2 days | High |
| 5 | Backspace / error-rate features (bypass `FLT_NO_BACK`) | +0.01–0.03 | 1 day | High |
| 6 | Digraph / hand-transition timing (4–6 buckets) | +0.01–0.03 | 2 days | High |
| 7 | Leave-One-Cohort-Out validation | 0 (external validity) | 0.5 day | High |
| 8 | Calibration + sensitivity @ 90% specificity | 0 (clinical validity) | 0.5 day | Medium |
| 9 | Poincaré, permutation entropy, RMSSD, lag-1 AC | +0.005–0.015 | 1 day | Medium |
| 10 | Between-session variance features | +0.005–0.01 | 0.5 day | Medium |
| 11 | Tappy as external test set | 0 (external validation) | 3–5 days | Medium |
| 12 | Reproduce `cs1_features.csv` generator | 0 (reproducibility) | 1 day | Medium |
| 13 | Fence off invalid scripts / master dataset | 0 (correctness) | 0.5 day | Medium |
| 14 | 1D-CNN on raw sequences w/ augmentation | +0.00–0.03 (or −0.05) | 5+ days | Low |

**Realistic ceiling:** with items 1–10 done well, expect a defensible
**AUC ≈ 0.90–0.93 with a tight 95% CI**, plus a proper LOCO number and a Tappy
external number. That would be a **publication-competitive** result on this
dataset.

---

## 8. One Warning About "Accuracy"

The user asked about "output accuracy," which currently reads Subject-level
Accuracy = 0.87. Two things to remember for a medical-screening application:

1. **Recall (sensitivity) matters more than accuracy.** The current subject-
   level LR recall is 0.857 — meaning ~14% of PD patients are missed. Depending
   on the intended use (screening tool → recall-first), lower the decision
   threshold and report sensitivity / specificity / NPV / PPV at that
   threshold, not accuracy.
2. **AUC is threshold-independent and less inflatable at small N.** Report AUC
   as the headline, accuracy as secondary, and always with CIs.

---

## 9. Suggested Phase-5 Module Structure

To match the project's existing phases/modules convention, this roadmap breaks
naturally into three modules:

| Module | Folder | Scope |
|---|---|---|
| 5.1 | `phase-5-improvements/5.1-statistical-rigor` | Items 1, 2, 7, 8 (repeated CV, nested tuning, LOCO, calibration) |
| 5.2 | `phase-5-improvements/5.2-domain-features-v2` | Items 3, 4, 5, 6, 9, 10 (temporal, digraph, backspace, non-linear) |
| 5.3 | `phase-5-improvements/5.3-external-validation` | Item 11 (Tappy protocol) + item 12 (base-feature generator) |

Items 13 (fence-off) and the threshold-sweep fix (5.3) belong as small
housekeeping tickets under 5.1.

---

## References

- Giancardo, L. *et al.* (2016). *Computer keyboard interaction as an indicator
  of early Parkinson's disease.* Scientific Reports 6, 34468.
- Adams, W. R. (2017). *High-accuracy detection of early Parkinson's disease
  using multiple characteristics of finger movement while typing.* PLOS ONE.
- Iakovakis, D. *et al.* (2018). *Touchscreen typing-pattern analysis for
  detecting fine motor skills decline in early-stage Parkinson's disease.*
  Scientific Reports 8, 7663.
- Arroyo-Gallego, T. *et al.* (2017). *Detection of motor impairment in
  Parkinson's disease via mobile touchscreen typing.* IEEE TBME 64(9).
- Papadopoulos, A. *et al.* (2019). *Unobtrusive detection of Parkinson's
  disease from multi-modal and in-the-wild sensor data.* KDD 2019.
