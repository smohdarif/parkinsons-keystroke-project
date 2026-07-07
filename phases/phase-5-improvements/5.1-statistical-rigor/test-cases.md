# Test Cases — Statistical Rigor

These are the specific things we check to prove the rigor code behaves correctly.
The fast, automated checks (T1–T5) run in `test-scripts/test_rigor.py` with plain
assertions — no pytest, no full 15-seed run, no permutation test. T6–T12 are the
outcome checks confirmed from a real end-to-end run of
`scripts/phase5_experiments.py`.

| id | what we check | expected |
|----|---------------|----------|
| T1 | `grouped_folds` yields the requested number of folds on a small synthetic groups array | exactly 5 `(train, test)` pairs |
| T2 | No subject (group) appears in both the train and test side of the same fold | zero overlap in every fold |
| T3 | Every row is used as test exactly once across all folds | each index tested once; folds cover all rows |
| T4 | Different seeds produce different splits (the whole reason for the custom splitter) | seed 1 and seed 2 give different fold assignments |
| T5 | `bootstrap_ci` on synthetic `(y, prob)` returns an ordered interval inside [0, 1] | returns `(lo, hi)` with `0 <= lo < hi <= 1` |
| T6 | Repeated grouped 5-fold CV over 15 seeds — mean AUC | ≈ 0.854 |
| T7 | Repeated CV — standard deviation and range | std ≈ 0.020, range ≈ [0.826, 0.893] |
| T8 | Bootstrap 95% CI on pooled out-of-fold AUC | ≈ [0.78, 0.94] |
| T9 | Brier score and sensitivity at 90% specificity | Brier ≈ 0.144, sensitivity ≈ 0.738 |
| T10 | Leave-One-Cohort-Out AUC, both directions | CS2→CS1 ≈ 0.906, CS1→CS2 ≈ 0.617 (asymmetry expected) |
| T11 | Permutation test p-value (500 label shuffles) | p ≈ 0.002 (< 0.01 → signal is real) |
| T12 | ElasticNet LR vs plain LR AUC | ≈ 0.852 vs ≈ 0.854 (a tie; ElasticNet kept for interpretability) |

**How to run the fast checks (T1–T5):**

```bash
python3 phases/phase-5-improvements/5.1-statistical-rigor/test-scripts/test_rigor.py
```

**How to confirm the outcome checks (T6–T12):**

```bash
python3 scripts/phase5_experiments.py
```

> T6–T12 take a few minutes (the permutation test reruns the whole
> cross-validation 500 times). The automated script deliberately skips them to
> stay fast.
