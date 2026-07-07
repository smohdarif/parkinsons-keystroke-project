# CLAUDE.md — Data Diagnostics (AI-agent onboarding)

Quick-start context for an AI agent (or any new developer) working on this module.

## Purpose

This module is the **detective phase**: before we trust any model score, we prove
the *data* is healthy. It checks class balance, missing values, which features
carry real signal, whether the two datasets (CS1 vs CS2) secretly differ
("dataset shift"), whether the model overfits, and — most importantly — it guards
against **data leakage** (the model cheating by reading answer columns or the data
source).

## Key file

- **`scripts/diagnostic_audit.py`** — the one script that does everything in this
  module. Start here.

## How to run

From the **project root** (not from this folder):

```bash
python3 scripts/diagnostic_audit.py
```

Dependencies: `pandas`, `numpy`, `scikit-learn`, `scipy`, `xgboost`.

## Inputs

- `data/processed/cs1_advanced_features.csv`
- `data/processed/cs2_advanced_features.csv`

## Outputs (in `results/`)

- `results/feature_audit.csv` — one row per feature: `variance`, `mi`,
  `correlation`, `missing_pct`, `unique_count`.
- `results/dataset_shift.csv` — one row per feature: `ks_stat`, `ks_p`.
- Printed to screen: dataset shapes, class balance, missing-value counts, and per
  model AUC / accuracy for CS1→CS2 plus the training accuracy (overfit check).

## Must-know facts

- **Leakage guard.** These columns are excluded from features and must stay
  excluded: `label`, `gt`, `pID`, `file`, `filename`, `file_1`, `file_2`,
  `nqScore`, `updrs108`. The last two are doctors' clinical scores — using them is
  cheating.
- **The master-dataset trap.** The mixed master dataset is 533 healthy vs 116
  Parkinson's, and *all* healthy rows come from IKDD while *all* patients come from
  MIT. A model can separate them by data source, not disease. **Trust the MIT-only,
  subject-split Phase 3 evaluation — NOT the mixed master dataset.**

## Test script

```bash
python3 phases/phase-4-validation/4.1-data-diagnostics/test-scripts/test_diagnostics.py
```

Runs plain-assert checks (no pytest). SKIPS gracefully if the CS1/CS2 enhanced
feature CSVs are missing.

## Related docs in this folder

`PRD.md` (why), `HLD.md` (big-picture design), `DLD.md` (exact logic + pseudo
logic), `learning.md` (concepts in plain English), `test-cases.md`, `TRACKER.md`.
