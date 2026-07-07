# HLD — High-Level Design

**Statistical Rigor**
Module: *planned* `scripts/run_baselines_rigorous.py`
Status: 🔲 Not started

---

## The big picture

Take the Phase 3 baseline and wrap it in three concentric loops:

1. **Repeat** the whole CV many times with different seeds → mean ± std.
2. **Bootstrap** the pooled OOF predictions → 95% CI on every metric.
3. **Nest** an inner CV inside the outer folds → honest hyper-parameter tuning.

Then run two side-experiments on top: **Leave-One-Cohort-Out** and
**calibration + clinical operating point**.

---

## The assembly line (ASCII diagram)

```
        data/processed/cs1_enhanced_features.csv
        data/processed/cs2_enhanced_features.csv
                        │
                        ▼
              ┌──────────────────────┐
              │  COMBINE + subject-  │
              │  level aggregate     │
              └──────────────────────┘
                        │
        ┌───────────────┴──────────────────────────────────┐
        ▼                                                    ▼
┌────────────────────────────┐              ┌─────────────────────────────┐
│  REPEATED nested CV        │              │  LEAVE-ONE-COHORT-OUT       │
│  seeds × outer × inner     │              │  train CS1 → test CS2       │
│  → OOF probs per seed      │              │  train CS2 → test CS1       │
└────────────────────────────┘              └─────────────────────────────┘
                │                                          │
                ▼                                          ▼
        ┌─────────────────────────┐              ┌────────────────────────┐
        │  BOOTSTRAP 95% CI       │              │  loco.csv              │
        │  over subjects, per     │              └────────────────────────┘
        │  metric                 │                          │
        └─────────────────────────┘                          │
                │                                            │
                ▼                                            │
        ┌─────────────────────────┐                          │
        │  PERMUTATION TEST       │                          │
        │  shuffle y 1,000×       │                          │
        │  → empirical p-value    │                          │
        └─────────────────────────┘                          │
                │                                            │
                ▼                                            │
        ┌─────────────────────────┐                          │
        │  CALIBRATION            │                          │
        │  isotonic on inner CV   │                          │
        │  Brier + reliability    │                          │
        └─────────────────────────┘                          │
                │                                            │
                ▼                                            ▼
        results/metrics/model_performance_rigorous.csv
        results/metrics/permutation_pvalue.csv
        results/metrics/loco.csv
        results/figures/reliability_<model>.png
```

---

## The five big ideas on the line

### 1. Repeated CV
A single 5-fold GroupKFold picks one particular partition of the 85 subjects.
Different partitions can shift AUC by ±0.05. Repeating with 10–20 seeds and
reporting **mean ± std** turns a point estimate into a distribution.

### 2. Bootstrap CI on subjects
The standard way to put a CI on a classification metric with dependent rows
(multiple sessions per subject) is to **resample subjects with replacement**,
recompute the metric on each resample, and take percentile bounds. This
respects the group structure — resampling rows would leak.

### 3. Nested CV for tuning
Tuning `C`, `max_depth`, etc. on the outer test fold silently leaks
performance. Nested CV puts an inner GroupKFold *inside* each outer training
fold and only ever tunes on the inner splits. Slower, but honest.

### 4. Leave-One-Cohort-Out
`results/dataset_shift.csv` already shows CS1 and CS2 differ distributionally.
Training only on one cohort and testing on the other is the strictest cross-
cohort generalisation check available without an external dataset.

### 5. Calibration + clinical operating point
Raw model probabilities are often poorly calibrated. `CalibratedClassifierCV`
(isotonic, fit on inner folds) fixes that. Then we can report **sensitivity at
90% specificity** — the standard operating point for a screening tool.

---

## Inputs and outputs

| | |
|---|---|
| **Input** | `data/processed/cs1_enhanced_features.csv`, `cs2_enhanced_features.csv` |
| **Output (files)** | `model_performance_rigorous.csv`, `permutation_pvalue.csv`, `loco.csv`, `reliability_*.png` |
| **Output (headline)** | one line: `Subject-level LR AUC = 0.XXX [95% CI ...], permutation p = ...` |
| **Run with** | `python3 scripts/run_baselines_rigorous.py` (planned) |
