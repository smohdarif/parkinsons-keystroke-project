# HLD — Data Diagnostics

**High-Level Design**
Module: `scripts/diagnostic_audit.py`

---

## The Big Picture

Think of this module as a **health check-up for our data**, the same way a doctor
checks your temperature, blood pressure, and heartbeat before saying you're fine.
It takes in the features from our two datasets (**CS1** and **CS2**) and runs four
separate "tests," then hands back two report cards.

- **CS1** and **CS2** are two separate batches of keystroke data. A "feature" is
  just one measured number about someone's typing — for example, how long they
  hold a key down on average.

---

## What Goes In, What Comes Out

**Inputs:** the feature tables
`data/processed/cs1_advanced_features.csv` and
`data/processed/cs2_advanced_features.csv`.

**Outputs:**
- `results/feature_audit.csv` — one row per feature, scoring how useful it is.
- `results/dataset_shift.csv` — one row per feature, showing whether CS1 and CS2
  disagree on it.
- Printed-to-screen numbers for balance, missing values, and generalisation.

---

## ASCII Diagram

```
                 CS1 & CS2 feature tables
                          │
      ┌───────────────────┼───────────────────────┬─────────────────────────┐
      │                   │                        │                         │
      ▼                   ▼                        ▼                         ▼
 Balance +          Per-feature audit:        CS1-vs-CS2            Train on CS1,
 missing-value      variance, mutual info,    KS test               test on CS2
 report             correlation               (per feature)         (+ train acc)
      │                   │                        │                         │
      ▼                   ▼                        ▼                         ▼
  (printed to      results/feature_audit    results/dataset_shift    (printed:
   screen)              .csv                      .csv                AUC, acc,
                                                                    overfit gap)
```

---

## The Four Tests, Explained

1. **Balance + missing-value report.** Counts healthy vs. Parkinson's rows and
   looks for blank cells. This tells us up front whether accuracy will be
   trustworthy or misleading. *(Printed to screen.)*

2. **Per-feature audit.** For each feature it measures three things:
   - **Variance** — does the number change at all, or is it always the same? A
     feature that never changes is dead weight (like a thermometer stuck at one
     reading).
   - **Mutual information** — how much does knowing this feature help you guess the
     answer, even in a bendy, non-straight-line way?
   - **Correlation** — how strongly does this feature move in a straight line with
     the answer?
   These land in `results/feature_audit.csv`.

3. **KS dataset-shift test.** For each feature, the **Kolmogorov–Smirnov test**
   compares its shape in CS1 vs. CS2. If they look very different, that's a warning
   that a model trained on one dataset may stumble on the other. Results go to
   `results/dataset_shift.csv`.

4. **Generalisation / overfit check.** Trains each model (Logistic Regression,
   Random Forest, XGBoost) on CS1, then tests it on the never-before-seen CS2 —
   this is the honest exam. It also checks the score on CS1 itself (the practice
   test). If the practice score is way higher than the real-exam score, the model
   is **overfitting** (memorising, not learning). *(Printed to screen.)*
