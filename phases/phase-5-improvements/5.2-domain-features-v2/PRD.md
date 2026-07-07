# PRD — Domain Features v2

**Product Requirements Document**
Module: *planned* `scripts/domain_features_v2.py`
Status: 🔲 Not started

---

## What is this, in one sentence?

Add a second wave of Parkinson's-specific keystroke features — the temporal,
digraph, error-rate, and non-linear-dynamics features that the current pipeline
is missing — so the model can pick up signals the flat statistical summaries in
Phase 2 cannot see.

---

## The Problem

Phase 2 gave us 18 new features (asymmetry, real sample entropy, pause stats,
CV of hold/flight, skew/kurtosis). Those are strong on **static aggregate
statistics** but miss the two categories of signal PD neurologists actually
target:

1. **Within-session temporal evolution.** Bradykinesia and rigidity express
   themselves as **progressive slowing and increasing variability during a
   session**. The current feature set has no trend, slope, or fatigue features.
2. **Micro-motor coordination.** PD alters same-hand-same-finger transitions
   and error-correction dynamics. The pipeline currently filters backspaces
   out (`FLT_NO_BACK` in `nqDataLoader`), so error-rate features are literally
   discarded before feature extraction runs.

Two smaller gaps also remain: non-linear dynamics (DFA, MSE, permutation
entropy, Poincaré SD1/SD2, RMSSD) are not computed; and between-session
variability across a subject's repeat sessions is thrown away by the
`groupby("pID").mean()` aggregation.

---

## Requirements (numbered)

- **R1 — Within-session temporal features.** For hold-time and flight-time
  series: linear slope over the session, first-third vs last-third mean/std
  ratio, rolling-window CV at window sizes 30/60/120 keys (mean, std, slope).
- **R2 — Long-range dependence (DFA).** Compute the DFA exponent α on hold and
  flight series (`nolds.dfa` or equivalent).
- **R3 — Multiscale entropy (MSE).** Compute SampEn at scales 1–5 on hold.
- **R4 — Digraph / hand-transition timing.** Aggregate press-to-press latency
  into 4–6 hand-transition-type buckets: `same_hand_same_finger`,
  `same_hand_diff_finger`, `cross_hand`, plus overall means and CVs.
- **R5 — Backspace / error features.** Extract **before** `FLT_NO_BACK`
  filtering: `backspace_rate`, `mean_correction_latency`,
  `mean_resume_latency`, `backspace_burst_count`.
- **R6 — Extended pause structure.** Fractions of flight > 1 s / 2 s / 3 s;
  burst statistics — `n_bursts`, `mean_burst_length_keys`,
  `mean_burst_duration`, `burst_length_cv`.
- **R7 — Non-linear dynamics.** Poincaré SD1, SD2, SD1/SD2 on hold; RMSSD on
  hold; permutation entropy (order 3, delay 1); lag-1 autocorrelation of hold
  and flight.
- **R8 — Between-session variability.** For subjects with ≥ 2 sessions, add
  `hold_mean_intersession_std`, `hold_asym_intersession_std`,
  `has_repeat_session`. Impute cohort median for single-session subjects.
- **R9 — Merge cleanly.** Append to the existing enhanced CSVs to produce
  `cs1_features_v2.csv` and `cs2_features_v2.csv` — preserving all Phase 2
  columns so the Phase 5.1 evaluator can compare v1 vs v2 apples-to-apples.

---

## In Scope

- Reading raw keystroke CSVs with a *modified* `nqDataLoader` call that keeps
  backspaces for error features (but still filters mouse / long meta).
- Adding ~20–25 new numeric columns to the enhanced feature tables.
- A small unit-test suite: shape check, no-NaN on non-degenerate sessions,
  monotonicity checks (e.g. `pause_frac_gt3s ≤ pause_frac_gt2s ≤ pause_frac_gt1s`).

## Out of Scope

- Model training or evaluation (that is Phase 5.1's job on the v2 tables).
- Per-key or per-bigram raw features (too high-dimensional for N = 85; use the
  hand-transition buckets instead).
- Any features that require external metadata (age, sex, handedness) — the MIT
  GT does not include them.

---

## Definition of Done

One command — `python3 scripts/domain_features_v2.py` — from the project root:

1. Reads raw MIT keystrokes for CS1 and CS2.
2. Produces `data/processed/cs1_features_v2.csv` and `cs2_features_v2.csv`
   with all Phase 2 columns **plus** the R1–R8 additions.
3. Passes the unit-test suite in `test-scripts/test_features_v2.py`.

**Expected downstream impact** (measured by Module 5.1 on the v2 tables):
subject-level LR AUC lifts from **0.88 → 0.90–0.93** with the 95% CI's lower
bound moving up correspondingly. Any lift smaller than the current CI half-width
(~0.05) will not be claimed as a real gain.
