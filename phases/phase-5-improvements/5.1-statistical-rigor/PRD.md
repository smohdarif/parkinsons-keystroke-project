# PRD — Statistical Rigor

**Product Requirements Document**
Module: `scripts/phase5_experiments.py`
Status: ✅ Implemented

---

## What is this, in one sentence?

Take the current headline number (subject-level AUC ≈ 0.88) and **put a
confidence interval around it** — so we can honestly say whether the model is
really that good, or whether we just got lucky on one random split.

---

## The Problem

Earlier phases reported a single number: a 5-fold split of the data gave an
**AUC of 0.880**. That sounds precise. It isn't.

Here is the catch. We only have **85 people** in the study. When you split 85
people into 5 groups, *which* people land in *which* group is partly luck. Shuffle
them a different way and the score jumps around. Think of it like judging a
basketball player from a single game: score 30 points once and you might be a
star — or you might have just had a hot night. One game is not enough to know.

At N = 85, one split can swing the AUC by roughly ±0.05. So the "0.880" we
reported could genuinely be anywhere from about **0.82 to 0.93**. That has two
serious consequences:

1. **We can't trust small improvements.** If a new feature in Module 5.2 adds
   "+0.02 AUC," that gain is smaller than the random wobble of a single split.
   We literally cannot tell if the feature helped or if we got a lucky shuffle.
2. **Nobody serious will believe a medical claim without error bars.** Doctors,
   scientists, and reviewers expect three things on any screening claim: a
   **confidence interval** (how wide is the uncertainty?), a **permutation
   p-value** (is the signal real or coincidence?), and an **external-cohort
   check** (does it work on a group it never trained on?). We didn't report any
   of these.

**This module fixes that.** It does not chase a bigger number. It measures how
much we can trust the number we already have. The expert review calls this the
single most valuable improvement in the whole project.

---

## Requirements (numbered)

- **R1 — Repeated grouped cross-validation.** Run 5-fold grouped
  cross-validation across many different random shuffles (15 seeds) and report
  the **mean ± standard deviation** of the AUC. This shows how much the score
  wobbles from one shuffle to the next.
- **R2 — Bootstrap 95% confidence interval.** Compute a **95% confidence
  interval** on the pooled out-of-fold AUC by resampling, so we can state a
  believable low-to-high range for the true score.
- **R3 — Permutation test.** Shuffle the answer labels hundreds of times (500),
  rerun the whole pipeline each time, and report an empirical **p-value**. This
  proves the signal is real and not something the model can conjure from noise.
- **R4 — Leave-One-Cohort-Out (LOCO).** Train on cohort CS1 and test on cohort
  CS2 (and vice versa). Report the AUC for each direction as the strictest
  "does it generalise to a group it never saw?" check we can do without a brand
  new dataset.
- **R5 — Calibration & clinical operating point.** Report the **Brier score**
  (are the model's probabilities honest?) and the **sensitivity at 90%
  specificity** (of the patients we would flag at a strict setting, how many
  real patients do we catch?).
- **R6 — Regularised, interpretable model.** Compare a plain Logistic Regression
  to an **ElasticNet** Logistic Regression. Goal is not more accuracy but a
  simpler, sparser model whose reasoning is easier to explain.
- **R7 — Honest headline.** Replace the old single number with an
  uncertainty-aware statement of the form:
  *"AUC ≈ 0.85, 95% CI [0.78–0.94], permutation p = 0.002."*

---

## In Scope

- A single runnable script (`scripts/phase5_experiments.py`) that produces:
  repeated-CV mean ± std, a bootstrap 95% CI, a permutation p-value, LOCO
  numbers both directions, a Brier score, and sensitivity at 90% specificity.
- A comparison of plain Logistic Regression vs ElasticNet Logistic Regression.
- Printing an honest, uncertainty-aware headline to the terminal.

## Out of Scope

- Inventing brand-new features — that is Module 5.2.
- Using an entirely separate dataset (Tappy) as an external test — that is
  Module 5.3.
- Any deep-learning model.
- Full nested hyper-parameter tuning with GridSearchCV. (The roadmap lists it;
  this implementation uses fixed sensible settings and focuses on the
  uncertainty measurements, which were the highest priority.)

---

## Definition of Done

Running `python3 scripts/phase5_experiments.py` from the project root prints all
of the following, and they match the numbers recorded in `TRACKER.md`:

1. Repeated grouped 5-fold CV over 15 seeds: **AUC mean ≈ 0.854, std ≈ 0.020**,
   range roughly **[0.826, 0.893]**.
2. Bootstrap **95% CI** on the pooled out-of-fold AUC: roughly **[0.78, 0.94]**.
3. **Brier score ≈ 0.144** and **sensitivity at 90% specificity ≈ 0.738**.
4. **LOCO**: train CS2 → test CS1 ≈ **0.906** (strong); train CS1 → test CS2 ≈
   **0.617** (weak). This asymmetry is reported honestly as a real limitation.
5. **Permutation test** (500 shuffles): **p ≈ 0.002** — the signal is real.
6. ElasticNet LR (≈0.852) ≈ plain LR (≈0.854): regularisation did not add
   accuracy but produced a sparser, more interpretable model.

**Success criterion:** the honest, defensible headline is stated as
**"AUC ≈ 0.85, 95% CI [0.78–0.94], permutation p = 0.002"** — reporting
uncertainty instead of chasing a bigger mean.
