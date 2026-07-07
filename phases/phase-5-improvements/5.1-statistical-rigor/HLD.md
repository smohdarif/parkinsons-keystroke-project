# HLD — High-Level Design

**Statistical Rigor**
Module: `scripts/phase5_experiments.py`
Status: ✅ Implemented

---

## The big picture

We already have a model. This module does **not** build a better one — it builds
a *trust meter* around the one we have. Think of it as the quality-control lab at
the end of a factory line: the product (the AUC score) is already made; here we
measure it many different ways to find out how reliable it really is.

The pipeline runs one measurement after another, each answering a different
question:

1. **Repeated grouped cross-validation** → *How much does the score wobble if we
   shuffle the people differently?*
2. **Bootstrap confidence interval** → *What is a believable low-to-high range
   for the true score?*
3. **Permutation test** → *Is the signal real, or could the model fake this score
   from pure noise?*
4. **Leave-One-Cohort-Out** → *Does it still work on a group of people it never
   trained on?*
5. **Calibration & operating point** → *Are the model's probabilities honest, and
   how many patients does it catch at a strict setting?*

---

## The assembly line (ASCII diagram)

```
        data/processed/cs1_enhanced_features.csv  +  raw keystroke files
        data/processed/cs2_enhanced_features.csv
                        │
                        ▼
              ┌──────────────────────────┐
              │  COMBINE both cohorts +   │
              │  aggregate to 1 row per   │   subject_table()
              │  subject (85 people)      │
              └──────────────────────────┘
                        │
                        ▼
        ┌────────────────────────────────────────────┐
        │  1. REPEATED GROUPED 5-FOLD CV              │   repeated_cv()
        │     15 different seeds                      │   grouped_folds()
        │     each seed → out-of-fold probabilities   │   oof_probabilities()
        │     → 15 AUCs → mean ± std                  │
        │     RESULT: 0.854 ± 0.020, [0.826, 0.893]   │
        └────────────────────────────────────────────┘
                        │  (pooled out-of-fold predictions)
                        ▼
        ┌────────────────────────────────────────────┐
        │  2. BOOTSTRAP 95% CONFIDENCE INTERVAL       │   bootstrap_ci()
        │     resample subjects 2000× → 2000 AUCs     │
        │     → 2.5th and 97.5th percentiles          │
        │     RESULT: [0.78, 0.94]                    │
        └────────────────────────────────────────────┘
                        │
                        ▼
        ┌────────────────────────────────────────────┐
        │  3. CALIBRATION + OPERATING POINT           │   sensitivity_at_
        │     Brier score = 0.144                     │   specificity()
        │     Sensitivity @ 90% specificity = 0.738   │
        └────────────────────────────────────────────┘
                        │
                        ▼
        ┌────────────────────────────────────────────┐
        │  4. LEAVE-ONE-COHORT-OUT                    │   loco()
        │     train CS2 → test CS1 = 0.906  (strong)  │
        │     train CS1 → test CS2 = 0.617  (weak!)   │
        └────────────────────────────────────────────┘
                        │
                        ▼
        ┌────────────────────────────────────────────┐
        │  5. PERMUTATION TEST (slow, ~minutes)       │   permutation_test()
        │     shuffle labels 500× → rerun CV each time│
        │     p = 0.002  → signal is real             │
        └────────────────────────────────────────────┘
                        │
                        ▼
        HONEST HEADLINE printed to terminal:
        "AUC ≈ 0.85, 95% CI [0.78–0.94], permutation p = 0.002"
```

---

## The five big ideas on the line

### 1. Repeated grouped cross-validation
A single split of 85 people is one roll of the dice. We roll it 15 times (15
seeds), each time shuffling **whole people** into folds so nobody's typing shows
up in both the training and testing halves. Fifteen AUCs give us a **mean**
(0.854) and a **standard deviation** (0.020) — the size of the wobble.

> Why our own `grouped_folds()` instead of scikit-learn's `GroupKFold`? Plain
> `GroupKFold` ignores the random seed — it produces the *same* split every time,
> so "15 seeds" would give 15 identical answers and a fake std of 0. Our helper
> shuffles the subjects by seed first, so the seeds actually vary.

### 2. Bootstrap confidence interval
The **bootstrap** treats our 85 subjects like a bag of marbles: draw 85 with
replacement (some appear twice, some not at all), recompute the AUC, and repeat
2000 times. The middle 95% of those 2000 scores is our **95% confidence
interval**: [0.78, 0.94]. It says "we are 95% confident the true AUC lives in
this range."

### 3. Permutation test
Here we *deliberately scramble the answers* — randomly relabel who has
Parkinson's — 500 times, and each time see how well the model can still score.
If the real score (≈0.85) beats almost all of the scrambled scores, the signal
is real. Only 1 in ~500 scrambles matched it, giving **p = 0.002**. This is the
strongest anti-cheating, anti-luck check we have.

### 4. Leave-One-Cohort-Out
The data comes from two recruitment groups, CS1 and CS2, which we know differ.
We train on one group and test entirely on the other. Result is revealing and
**asymmetric**: CS2 → CS1 scores a strong 0.906, but CS1 → CS2 drops to 0.617.
That gap is a genuine limitation we document rather than hide — it warns that the
pooled score is partly propped up by the easier direction.

### 5. Calibration & clinical operating point
A model can be good at *ranking* patients yet bad at stating honest
probabilities. The **Brier score** (0.144, lower is better) checks probability
honesty. **Sensitivity at 90% specificity** (0.738) answers the clinical
question: if we tune the tool to rarely false-alarm on healthy people (90%
specificity), it still catches about 74% of real patients.

---

## Inputs and outputs

| | |
|---|---|
| **Input** | `data/processed/cs1_enhanced_features.csv`, `cs2_enhanced_features.csv`, plus the raw MIT keystroke files (for the v2 features the same script also builds) |
| **Output** | Printed report: repeated-CV mean ± std, bootstrap 95% CI, Brier, sensitivity @ 90% spec, LOCO both directions, permutation p-value, and a plain-vs-ElasticNet comparison |
| **Run with** | `python3 scripts/phase5_experiments.py` (from the project root) |

> **Gotcha:** the permutation test reruns the whole CV 500 times, so the script
> takes a few minutes. That is expected — it is the price of proving the signal
> is real.
