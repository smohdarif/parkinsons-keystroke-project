# Project: Parkinson's Detection from Keystroke Timing

This `phases/` tree is the full design documentation for the project, organised
the way real engineering teams document work: **Phases → Modules**, where each
module carries its own PRD, HLD, DLD, learning notes, tracker, test cases, and
test scripts.

## The idea in one paragraph

Parkinson's disease slowly damages the brain's control of fine movement. Long
before it is obvious, it changes tiny things — like typing rhythm. We record the
**timing** of keystrokes (not what is typed, only the rhythm), turn that timing
into **features** (numbers), and train a **model** to tell whether the typing
came from a person with Parkinson's or a healthy person.

## What each document type means

| File | Full name | Plain English |
|---|---|---|
| `PRD.md` | Product Requirements Document | *Before* building: the problem, the requirements, and what "done" means. |
| `HLD.md` | High-Level Design | The big-picture map: the main pieces and how they connect. |
| `DLD.md` | Detailed-Level Design | The zoomed-in blueprint: exact functions, inputs/outputs, plus **Pseudo Logic** (the algorithm in plain steps). |
| `learning.md` | Learning notes | Every concept and term explained for a beginner, with analogies. |
| `test-cases.md` | Test cases | The specific things we check to prove the code is correct. |
| `TRACKER.md` | Tracker | A status checklist: done / partial / planned. |
| `CLAUDE.md` | Context notes | Quick onboarding for anyone (or any AI agent) picking up the module. |
| `test-scripts/` | — | Runnable scripts that actually verify the module. |

## Phase map

| Phase | Folder | What it covers |
|---|---|---|
| 0 | `phase-0-setup` | Getting the project running: dependencies, data layout. |
| 1 | `phase-1-data-loading` | Reading raw keystroke files into clean number arrays. |
| 2 | `phase-2-feature-engineering` | Turning timing into meaningful features (incl. the new hand-asymmetry & sample-entropy features). |
| 3 | `phase-3-modeling` | Training models honestly and measuring them. |
| 4 | `phase-4-validation` | Diagnostics (4.1) and synthetic-data behaviour tests (4.2). |
| 5 | `phase-5-improvements` | Acting on an expert review: statistical rigor (5.1), a rejected feature experiment (5.2), and external validation on the Tappy dataset (5.3). |

## Headline result

Starting point was ~70% accuracy (≈0.74 AUC). After honest improvements —
feature scaling, new features (left/right-hand asymmetry, real sample entropy,
pauses), and per-subject evaluation — a single split reached ≈0.88 AUC. Phase 5
then measured this rigorously: the honest, uncertainty-aware result is
**AUC ≈ 0.85, 95% CI [0.78–0.94], permutation p = 0.002**, matching published
research on this dataset (~0.81 AUC, Giancardo et al. 2016) *without any data
leakage*. See `phase-5-improvements/` for the confidence interval, the rejected
feature experiment, and the external-validation limits.

The improvement, attributed honestly (Logistic Regression AUC):

| Change | AUC |
|---|---|
| Original (no scaling) | 0.60 |
| + feature scaling | 0.75 |
| + new features | 0.81 |
| + subject-level evaluation | **0.88** |

## How to run the whole pipeline (from the project root)

```bash
python3 scripts/enhanced_features.py   # Phase 2: build enhanced feature CSVs
python3 scripts/run_baselines.py       # Phase 3: train + evaluate models
python3 scripts/diagnostic_audit.py    # Phase 4.1: data health checks
python3 scripts/synthetic_data.py      # Phase 4.2: model behaviour tests
```

> Always run scripts from the project root — their file paths are relative to it.
> `xgboost` must be installed (`pip install xgboost`); the others come with a
> standard scientific-Python install.

A full glossary of every term lives in the per-module `learning.md` files.
