# CLAUDE.md — AI Agent Onboarding

Orients an AI assistant (or any new developer) picking up the **Domain Features
v2** module.

---

## Purpose

Test a hypothesis: *do extra Parkinson's-specific features (backspace /
error-correction, within-session temporal trends, and nonlinear dynamics) raise
the model's AUC?* The module builds 15 such features, merges them onto the
existing enhanced feature table, and runs a per-group ablation against the
baseline.

**This is a documented NEGATIVE RESULT.** Every feature family *lowered* the AUC.
The features are sound in principle — the dataset (85 subjects) is simply too
small to afford them without overfitting.

---

## The one-line takeaway

> **Do NOT merge the v2 features into the production pipeline at this dataset
> size.** They reduce accuracy at N = 85. Revisit only if the dataset grows to
> hundreds of subjects.

---

## Key file

- **`scripts/phase5_experiments.py`** — contains this module (features + ablation)
  *and* the Phase 5.1 rigor harness. The v2 pieces:
  - `_raw_rows(file_path)` — raw reader that keeps backspaces.
  - `backspace_features(rows)` — 4 error-correction features.
  - `permutation_entropy(x, order=3, delay=1)` — unpredictability of a sequence.
  - `temporal_nonlinear_features(hold, press)` — 11 trend / rhythm / pause
    features.
  - `extract_v2(file_path)` — 15 features for one session.
  - `build_v2_tables()` — merges the 15 features onto the enhanced tables.

Reference docs in this folder: `PRD.md`, `HLD.md`, `DLD.md`, `learning.md`,
`test-cases.md`, `TRACKER.md`.

---

## How to run

From the **project root**:

```bash
python3 scripts/phase5_experiments.py
```

This builds the v2 tables and runs the full ablation (baseline vs each feature
family vs all-15). Note: it also runs a permutation test, so it takes a few
minutes.

---

## Quick test (fast, seconds)

From the project root:

```bash
python3 phases/phase-5-improvements/5.2-domain-features-v2/test-scripts/test_v2_features.py
```

It imports the feature functions and runs them on tiny synthetic inputs — it does
**not** run the slow ablation. Checks that `permutation_entropy` is in [0, 1] and
higher for jumbled than for monotonic input, that `backspace_rate` is in [0, 1],
and that `temporal_nonlinear_features` returns only finite numbers.

---

## Key results (for reference)

Plain Logistic Regression, 15-seed repeated grouped CV:

| Feature set | AUC |
|---|---|
| Enhanced only (baseline) | **0.854 ± 0.020** |
| + backspace only | 0.842 ± 0.027 |
| + temporal-trend only | 0.830 ± 0.023 |
| + nonlinear only | 0.847 ± 0.019 |
| + all 15 v2 | 0.797 ± 0.026 |

Data note: backspaces exist (4,064 across 103 of 116 files), so the backspace
feature is computable — it just didn't help.
