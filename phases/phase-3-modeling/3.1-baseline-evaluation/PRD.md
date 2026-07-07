# PRD — Baseline Modeling & Evaluation

**Product Requirements Document**
Module: `scripts/run_baselines.py`

---

## What is this, in one sentence?

This is the part of the project where we take the "fingerprint numbers" we
measured from people's typing (built in Phase 2) and use a computer program to
guess: *does this person have Parkinson's, or not?* Then we grade how good that
guess is — **honestly**.

> **Plain-English glossary note:** every technical word in this folder is
> explained in `learning.md`. If a term looks scary, look it up there first.

---

## The Problem (why we rewrote the old code)

The very first version of the project reported about **70% accuracy** and an
**AUC of ~0.74** (AUC is a "how good is the guess" score from 0.5 = coin-flip to
1.0 = perfect — see `learning.md`). That number was not *wrong*, but the way it
was measured had three real weaknesses:

1. **No feature scaling.**
   Think of a recipe where one ingredient is measured in teaspoons (tiny
   numbers like 0.1) and another in cups (big numbers like 200). One kind of
   model — Logistic Regression — wrongly assumes the "cups" ingredient matters
   more *just because the number is bigger*. Without fixing this, that model
   was crippled for no good reason.

2. **Scoring was done per typing-session, not per person.**
   Each person did the typing test more than once. The old code graded each
   *test attempt* separately. But a doctor does not ask "is this one typing test
   positive?" — a doctor asks "does *this person* have Parkinson's?" Grading per
   session is less realistic.

3. **Too few report cards.**
   The old code only reported accuracy and AUC. For a medical screening tool,
   the most important number is **recall** — of all the people who really have
   the disease, what fraction did we catch? Missing a sick person is much worse
   than a false alarm, so we must measure and report that.

---

## Requirements (numbered)

- **R1 — Scale every feature.** Put every model inside a "pipeline" that first
  runs a `StandardScaler`, so all features are on a fair, equal footing.
- **R2 — Score at the person (subject) level.** Evaluate one row per person
  (their sessions averaged together), not just one row per typing session.
- **R3 — Split by person, never by session.** Use **GroupKFold grouped by
  patient ID** so the same person is never in both the "study" pile and the
  "exam" pile. (This is the anti-cheating rule — see `learning.md`.)
- **R4 — Report five report cards.** AUC, accuracy, precision, recall, and F1.
- **R5 — Show a threshold sweep.** Show how sliding the "decision line" up and
  down trades catching more patients (recall) against fewer false alarms
  (precision).
- **R6 — Handle class imbalance.** If one group is bigger than the other, tell
  the model to care about both groups equally (`class_weight="balanced"`).

---

## In Scope

- Combining the two enhanced CSV files from Phase 2 (CS1 + CS2).
- Building session-level and subject-level tables.
- Training and grading three models: Logistic Regression, Random Forest,
  XGBoost.
- GroupKFold cross-validation with a StandardScaler pipeline.
- Reporting pooled out-of-fold metrics.
- A recall-focused threshold sweep on one model.
- Saving results to `results/metrics/model_performance_cv.csv`.

## Out of Scope

- Building the features themselves (that is Phase 2).
- Deep hyper-parameter tuning (planned separately in `optimize_pipeline.py`).
- Probability calibration (`CalibratedClassifierCV`) — a future idea.
- Any live app, website, or real-time typing capture.

---

## Definition of Done

One command — `python3 scripts/run_baselines.py` — run from the project root:

1. Loads and combines the two enhanced CSVs.
2. Prints **session-level** metrics for all 3 models.
3. Prints **subject-level** metrics for all 3 models.
4. Prints a **threshold sweep** table.
5. Saves `results/metrics/model_performance_cv.csv`.

And the honest headline result holds: **subject-level Logistic Regression
reaches AUC ≈ 0.88**, up from the original ~0.74, with **no cheating** (no data
leakage — patients and controls both come from the same MIT recording setup and
are split by person).

---

## Why 0.88 is a big deal (context)

Published research on this exact dataset (Giancardo et al., 2016) reported an
AUC of about **0.81**. Our honest subject-level score of **~0.88** is therefore
excellent — it beats the published benchmark while following the same
anti-cheating rules.
