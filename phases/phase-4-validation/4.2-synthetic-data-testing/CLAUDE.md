# CLAUDE.md — AI-Agent Onboarding (Synthetic-Data Testing)

Quick orientation for an AI agent (or any new contributor) working on this module.

## Purpose

Test **model behaviour** using fake-but-realistic keystroke data where **we
control the truth**. Real Parkinson's data is scarce and its true difficulty is
unknown, so we generate synthetic subjects, dial the difficulty up and down, and
confirm the *same* pipeline used on the real data reacts correctly. If it behaves
correctly on data where we know the answer, we can trust its behaviour on real
data where we don't.

## Key file

- `scripts/synthetic_data.py` — the whole module. Contains:
  - `FEATURE_BASELINES` — the 6 features with (healthy_mean, healthy_std).
  - `generate(...)` — builds the synthetic subject table.
  - `evaluate(df)` — scores it (GroupKFold + StandardScaler + LogisticRegression -> AUC).
  - `run_behaviour_suite()` — runs the 4 experiments (Sanity, Signal, Noise, Imbalance).

## How to run

From the **project root**:

```bash
python3 scripts/synthetic_data.py
```

This prints a sample of the generated table, then the four-experiment report.

## Standalone check

From the project root:

```bash
python3 phases/phase-4-validation/4.2-synthetic-data-testing/test-scripts/test_synthetic.py
```

Plain-assert script (no pytest). Verifies: no-signal ~random, strong-signal
high, and more-noise-is-worse.

## What "correct" looks like (real measured numbers)

- Sanity (effect_size=0.0): mean AUC ~0.469 (near 0.5 = random). Proves no leakage.
- Signal: AUC climbs 0.444 -> 0.999 as effect_size goes 0.0 -> 2.0.
- Noise: AUC falls 0.996 -> 0.597 as noise goes 0.5 -> 4.0.
- Imbalance: AUC ~0.90 even at pd_fraction 0.15.

## Docs in this folder

`PRD.md` (why), `HLD.md` (big-picture design), `DLD.md` (function-level detail +
pseudo logic), `learning.md` (concepts explained), `test-cases.md` (checks),
`TRACKER.md` (status).

## Gotchas

- Requires `numpy`, `pandas`, and `scikit-learn`.
- Keep `evaluate()` identical to the real pipeline (`scripts/run_baselines.py`) —
  the whole point is that it's the *same* recipe, so don't "optimise" it here.
- Always keep a subject's sessions together in the split (GroupKFold) — breaking
  this causes leakage and would make the Sanity test wrongly score high.
