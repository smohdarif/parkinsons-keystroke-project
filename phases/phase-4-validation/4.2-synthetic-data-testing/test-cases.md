# test-cases.md — What We Check and What We Expect

Each row is one thing we verify about the synthetic-data module. "Expected" is
the behaviour that means everything is working correctly.

| id | check | expected |
|----|-------|----------|
| TC-01 | `generate()` with defaults produces the right table size. | 160 rows from 80 subjects (2 sessions each). |
| TC-02 | The table has the 6 features + `subject_id` + `label`. | Columns: mean_hold, cv_hold, hold_mean_asymmetry, sample_entropy_hold, pause_ratio, mean_flight_time, subject_id, label. |
| TC-03 | Reproducibility: same `seed` -> same data. | Two calls with the same seed produce identical tables. |
| TC-04 | All feature values are non-negative (times can't be below zero). | Every feature value >= 0. |
| TC-05 | **Sanity** — no real difference (`effect_size=0.0`) scores near random. | Mean AUC over 5 seeds ~0.5 (measured 0.469); each single run < 0.65. |
| TC-06 | **Signal** — AUC rises as `effect_size` grows. | 0.00->0.444, 0.25->0.538, 0.50->0.690, 1.00->0.902, 1.50->0.983, 2.00->0.999 (monotonically increasing). |
| TC-07 | **Strong signal** scores high. | `evaluate(generate(effect_size=2.0))` > 0.90 (measured ~0.999). |
| TC-08 | **Noise** — AUC falls as noise rises (effect fixed 1.0). | 0.5->0.996, 1.0->0.902, 2.0->0.716, 4.0->0.597 (decreasing). |
| TC-09 | More noise is strictly worse than less noise. | `evaluate(effect=1.0, noise=0.5)` > `evaluate(effect=1.0, noise=4.0)`. |
| TC-10 | **Imbalance** — rare patients are still detected (effect 1.0). | 0.50->0.902, 0.30->0.900, 0.15->0.907 (all stay high). |
| TC-11 | `run_behaviour_suite()` prints all four experiment sections without error. | Four labelled sections print; script exits cleanly. |
| TC-12 | Whole thing runs from the project root with one command. | `python3 scripts/synthetic_data.py` completes and prints the report. |
