# PRD — External Validation

**Product Requirements Document**
Module: *planned* `scripts/external_validation_tappy.py` (main)
             `scripts/base_features.py` (reproducibility fix)
Status: 🔲 Not started

---

## What is this, in one sentence?

Prove the model generalises **beyond MIT neuroQWERTY** by training on the full
MIT cohort and testing zero-shot on the **Tappy** dataset, and along the way
fix the two biggest reproducibility gaps in the current repo.

---

## The Problem

The current honest AUC of 0.88 was measured on **one dataset (MIT
neuroQWERTY)** using subject-level GroupKFold. That is strong internal
validation but weak *external* validation — the gold standard for a medical
model is transfer to a different device, cohort, and typing context.

The repository already contains ~622 files from the **Tappy dataset** (Adams
2017) under `data/tappy(raw downloaded data from kaggle)/`. Tappy is *never
loaded, never referenced* by any script or notebook. It is a mobile-touch
dataset, so absolute timings differ from a physical keyboard, but the
**relative / normalised features** the project relies on (asymmetry, CV,
entropy, pause structure) are expected to transfer with graceful degradation.

Two smaller-but-critical reproducibility gaps also live in this module:

1. **`cs1_features.csv` / `cs2_features.csv` have no generator script.** The
   entire pipeline consumes them but no code in the repo produces them. Anyone
   re-running the project from scratch cannot recompute the base features. This
   is a blocking reproducibility defect.
2. **Invalid scripts are still in `scripts/`.** `build_master_dataset.py` (all
   MIT → PD label + IKDD source confound), `run_80_20_split.py` (patient
   leakage), `optimize_pipeline.py` (session-level tuning without groups), and
   `run_robust_ensemble.py` (uses the invalid master dataset) coexist with the
   trustworthy scripts and can be accidentally cited.

---

## Requirements (numbered)

- **R1 — Tappy loader.** Parse Tappy tab-separated files
  (`user, date, timestamp, hand, hold_time, digraph_type, latency, …`) into the
  same *(keys, hold_times, press_times, release_times)* shape the MIT pipeline
  uses. Reconstruct absolute press times as `cumulative_sum(latency)`.
- **R2 — Tappy label extraction.** Parse the associated Tappy user metadata
  files to get PD/HC status and any covariates (sex, age band, hand
  affected).
- **R3 — Feature parity.** Compute the Module 5.2 v2 feature set on Tappy
  where possible; explicitly mark features that require info Tappy does not
  have (e.g. specific key labels for `same_hand_same_finger` — Tappy anonymises
  keys to `hand` L/R only) as `NaN` and use median-imputation of the *MIT
  training* medians (never Tappy statistics).
- **R4 — Zero-shot external evaluation.** Train the Module 5.1 best model on
  **100% of MIT subjects**, then evaluate zero-shot on Tappy at the subject
  level. Report AUC, sensitivity @ 90% specificity, PPV/NPV, and the AUC drop
  from MIT internal CV.
- **R5 — Base-feature generator.** Extract the missing base-feature pipeline
  (currently unaccounted for) into `scripts/base_features.py`. Produce
  `cs1_features.csv` and `cs2_features.csv` byte-for-byte (or documented-diff)
  equivalent to today's checked-in files.
- **R6 — Fence off invalid scripts.** Move `build_master_dataset.py`,
  `run_80_20_split.py`, `optimize_pipeline.py`, `run_robust_ensemble.py`,
  `debug_labels.py`, and `train_advanced.py` (any script using invalid
  protocols) to `scripts/legacy/`. Add a `scripts/legacy/README.md` explaining
  *why* each is invalid so no future contributor is tempted to rerun them.
- **R7 — Threshold-sweep target fix.** In `run_baselines.py`, change the
  threshold sweep from XGBoost to the current best model (LR). Ideally sweep
  all three.
- **R8 — Update phase-level docs.** Refresh `phases/CLAUDE.md` to include the
  base-feature step in the canonical run order, and to point at Phase 5
  results.

---

## In Scope

- Loading and labelling Tappy files.
- Cross-dataset feature computation with careful missing-feature handling.
- Zero-shot evaluation with the calibrated best model from Module 5.1.
- Base-feature reproducibility (rebuild `cs1_features.csv` / `cs2_features.csv`).
- Repository hygiene (move invalid scripts).

## Out of Scope

- **Fine-tuning** on Tappy (would leak external-validation semantics).
- Using **IKDD** for anything — its synthesised timestamps make it a leakage
  trap that Phase 4.1 already documented.
- **Extending features to require Tappy-only metadata** (e.g. per-hand
  timings only Tappy has). Feature parity is a one-way street: MIT-first.

---

## Definition of Done

Two commands, from the project root:

```bash
python3 scripts/base_features.py             # rebuilds cs1_features.csv / cs2_features.csv
python3 scripts/external_validation_tappy.py # runs zero-shot Tappy evaluation
```

produce:

1. `data/processed/cs1_features.csv` / `cs2_features.csv` — regenerated,
   documented, and matching (or `diff`-explaining) today's committed files.
2. `data/processed/tappy_features_v2.csv` — Tappy features in the same schema
   as MIT v2, with a `feature_available` mask column for imputed values.
3. `results/metrics/external_validation_tappy.csv` — one row per model with
   AUC, sens@90-spec, PPV, NPV, Brier, and the AUC gap vs MIT internal CV.
4. `scripts/legacy/` populated with the invalid scripts and a `README.md`.
5. `run_baselines.py` threshold sweep updated.

**Success criterion:** subject-level AUC on Tappy **≥ 0.70** with an AUC drop
from MIT internal CV of **≤ 0.20**. Anything above 0.70 is a genuinely
publishable cross-dataset generalisation result.
