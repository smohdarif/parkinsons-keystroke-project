# CLAUDE.md — AI Agent Onboarding

This file orients an AI assistant (or any new developer) working on the
**Enhanced Feature Engineering** module.

---

## Purpose

Turn the RAW keystroke recordings into **18 extra features** and glue them onto
the existing per-file feature tables, so a machine learning model has richer,
more revealing numbers to learn from. This module also fixes two real bugs (a
fake "sample entropy" that just returned the standard deviation, and a function
that computed features but forgot to return them).

The single most important new feature is `hold_mean_asymmetry`: how differently
the left and right hands type. Parkinson's usually starts on one side of the
body, so this asymmetry is the strongest signal in the data.

---

## Key file

- **`scripts/enhanced_features.py`** — the whole module. Contains:
  - `sample_entropy(x, m=2, r=0.2)` — the fixed, real sample entropy.
  - `extract_new_features(file_path)` — computes the 18 features for one raw
    file and returns them as a dictionary.
  - `build(existing_csv, raw_dir, out_csv)` — loops over raw files, builds a
    table, and merges it onto the existing feature CSV by `filename`.

Supporting reference docs live in this folder: `PRD.md`, `HLD.md`, `DLD.md`,
`learning.md`, `test-cases.md`, `TRACKER.md`.

---

## How to run

From the **project root**:

```bash
python3 scripts/enhanced_features.py
```

It reads the existing tables in `data/processed/` and the raw files under
`data/neuroQWERTY(raw downloaded data from kaggle)/`, then writes the enhanced
tables back into `data/processed/`.

---

## Outputs

| File | Rows | Columns |
|---|---|---|
| `data/processed/cs1_enhanced_features.csv` | 62 | 38 |
| `data/processed/cs2_enhanced_features.csv` | 54 | 38 |

Each is the old feature table + 18 new features + the label
(0 = healthy, 1 = Parkinson's).

---

## Quick test

From the project root:

```bash
python3 phases/phase-2-feature-engineering/2.1-enhanced-features/test-scripts/test_features.py
```

It checks that sample entropy is higher for irregular input, is 0 for a constant
array, and (if the enhanced CSV exists) that the new columns are present and the
asymmetry values are within [0, 1].
