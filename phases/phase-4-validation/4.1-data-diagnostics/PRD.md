# PRD — Data Diagnostics

**Product Requirements Document**
Module: `scripts/diagnostic_audit.py`

---

## The Problem (in plain English)

Imagine you study for a test, take it, and get a 98%. Amazing, right? But what if
the test accidentally had the answers printed on the back of the page? Then your
98% doesn't mean you're smart — it means the test was broken. A high score can be
a **lie** if there's something wrong with the test itself.

Our machine-learning model tries to detect Parkinson's disease from the way
someone types on a keyboard. It can get impressive-looking scores. But before we
trust any of those scores, we have to play **detective** and prove the *data*
itself is healthy. A great score on bad data is worthless.

Specifically, five things can secretly ruin a score:

1. **Class imbalance** — if almost everyone in the data is healthy, a lazy model
   can just guess "healthy" every time and still look accurate. (Like a weather
   forecaster in the desert who always says "sunny" and is right 95% of the time
   without knowing anything.)
2. **Missing values** — blank cells in the data can quietly break the math.
3. **Useless features** — some of the numbers we feed the model might carry no
   real signal at all, like static on a radio.
4. **Dataset shift** — our two collections of data (called **CS1** and **CS2**)
   might secretly measure things differently (different keyboards, different
   software, different people), so a model that works on one flops on the other.
5. **Data leakage** — the worst one. This is when the "answer" sneaks into the
   data through a back door, so the model *cheats* instead of learning. (The
   answers-on-the-back-of-the-page problem.)

This module hunts for all five.

---

## Requirements

- **R1 — Balance & missing report.** Report how many healthy vs. Parkinson's
  samples exist in each dataset, and count any missing (blank) values.
- **R2 — Feature signal ranking.** For every feature (every input number), measure
  how much real information it carries about the answer, using **variance**,
  **mutual information**, and **correlation**.
- **R3 — Dataset-shift test.** Run a statistical test (**Kolmogorov–Smirnov**)
  comparing each feature in CS1 vs. CS2 to see whether the two datasets secretly
  differ.
- **R4 — Generalisation & overfit check.** Train a model on CS1, test it on CS2,
  and also compare its training score to its test score to catch **overfitting**
  (memorising instead of learning).
- **R5 — Leakage guard.** Never let "answer" columns (like a doctor's clinical
  score) into the features. These must be explicitly excluded.

---

## In Scope

- Auditing the CS1 and CS2 feature tables.
- Producing two report files: `results/feature_audit.csv` and
  `results/dataset_shift.csv`.
- Printing balance, missing-value, generalisation, and overfit numbers to the
  screen.

## Out of Scope

- Building or tuning the final model (that lives in Phase 3 — Modeling).
- Collecting new keystroke data.
- Fixing dataset shift — this module only *detects and reports* problems, it does
  not repair them.

---

## Definition of Done

- [x] Two report files are produced: `results/feature_audit.csv` (one row per
      feature) and `results/dataset_shift.csv` (one row per feature).
- [x] Class balance and missing-value counts are printed for CS1 and CS2.
- [x] Cross-dataset generalisation (CS1 → CS2) and training accuracy are printed
      for each model.
- [x] The leakage-guard column list is applied so no "answer" column reaches the
      model.
- [x] The findings are written up (see `learning.md`), including the big
      conclusion about the mixed master dataset (see below).

---

## The Headline Finding

The mixed "master" dataset has **649 rows: 533 healthy vs. 116 Parkinson's** —
badly imbalanced. Worse, **every healthy sample comes from one source (the IKDD
dataset) and every patient comes from a different source (MIT).** That is a
textbook **data-leakage trap**: a model could tell the two groups apart just by
sniffing out *which source the data came from*, not by detecting the disease.

**Conclusion: trust the MIT-only, subject-split evaluation from Phase 3 — NOT the
mixed master dataset.**
