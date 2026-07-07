"""
Fast standalone test for the external-validation (Tappy) module.

No pytest needed -- just plain asserts and prints. Run from the PROJECT ROOT:

    python3 phases/phase-5-improvements/5.3-external-validation/test-scripts/test_tappy.py

This test is deliberately FAST: it does NOT parse the ~849 real Tappy files.
Instead it exercises the pure feature math on tiny made-up (synthetic) arrays.

What it checks (in plain English):
  1. There are exactly 11 transfer (scale-invariant) features.
  2. compute_features() on a small synthetic subject returns:
       - all-finite numbers (no NaN / inf), and
       - hold_mean_asymmetry between 0 and 1 (it is a ratio).
  3. sample_entropy() of a constant series is exactly 0.0, and an irregular
     series scores HIGHER than a constant one (more irregular => more entropy).

Each check prints PASS/FAIL.
"""

import os
import sys
import math

import numpy as np

# Add the project's scripts/ folder to the import path so we can import the
# module no matter where Python is started from (as long as it's the root).
HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "scripts"))

from tappy_external_validation import (  # noqa: E402
    compute_features,
    sample_entropy,
    TRANSFER_FEATURES,
)


def check(name, condition, detail):
    """Print PASS/FAIL for one check and return True/False."""
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name}: {detail}")
    return bool(condition)


def main():
    print("Running fast Tappy external-validation tests (no file parsing)...\n")
    results = []

    # --- Test 1: exactly 11 transfer features -----------------------------
    results.append(check(
        "11 transfer features",
        len(TRANSFER_FEATURES) == 11,
        f"expected 11, got {len(TRANSFER_FEATURES)} -> {TRANSFER_FEATURES}",
    ))

    # --- Build a tiny synthetic subject -----------------------------------
    # hold times (seconds), a matching hand array of 'L'/'R', and flight times.
    rng = np.random.default_rng(0)
    hold = np.abs(rng.normal(0.10, 0.03, size=40)) + 0.02   # ~40 key holds
    hand = np.array(["L", "R"] * 20)                        # alternating hands
    flight = np.abs(rng.normal(0.20, 0.08, size=40))        # gaps between keys

    feats = compute_features(hold, hand, flight)

    # --- Test 2: all returned values are finite ---------------------------
    all_finite = all(math.isfinite(v) for v in feats.values())
    results.append(check(
        "all features finite",
        all_finite,
        f"values = {{{', '.join(f'{k}={v:.3f}' for k, v in feats.items())}}}",
    ))

    # --- Test 3: hold_mean_asymmetry is a proper 0..1 ratio ---------------
    asym = feats["hold_mean_asymmetry"]
    results.append(check(
        "hold_mean_asymmetry in [0,1]",
        0.0 <= asym <= 1.0,
        f"expected 0<=x<=1, got {asym:.4f}",
    ))

    # --- Test 4: sample_entropy of a constant series is exactly 0 ---------
    const = np.full(100, 5.0)
    se_const = sample_entropy(const)
    results.append(check(
        "sample_entropy(constant) == 0.0",
        se_const == 0.0,
        f"expected 0.0, got {se_const}",
    ))

    # --- Test 5: irregular series has higher entropy than constant --------
    irregular = np.abs(rng.normal(0.10, 0.05, size=200)) + 0.01
    se_irr = sample_entropy(irregular)
    results.append(check(
        "sample_entropy(irregular) > sample_entropy(constant)",
        se_irr > se_const,
        f"irregular={se_irr:.4f} vs constant={se_const:.4f}",
    ))

    print()
    passed = sum(results)
    total = len(results)
    print(f"{passed}/{total} checks passed.")
    if passed != total:
        sys.exit(1)
    print("All Tappy feature-math tests passed.")


if __name__ == "__main__":
    main()
