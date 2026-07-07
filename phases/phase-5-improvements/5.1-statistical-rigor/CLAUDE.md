# CLAUDE.md — Statistical Rigor (AI-agent onboarding)

Quick-start context for an AI agent (or any new developer) working on this module.

## Purpose

This module is the **trust meter**. Earlier phases produced a model with a single
headline AUC of 0.880. With only **85 subjects**, one train/test split is partly
luck. This module quantifies the uncertainty around the score and proves the
signal is real, replacing the fragile "0.880" with the honest, defensible:

> **AUC ≈ 0.85, 95% CI [0.78–0.94], permutation p = 0.002.**

It does not try to raise the number — measuring and reporting the uncertainty is
itself the single most valuable improvement in the project.

## Key file

- **`scripts/phase5_experiments.py`** — the one script for this module. The rigor
  functions are `grouped_folds`, `oof_probabilities`, `repeated_cv`,
  `bootstrap_ci`, `permutation_test`, `sensitivity_at_specificity`, and `loco`.
  (The same script also builds the Module 5.2 "v2" features; 5.1 is the
  statistics half.)

## How to run

From the **project root** (not from this folder):

```bash
python3 scripts/phase5_experiments.py
```

Dependencies: `pandas`, `numpy`, `scikit-learn`. Reads the enhanced feature CSVs
in `data/processed/` plus the raw MIT keystroke files.

## Fast test script

```bash
python3 phases/phase-5-improvements/5.1-statistical-rigor/test-scripts/test_rigor.py
```

Plain-assert checks (no pytest). It adds `scripts/` to `sys.path`, imports
`grouped_folds` and `bootstrap_ci`, and verifies them on tiny synthetic data. It
does **not** run the full 15-seed CV or the permutation test, so it finishes in
under a second.

## Must-know facts

- **Why a custom `grouped_folds` instead of `GroupKFold`?** scikit-learn's
  `GroupKFold` is deterministic — it ignores the seed and returns the same split
  every time. That would make "15 seeds" produce 15 identical results and a fake
  std of 0. `grouped_folds` shuffles subjects by seed first, so the seeds
  actually vary. It still keeps every subject entirely on one side of each fold.
- **Gotcha — the permutation test is slow (~minutes).** `permutation_test` reruns
  the entire cross-validation 500 times. That is expected; it is the cost of
  proving the signal is not luck. The fast test script skips it on purpose.
- **The LOCO asymmetry is real, not a bug.** CS2→CS1 = 0.906 but CS1→CS2 = 0.617.
  Document it as a limitation; do not "fix" it away.
- **ElasticNet ≈ plain LR** (0.852 vs 0.854). Keep ElasticNet for a sparser, more
  interpretable model — not for accuracy.

## Related docs in this folder

`PRD.md` (why), `HLD.md` (big-picture design + ASCII pipeline), `DLD.md` (exact
functions + Pseudo Logic), `learning.md` (every concept in plain English),
`test-cases.md`, `TRACKER.md`.
