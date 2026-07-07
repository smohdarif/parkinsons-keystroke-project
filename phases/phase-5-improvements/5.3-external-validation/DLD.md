# DLD — Detailed-Level Design

**External Validation**
Modules: *planned* `scripts/external_validation_tappy.py`,
                   `scripts/base_features.py`
Status: 🔲 Not started

---

## Planned functions — `external_validation_tappy.py`

### `load_tappy_metadata(users_dir) -> DataFrame`
Reads Tappy user-info files (one per user). Extracts: `user_id`,
`is_parkinsons ∈ {0, 1}`, `sex`, `age_band`, `impact` (hand primarily
affected), `updrs` if present. Returns one row per user.

### `load_tappy_session(txt_path) -> dict`
Tappy file line format (tab-separated):
`user_id, date, timestamp, hand, hold_time, direction, latency, flight_time`.
Rebuild `press_times` as `cumulative_sum(latency)` starting from 0 (or from
`timestamp` if present). Returns `(user_id, keys=hand_labels, hold_times,
press_times, release_times = press_times + hold_times)`.

### `tappy_v2_features(session) -> dict`
Reuses Module 5.2's extractors where semantically possible. Marks unavailable
features by returning `NaN` with a bit flipped in a parallel
`feature_available_mask`. Specifically:
- **Available on Tappy:** all statistical features (mean, CV, IQR, skew,
  kurt, entropy), SampEn, MSE, DFA, RMSSD, Poincaré, permutation entropy,
  extended pause thresholds, burst statistics, cross-hand vs same-hand
  transition latencies (Tappy's L/R hand column is enough), backspace-rate
  proxy (if Tappy exposes backspace events).
- **Unavailable on Tappy:** `same_hand_same_finger` vs `same_hand_diff_finger`
  split (Tappy doesn't preserve key identity), digraph-specific features.

### `build_tappy_feature_table(users_df, sessions_root) -> DataFrame`
For every user, aggregate their sessions into feature rows, join with label
metadata. Save to `data/processed/tappy_features_v2.csv`.

### `impute_missing_columns(tappy_df, mit_train_medians) -> DataFrame`
Fill missing columns using MIT training medians (loaded from a pickle produced
during training). Never uses Tappy's own statistics for imputation.

### `zero_shot_evaluate(mit_features_df, tappy_features_df) -> DataFrame`
1. Refit the Module 5.1 winning pipeline (scaler + calibrated classifier) on
   **100% of MIT subjects**.
2. Predict on Tappy subject-level rows.
3. Report AUC, sensitivity @ 90% specificity, PPV, NPV, Brier, plus the AUC
   drop from the internal-CV number.

### `run_ablation_without_imputed(...)`
Same as above but drop any Tappy row missing more than K columns instead of
imputing. Reports how much of the AUC was carried by imputed features.

---

## Planned functions — `base_features.py`

### `compute_base_features(file_path) -> dict`
Reproduces the 16 base features that live in `cs1_features.csv` /
`cs2_features.csv` today: `mean_hold`, `std_hold`, `median_hold`, `p10_hold`,
`p25_hold`, `p75_hold`, `p90_hold`, `mean_press_latency`, `std_press_latency`,
`mean_release_latency`, `std_release_latency`, `mean_flight_time`,
`std_flight_time`, `typing_duration`, `keys_per_second`, `total_keys`.

### `attach_ground_truth(features_df, gt_csv) -> DataFrame`
Join with `GT_DataPD_MIT-CS*PD.csv` on `pID`, add `label` (True/False → 1/0).

### `build(raw_dir, gt_csv, out_csv)`
Composes the two functions above. Writes `cs1_features.csv` or
`cs2_features.csv`. On first run, prints a diff summary against the checked-in
file so any drift is visible.

---

## Repository hygiene work

Move to `scripts/legacy/` with a top-level README documenting why each is
invalid:

- `build_master_dataset.py` — mislabels all MIT sessions as PD; source
  confound with IKDD.
- `run_80_20_split.py` — random session-level split; patient leakage.
- `optimize_pipeline.py` — session-level GridSearchCV; no group awareness.
- `run_robust_ensemble.py` — depends on the invalid master dataset.
- `debug_labels.py` — utility on the invalid master dataset.
- `train_advanced.py` — cross-cohort session-level split without subject
  grouping.

Also small in-place edits:

- `run_baselines.py` — change threshold-sweep model from XGBoost to the best
  CV model (LR), or sweep all three.
- `phases/CLAUDE.md` — add `python3 scripts/base_features.py` as step 0 of
  the canonical run order.

---

## Pseudo Logic

### External validation
1. Load MIT v2 features (`cs1_features_v2.csv`, `cs2_features_v2.csv`) and
   aggregate to subject level.
2. Refit the Module 5.1 winning pipeline on all MIT subjects; also fit
   isotonic calibration on MIT-only inner folds. Save training-set medians
   for every feature column.
3. Parse Tappy user metadata → user-level label table.
4. For every Tappy user, compute session features (reusing v2 extractors
   where semantically valid), aggregate to user level.
5. Mask + impute Tappy columns using the saved MIT training medians.
6. Predict on Tappy → compute all metrics.
7. Repeat step 6 in an ablation mode that drops imputed columns instead of
   filling them; report both numbers.
8. Save `external_validation_tappy.csv`.

### Base features
1. For every raw MIT keystroke file, compute the 16 base features.
2. Join with ground-truth CSV to attach `pID`, `gt`, `label`.
3. Save `cs1_features.csv` / `cs2_features.csv`.
4. Diff against the checked-in file; log any drift.

---

## Data & correctness rules (do not break)

1. **Tappy is zero-shot.** Never fit any part of the model on Tappy.
2. **Imputation uses MIT training medians only.** Not Tappy medians.
3. **Aggregate at the subject / user level** before computing metrics.
4. **Legacy scripts stay out of the canonical run order.** Never re-import
   from them.
5. **Base features must be reproducible byte-for-byte, or the diff must be
   documented in the module's TRACKER.md.**
