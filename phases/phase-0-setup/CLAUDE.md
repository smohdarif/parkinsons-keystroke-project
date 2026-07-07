# Phase 0 — Setup

Gets the project reproducibly running before any modelling happens: Python
dependencies, where the raw data lives, and how to run the scripts.

## Modules
- **0.1-environment-and-data** — dependencies (pandas, numpy, scipy,
  scikit-learn, statsmodels, xgboost), data layout, ground-truth files, and a
  `verify_setup.py` check.

## Key point
All scripts run from the **project root** (paths are root-relative). Datasets:
MIT neuroQWERTY CS1PD (62 files / 31 subjects) and CS2PD (54 files / 54
subjects). The IKDD "healthy" set is present but intentionally unused (its
synthesized timestamps would cause data leakage).
