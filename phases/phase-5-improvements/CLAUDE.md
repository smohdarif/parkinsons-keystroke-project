# Phase 5 — Accuracy & Robustness Improvements

Follow-up to Phases 1–4. Focuses on lifting the honest subject-level AUC beyond
the current **0.880** and — more importantly — on quantifying the uncertainty
around it.

The full audit and prioritised roadmap lives in `expert-review.md`.

## Modules

- **5.1-statistical-rigor** — repeated GroupKFold, bootstrap CIs, nested
  hyper-parameter tuning, Leave-One-Cohort-Out, and probability calibration.
- **5.2-domain-features-v2** — new Parkinson's-specific features: within-session
  temporal trends (bradykinesia proxy), digraph / hand-transition timing,
  backspace / error-rate features, extended pause structure, and non-linear
  dynamics (DFA, MSE, Poincaré, permutation entropy).
- **5.3-external-validation** — Tappy dataset as an external test set,
  plus reproducibility fixes (missing base-feature generator, fencing off
  invalid scripts, threshold-sweep target correction).

## Key point

At N = 85 subjects the true 95% CI on AUC is roughly ±0.05, so **Phase 5.1 must
land before any Phase 5.2 feature gain can be believed**. Order matters:
5.1 → 5.2 → 5.3.

## Reference

See `expert-review.md` for the full audit, expected AUC gains per item, effort
estimates, and citations to the underlying PD-keystroke literature (Giancardo
2016, Adams 2017, Iakovakis 2018, Arroyo-Gallego 2017, Papadopoulos 2019).
