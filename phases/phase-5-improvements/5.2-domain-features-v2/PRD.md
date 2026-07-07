# PRD — Domain Features v2

**Product Requirements Document**
Module: `5.2-domain-features-v2`
Code: `scripts/phase5_experiments.py`
Status: ⚠️ **Implemented, measured, and honestly rejected** (see Result)

---

## What is this, in one sentence?

We invented 15 new Parkinson's-specific "features" (numbers that describe typing)
that the current model does not use, added them to the model, measured whether
they helped — and found that **they made the model slightly worse**, so we did
**not** keep them.

> **Read this first.** This module is a *negative result*. That is not a failure —
> it is the whole point. A good scientist writes down what *didn't* work just as
> carefully as what did, so nobody wastes time trying it again and everybody
> learns *why* it didn't work. This document is written to be proud of.

---

## The hypothesis (what we believed before we ran it)

Neurologists say Parkinson's disease (PD) shows up in **how movement changes over
time**, not just in an average. Our current model only looks at averages and
spreads (e.g. "on average this person holds keys down for 0.12 seconds"). So we
believed that adding features which capture the *dynamics* of typing would let the
model see signals it currently misses, and push the **AUC** up.

> **AUC** ("Area Under the Curve") is our headline score. Think of it as: *pick one
> real PD patient and one healthy person at random — what is the chance the model
> gives the patient the higher risk score?* 1.0 is perfect, 0.5 is a coin-flip.
> Our current honest score is **AUC ≈ 0.854**.

We proposed three families of new features:

1. **Backspace / error-correction features** — how often you delete and how long
   you take to notice and fix a mistake. (PD affects error-correction.)
2. **Within-session temporal-trend features** — do you *slow down* as the session
   goes on? (Slowing down is called **bradykinesia**, a core PD sign.)
3. **Nonlinear-dynamics features** — the "texture" and rhythm-of-the-rhythm of
   your typing, borrowed from how doctors analyse heartbeat variability.

**Hypothesis (H1):** adding any of these families raises AUC above the 0.854
baseline.

---

## Requirements (numbered)

- **R1 — Compute backspace features.** Re-read the raw typing files *without* the
  usual filter that throws away backspaces, and compute: `backspace_rate`,
  `mean_correction_latency`, `mean_resume_latency`, `backspace_burst_count`.
- **R2 — Compute temporal-trend features.** For the hold-time series: `hold_slope`
  (are hold times rising over the session?), `hold_third_ratio` and
  `hold_third_std_ratio` (last third vs first third), plus pause fractions at
  1 s / 2 s / 3 s thresholds.
- **R3 — Compute nonlinear-dynamics features.** `hold_perm_entropy`,
  `hold_rmssd`, `hold_sd1`, `hold_sd2`, `hold_sd_ratio`.
- **R4 — Merge, don't replace.** Attach all 15 new features onto the existing
  *enhanced* feature table so we can compare old-vs-new fairly (apples to apples).
- **R5 — Ablation study.** Measure the model **once per feature family added on
  its own**, and once with **all 15 together**, versus the baseline. (An
  *ablation* means adding/removing one piece at a time to see what each piece
  does.)
- **R6 — Measure honestly.** Use the same rigorous evaluation as Phase 5.1
  (15-seed repeated grouped cross-validation), and report the result *whatever it
  is* — good or bad.

---

## In Scope

- Writing the feature-computing functions and the ablation harness inside
  `scripts/phase5_experiments.py`.
- Confirming the raw data actually *contains* backspaces (so the feature is even
  computable).
- Reporting the honest verdict.

## Out of Scope

- Digraph / bigram / hand-transition features (proposed in the review, not built
  here).
- Between-session variability features.
- Changing the production pipeline. Because the result was negative, **nothing
  from this module is merged into the real model.**

---

## Definition of Done

Done means we can *honestly answer one question*: **do these features help at our
current dataset size?** Not "did they help" (we hoped), but "we measured it and we
know." Done specifically means:

1. All 15 features compute without crashing on real raw files.
2. The ablation runs and prints a baseline number and one number per feature
   family and one number for all-together.
3. The verdict is written down plainly, with numbers, in `TRACKER.md` and
   `learning.md`.

---

## Result (the honest verdict)

We ran it. Every single addition **lowered** the score. Using plain Logistic
Regression with 15-seed repeated grouped cross-validation:

| What we fed the model | AUC | vs baseline |
|---|---|---|
| Enhanced features only (**baseline**) | **0.854 ± 0.020** | — |
| + backspace features only | 0.842 ± 0.027 | 🔻 worse |
| + temporal-trend features only | 0.830 ± 0.023 | 🔻 worse |
| + nonlinear-dynamics features only | 0.847 ± 0.019 | 🔻 worse |
| + **all 15** v2 features | 0.797 ± 0.026 | 🔻🔻 much worse |

**Conclusion.** The features are **not bad ideas** — they are grounded in real PD
research. The problem is **too little data**: with only **85 subjects**, the model
already has more knobs (34 features) than it can safely learn. Adding 15 more
knobs made it **overfit** — memorise the 85 people instead of learning the general
pattern. These features may well help once the dataset grows to *hundreds* of
subjects. See `learning.md` for the "memorising vs understanding" explanation.
