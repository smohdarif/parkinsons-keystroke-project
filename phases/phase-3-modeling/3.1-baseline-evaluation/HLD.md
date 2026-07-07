# HLD — High-Level Design

**Baseline Modeling & Evaluation**
Module: `scripts/run_baselines.py`

---

## The big picture

This document shows the *shape* of the whole process — the assembly line — from
"two spreadsheets of numbers" to "trustworthy grades for each model." The next
document (`DLD.md`) zooms into each machine on the line.

Think of it like a factory:

- **Raw material:** the enhanced feature CSVs from Phase 2.
- **Product:** honest report cards (AUC, accuracy, precision, recall, F1) plus a
  threshold table.

---

## The assembly line (ASCII diagram)

```
        data/processed/cs1_enhanced_features.csv
        data/processed/cs2_enhanced_features.csv
                        │
                        ▼
              ┌──────────────────────┐
              │  COMBINE both CSVs   │   stack them into one big table
              │  pick numeric cols   │   (drop id / label columns)
              │  fill blanks with 0  │
              └──────────────────────┘
                        │
        ┌───────────────┴────────────────┐
        ▼                                 ▼
┌───────────────────┐          ┌──────────────────────────────┐
│  SESSION-level    │          │  average each person's        │
│  table            │          │  sessions into ONE row        │
│  (116 rows)       │          │  = SUBJECT-level table        │
│  = one typing     │          │    (85 rows, one per person)  │
│    test per row   │          └──────────────────────────────┘
└───────────────────┘                        │
        │                                     │
        └──────────────┬──────────────────────┘
                       ▼
        For EACH model { LogReg, RandomForest, XGBoost }:
        ┌───────────────────────────────────────────────┐
        │  GroupKFold  (split into 5 folds BY patient)   │
        │                                                │
        │   fold loop (5 times):                         │
        │     train on 4 folds ─┐                        │
        │                       ▼                        │
        │        Pipeline[ StandardScaler → model ]      │
        │                       │                        │
        │     predict on the 1 held-out fold ◄───────────│
        │                                                │
        │   POOL all held-out predictions                │
        │   (every row predicted exactly once, by a      │
        │    model that never saw it) = "out-of-fold"    │
        └───────────────────────────────────────────────┘
                       │
                       ▼
        compute AUC / Accuracy / Precision / Recall / F1
                       │
                       ▼
        ┌───────────────────────────────────────────────┐
        │  THRESHOLD SWEEP on one model (XGBoost)         │
        │  try decision lines 0.3, 0.4, 0.5, 0.6          │
        │  show precision vs recall trade-off             │
        └───────────────────────────────────────────────┘
                       │
                       ▼
        results/metrics/model_performance_cv.csv
```

---

## The four big ideas on the line

### 1. Combine → clean
The two Phase-2 CSVs (two groups of participants, called CS1 and CS2) are
stacked into one table. We keep only the **numeric** columns (the measurements)
and drop the label/id columns. Any blank cell is filled with `0` so nothing
crashes.

### 2. Two views of the data
- **Session-level (116 rows):** one row = one typing test. Kept mainly so we can
  compare against the original numbers.
- **Subject-level (85 rows):** one row = one *person*, made by averaging all of
  that person's sessions. This is the number a doctor would care about, and it
  is the number we trust and report.

### 3. Fair grading with GroupKFold + a scaling pipeline
For every model we split the data into **5 folds grouped by patient**. All of a
person's data always stays together on one side. We train on 4 folds and grade
on the 5th, rotating until every row has been graded once by a model that never
studied it. Each model sits inside a **pipeline** whose first step is a
`StandardScaler` (puts all features on equal footing), so scaling is re-learned
correctly on each training fold only.

### 4. Threshold sweep
By default a model calls someone "positive" if its confidence is ≥ 0.5. But for
a *screening* tool we may prefer to catch more patients even at the cost of more
false alarms. The sweep shows what happens at confidence lines 0.3, 0.4, 0.5,
and 0.6.

---

## Inputs and outputs

| | |
|---|---|
| **Input** | `data/processed/cs1_enhanced_features.csv`, `cs2_enhanced_features.csv` |
| **Output (screen)** | session metrics, subject metrics, threshold table |
| **Output (file)** | `results/metrics/model_performance_cv.csv` |
| **Run with** | `python3 scripts/run_baselines.py` (from project root) |
