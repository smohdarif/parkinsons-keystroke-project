# CLAUDE.md — AI Agent Onboarding

Onboarding notes for an AI agent (or any new developer) working on the
**Baseline Modeling & Evaluation** module.

## Purpose

Train and honestly grade models that detect Parkinson's from keystroke-timing
features. This phase turns the enhanced features from Phase 2 into trustworthy
performance numbers (AUC, accuracy, precision, recall, F1) at both session and
subject level, plus a recall-focused threshold sweep.

## Key file

- `scripts/run_baselines.py` — the entire module lives here. Functions:
  `aggregate_by_subject`, `build_models`, `cross_validate`,
  `recall_threshold_sweep`, and a `__main__` block that ties them together.

## How to run

From the **project root** (not from this folder):

```bash
python3 scripts/run_baselines.py
```

## Dependencies

- `numpy`, `pandas`, `scikit-learn` (required).
- `xgboost` (recommended). If it is not installed, the script still runs but
  skips the XGBoost model. Install with `pip install xgboost`.

## Inputs

Reads the enhanced feature CSVs produced by Phase 2:

- `data/processed/cs1_enhanced_features.csv`
- `data/processed/cs2_enhanced_features.csv`

If these are missing, generate them first via the Phase 2 feature-engineering
step (`enhanced_features.py`).

## Outputs

- Prints session-level metrics, subject-level metrics, and a threshold table.
- Writes `results/metrics/model_performance_cv.csv`.

## Core design rules (do not break these)

1. **GroupKFold by `pID`** — never let one patient appear in both train and
   test. This prevents data leakage; it is the most important rule here.
2. **StandardScaler inside the Pipeline** — scaling must be fit on training
   folds only, never on the whole dataset.
3. **Subject-level is the number to trust and report** (~0.88 AUC).
4. **Report recall** — it matters most for a medical screen.

## Where to learn more

- `PRD.md` — the problem and requirements.
- `HLD.md` — the assembly-line diagram.
- `DLD.md` — function-by-function detail + pseudo logic.
- `learning.md` — plain-English glossary of every term.
- `test-cases.md` / `test-scripts/test_baselines.py` — checks + runnable test.
