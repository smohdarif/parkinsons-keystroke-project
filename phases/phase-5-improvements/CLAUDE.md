# Phase 5 — Expert-Review Improvements

Phase 5 acts on an external expert review of the whole pipeline
([`expert-review.md`](expert-review.md)). It is where we stopped chasing a
bigger accuracy number and started making the result **honest and defensible** —
and where we tested two things that, importantly, **did not work** (and saying so
is the point).

## The three findings in one line each

1. **The honest number is lower than it looked.** The single-split AUC of 0.880
   was optimistic. Across 15 different fold shufflings the real performance is
   **AUC ≈ 0.85, 95% CI [0.78–0.94]**, and a permutation test confirms the signal
   is real (**p = 0.002**).
2. **More features made it worse.** Adding disease-specific features (backspace,
   temporal trend, nonlinear dynamics) *reduced* accuracy — with only 85 subjects
   the model overfits. We did **not** adopt them.
3. **It does not transfer to phones.** Trained on MIT desktop typing, the model
   scores only **0.61 AUC** zero-shot on the Tappy mobile dataset. The
   Parkinson's typing signature is modality-specific.

## Modules

| Module | Folder | Scope | Verdict |
|---|---|---|---|
| 5.1 | `5.1-statistical-rigor` | Repeated CV, confidence intervals, permutation test, leave-one-cohort-out, calibration | **Adopt** — pure win |
| 5.2 | `5.2-domain-features-v2` | Backspace / temporal / nonlinear features | **Reject** — overfit at N=85 |
| 5.3 | `5.3-external-validation` | Zero-shot test on the Tappy dataset | **Finding** — does not transfer |

## Why a "negative" phase is valuable

Real science reports what *didn't* work. Phase 5 turns the project from "I got
88%" into "I measured ~0.85 with a confidence interval, proved it's not luck,
found where it breaks (a second cohort, and mobile data), and said so." That is a
stronger and more trustworthy story than a single big number.

## Scripts

- `scripts/phase5_experiments.py` — rigor harness (5.1) + v2 features & ablation (5.2)
- `scripts/tappy_external_validation.py` — Tappy zero-shot test (5.3)

Both run from the project root. Note: the permutation test and the Tappy parse
each take a few minutes.

## Honest headline to report

> Subject-level AUC ≈ 0.85 (95% CI 0.78–0.94), permutation p = 0.002.
> Limitations: weak cross-cohort transfer (CS1→CS2 = 0.62) and no zero-shot
> transfer to mobile typing (Tappy = 0.61).

See `expert-review.md` for the original audit, per-item effort estimates, and
citations (Giancardo 2016, Adams 2017, Iakovakis 2018, Arroyo-Gallego 2017,
Papadopoulos 2019).
