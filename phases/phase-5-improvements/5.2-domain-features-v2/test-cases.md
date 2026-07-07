# Test Cases — Domain Features v2

A **test case** is a small experiment with a known right answer: we do something,
then check we got what we expected. If we did, the test "passes."

The automated versions of T1–T3 live in
[`test-scripts/test_v2_features.py`](test-scripts/test_v2_features.py) and run in
a couple of seconds (they use tiny made-up inputs, **not** the full dataset — the
full ablation is far too slow for a quick check).

| ID | Check | Expected |
|---|---|---|
| T1 | Run `permutation_entropy` on an irregular (jumbled) array. | Result is a number between 0 and 1. |
| T2 | Compare `permutation_entropy` of an irregular array vs a perfectly increasing (monotonic) array. | Irregular value is **greater** than the monotonic value (jumbled = less predictable). |
| T3 | Run `backspace_features` on a small hand-made list of `(key, hold, press)` tuples that includes some `"BackSpace"` keys. | `backspace_rate` is between 0 and 1 (inclusive). |
| T4 | Run `temporal_nonlinear_features` on a small hold/press array. | Every returned value is **finite** — no `NaN`, no infinity. |
| T5 | Run `backspace_features` on an empty list. | Returns safe zeros, no crash. |
| T6 | Confirm backspaces exist in the raw data at all. | 4,064 backspaces found across 103 of 116 raw files (so the feature is computable). |
| T7 | Ablation verdict: baseline vs each feature family vs all-15. | Every addition scores **lower** than the 0.854 baseline (backspace 0.842, temporal 0.830, nonlinear 0.847, all 0.797) → v2 rejected at N = 85. |
