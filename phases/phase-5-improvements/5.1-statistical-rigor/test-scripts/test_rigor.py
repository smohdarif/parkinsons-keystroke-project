"""
Fast tests for the statistical-rigor module (Phase 5.1).

Plain asserts + prints, no pytest. Run from the PROJECT ROOT:

    python3 phases/phase-5-improvements/5.1-statistical-rigor/test-scripts/test_rigor.py

These are the FAST checks only. They import grouped_folds and bootstrap_ci from
scripts/phase5_experiments.py and exercise them on tiny synthetic data. They do
NOT run the full 15-seed cross-validation or the permutation test (those take
minutes and belong to the full end-to-end run of phase5_experiments.py).
"""

import os
import sys

import numpy as np

# Make scripts/ importable regardless of where we run from.
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.append(os.path.join(ROOT, "scripts"))

from phase5_experiments import grouped_folds, bootstrap_ci  # noqa: E402


def test_grouped_folds_yields_five_folds():
    # 10 subjects, 3 rows each (sessions) -> 30 rows.
    groups = np.repeat(np.arange(10), 3)
    folds = list(grouped_folds(groups, n_splits=5, seed=0))
    assert len(folds) == 5, f"expected 5 folds, got {len(folds)}"
    print("PASS: grouped_folds yields exactly 5 folds")


def test_no_group_in_both_train_and_test():
    groups = np.repeat(np.arange(10), 3)
    for i, (tr, te) in enumerate(grouped_folds(groups, n_splits=5, seed=0)):
        train_groups = set(groups[tr])
        test_groups = set(groups[te])
        overlap = train_groups & test_groups
        assert not overlap, f"fold {i}: groups {overlap} leak across train/test"
    print("PASS: no subject appears in both train and test of the same fold")


def test_every_row_tested_once():
    groups = np.repeat(np.arange(10), 3)
    tested = np.zeros(len(groups), dtype=int)
    for _, te in grouped_folds(groups, n_splits=5, seed=0):
        tested[te] += 1
    assert np.all(tested == 1), "every row must be in the test set exactly once"
    print("PASS: every row is used as test exactly once")


def test_seeds_produce_different_splits():
    groups = np.repeat(np.arange(10), 3)
    f1 = [set(groups[te]) for _, te in grouped_folds(groups, 5, seed=1)]
    f2 = [set(groups[te]) for _, te in grouped_folds(groups, 5, seed=2)]
    assert f1 != f2, "different seeds should give different splits (unlike GroupKFold)"
    print("PASS: different seeds produce different splits")


def test_bootstrap_ci_returns_valid_interval():
    rng = np.random.default_rng(0)
    # Synthetic (y, prob) with a clear signal so both classes are present.
    y = np.array([0] * 40 + [1] * 40)
    prob = np.concatenate([rng.uniform(0.0, 0.6, 40), rng.uniform(0.4, 1.0, 40)])
    lo, hi = bootstrap_ci(y, prob, n=500, seed=0)
    assert 0.0 <= lo < hi <= 1.0, f"bad interval: ({lo}, {hi})"
    print(f"PASS: bootstrap_ci returns valid interval ({lo:.3f}, {hi:.3f})")


if __name__ == "__main__":
    tests = [
        test_grouped_folds_yields_five_folds,
        test_no_group_in_both_train_and_test,
        test_every_row_tested_once,
        test_seeds_produce_different_splits,
        test_bootstrap_ci_returns_valid_interval,
    ]
    failed = 0
    for t in tests:
        try:
            t()
        except AssertionError as e:
            failed += 1
            print(f"FAIL: {t.__name__}: {e}")
        except Exception as e:  # import/setup problems
            failed += 1
            print(f"FAIL: {t.__name__}: unexpected error: {e}")

    print("-" * 50)
    if failed == 0:
        print(f"ALL {len(tests)} TESTS PASSED")
    else:
        print(f"{failed} of {len(tests)} TESTS FAILED")
        sys.exit(1)
