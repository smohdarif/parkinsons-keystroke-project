# Test Cases

These are the checks we run to make sure the feature-engineering module works
correctly. A **test case** is just a small experiment with a known right answer:
we do something, then check we got the answer we expected. If we do, the test
"passes."

The automated versions of T1-T4 live in
[`test-scripts/test_features.py`](test-scripts/test_features.py).

| ID | Check | Expected |
|---|---|---|
| T1 | Run `sample_entropy` on a regular signal vs an irregular signal. | Irregular value is greater than regular value (irregular ~ 2.307 > regular ~ 0.278). |
| T2 | Run `sample_entropy` on a constant (flat) or too-short array. | Returns `0.0`, no crash. |
| T3 | Open `cs1_enhanced_features.csv` and look for the 18 new columns. | All 18 new columns are present. |
| T4 | Check every `hold_mean_asymmetry` value. | Every value is between 0 and 1 (inclusive). |
| T5 | Count the rows after merging. | 62 rows for CS1, 54 rows for CS2. |
| T6 | Check the label column. | Every row has a label of 0 (healthy) or 1 (Parkinson's) — no blanks. |
| T7 | Worked-example sanity check: left mean 0.150 s, right mean 0.120 s. | `hold_mean_asymmetry` = 0.111 (about 11% imbalance). |
