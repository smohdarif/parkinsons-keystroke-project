# test-cases.md — What We Check

These are the specific things we verify to prove the module is correct. The
fast, runnable checks live in `test-scripts/test_tappy.py` (they use tiny
made-up data and do **not** parse the 849 real files). The slower checks marked
"(full run)" come from actually running
`python3 scripts/tappy_external_validation.py`.

| id | check | expected |
|---|---|---|
| T1 | `TRANSFER_FEATURES` has exactly 11 features | `len(TRANSFER_FEATURES) == 11` |
| T2 | The 11 feature names match the documented list | names equal `cv_hold, cv_flight, hold_skew, hold_kurt, hold_entropy, sample_entropy_hold, hold_mean_asymmetry, hold_std_asymmetry, left_hold_cv, right_hold_cv, pause_ratio` |
| T3 | `compute_features` returns all 11 keys on tiny synthetic input | dict has exactly the 11 feature names |
| T4 | Every returned feature value is a finite number | no `NaN`, no `inf` for any of the 11 values |
| T5 | `hold_mean_asymmetry` is a proper 0–1 ratio | `0 <= hold_mean_asymmetry <= 1` |
| T6 | `sample_entropy` of a constant series is 0 | `sample_entropy([5,5,5,...]) == 0.0` |
| T7 | `sample_entropy` rises with irregularity | `sample_entropy(irregular) > sample_entropy(constant)` |
| T8 | `sample_entropy` stays fast on huge input (cap=500) | a 100k-point series returns quickly (subsampled to 500) |
| T9 | (full run) MIT table has 85 subjects | 85 rows (42 PD, 43 healthy) |
| T10 | (full run) Tappy table has 198 subjects with ≥50 taps + label | 198 rows (148 PD, 50 healthy) |
| T11 | (full run) Within-MIT 5-fold AUC | ≈ 0.788 |
| T12 | (full run) Within-Tappy 5-fold AUC | ≈ 0.484 (near-random) |
| T13 | (full run) Zero-shot MIT→Tappy AUC | ≈ 0.606 (below the 0.70 bar) |
| T14 | (full run) Verdict text reflects weak transfer | prints "WEAK transfer (domain gap dominates)" |
| T15 | `load_tappy_labels` reads `Parkinsons: True/False` correctly | `True → 1`, `False → 0`, missing → skipped |
| T16 | `load_tappy_user_data` drops malformed / out-of-range rows | rows with <8 fields, bad hold/latency, or bad hand are skipped |
