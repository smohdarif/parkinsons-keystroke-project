# Phase 4 — Validation

Proves the results are real, not artefacts of flawed data.

## Modules
- **4.1-data-diagnostics** — `scripts/diagnostic_audit.py`: class balance,
  missing values, feature signal (mutual information / correlation), and a
  Kolmogorov–Smirnov dataset-shift test. Flags the leakage trap in the mixed
  "master" dataset (all patients from MIT, all healthy from IKDD).
- **4.2-synthetic-data-testing** — `scripts/synthetic_data.py`: generates
  fake-but-realistic data where we control the truth, to confirm the model
  behaves correctly (≈0.5 AUC when there is no signal, rising as signal grows,
  falling as noise grows, robust to class imbalance).

## Key point
The synthetic sanity test (no signal → AUC ≈ 0.47) is the strongest evidence the
pipeline does not leak or hallucinate signal.
