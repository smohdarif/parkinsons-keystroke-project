# DLD — Detailed-Level Design

**Domain Features v2**
Module: *planned* `scripts/domain_features_v2.py`
Status: 🔲 Not started

---

## Planned functions

### `load_raw_with_backspaces(file_path)`
Wraps `nqDataLoader.loadDataFile()` with the filter mask
`FLT_NO_MOUSE | FLT_NO_LONG_META` **only** — omits `FLT_NO_BACK`. Returns
`(keys, hold_times, press_times, release_times, is_backspace_mask)`.

### `temporal_trend_features(ht, ft) -> dict`
For hold-time series `ht` and flight-time series `ft`:
- `hold_slope`, `flight_slope`: `linregress(index, series).slope`
- `hold_first_third_last_third_mean_ratio`, ..._std_ratio (same for flight)
- Rolling CV at window sizes 30, 60, 120 → mean, std, and slope of CV. Skip
  windows if `len(series) < window`.

### `nonlinear_features(ht, ft) -> dict`
- `dfa_hold`, `dfa_flight`: `nolds.dfa(series)` — fall back to `np.nan` and
  `imputed_dfa=1` flag if `nolds` unavailable.
- `mse_hold_scale_{1..5}`: SampEn at each scale (coarse-graining then SampEn).
- `perm_entropy_hold` (order 3, delay 1).
- `poincare_sd1_hold`, `poincare_sd2_hold`, `poincare_ratio_hold`.
- `rmssd_hold`.
- `lag1_acf_hold`, `lag1_acf_flight`.

### `hand_transition_features(keys, press_times) -> dict`
Iterate pairs `(keys[i-1], keys[i])`, assign each to a bucket via QWERTY
finger map:
- `same_hand_same_finger` (e.g. `q → a`, `p → semicolon`)
- `same_hand_diff_finger`
- `cross_hand`

Return mean and CV of `press_times[i] - press_times[i-1]` per bucket, plus
overall latency mean/CV.

### `backspace_features(keys, press_times, is_backspace) -> dict`
- `backspace_rate = sum(is_backspace) / len(keys)`
- `mean_correction_latency = mean(press_time[bs_i] - press_time[bs_i - 1])`
- `mean_resume_latency = mean(press_time[next_content_i] - press_time[bs_i])`
- `backspace_burst_count = number of runs of ≥ 2 consecutive backspaces`

### `extended_pause_features(flight) -> dict`
- `pause_frac_gt1s`, `pause_frac_gt2s`, `pause_frac_gt3s`
- Bursts (segments between pauses > 1 s): `n_bursts`, `mean_burst_length_keys`,
  `mean_burst_duration`, `burst_length_cv`.

### `between_session_features(session_df) -> DataFrame`
Post-merge step. Group by `pID`; compute per-subject std of `mean_hold`,
`hold_mean_asymmetry`, `cv_hold`, `pause_ratio`. Broadcast back to each session.
Single-session subjects: fill with cohort median. Add
`has_repeat_session ∈ {0, 1}`.

### `extract_v2(file_path) -> dict`
Composes the six extractor functions above into one feature dictionary per
session. Handles degenerate sessions (< 5 keystrokes → return `None`).

### `build(existing_csv, raw_dir, out_csv)`
Same shape as Phase 2's `enhanced_features.build`: load existing v1 CSV, run
`extract_v2` on all raw files, merge on `filename`, then apply
`between_session_features`, then write out.

---

## Main block

1. `os.makedirs("data/processed", exist_ok=True)`
2. `build("data/processed/cs1_enhanced_features.csv", "…/MIT-CS1PD/…", "data/processed/cs1_features_v2.csv")`
3. `build("data/processed/cs2_enhanced_features.csv", "…/MIT-CS2PD/…", "data/processed/cs2_features_v2.csv")`

---

## Pseudo Logic

1. For each raw keystroke file:
   1. Load with mouse and long-meta filtered out but **backspaces kept**.
   2. Split into `content` and `backspace` events using the mask.
   3. On the content-only series, compute:
      - temporal trend features
      - non-linear features
      - hand-transition-bucket features
      - extended pause / burst features
   4. On the backspace-aware full stream, compute error features.
   5. Combine into a single dict; keep `filename`.
2. Merge new dict rows onto the existing Phase-2 enhanced CSV by `filename`.
3. Broadcast between-session variability per subject; impute for singletons.
4. Save `cs*_features_v2.csv`.

---

## Data & correctness rules (do not break)

1. **Backspaces must be extracted before filtering.** Do not reuse
   `getDataFiltHelper` directly for error features — it drops them.
2. **Session order matters** for temporal features. Sort by `press_time`
   before computing slopes and rolling windows.
3. **Degenerate sessions (< 5 valid keystrokes) return None** — do not emit
   NaN-only rows that break downstream evaluators.
4. **All new features must be scalar per session.** Rolling stats are
   summarised, never emitted as sequences.
5. **Between-session features do not leak label information.** They aggregate
   *features* across a subject's sessions, not labels.
