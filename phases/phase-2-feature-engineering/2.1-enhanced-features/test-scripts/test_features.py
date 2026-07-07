#!/usr/bin/env python3
"""
Plain test script (no pytest) for the enhanced feature-engineering module.

Run this from the PROJECT ROOT:

    python3 phases/phase-2-feature-engineering/2.1-enhanced-features/test-scripts/test_features.py

It checks three things:
  1. Sample entropy is HIGHER for an irregular signal than a regular one.
  2. Sample entropy of a constant (flat) array is exactly 0.0.
  3. If cs1_enhanced_features.csv exists: the 18 new columns are present and
     every hold_mean_asymmetry value is between 0 and 1.

It prints PASS / FAIL for each check and a summary at the end.
"""

import os
import sys

import numpy as np

# --- Make scripts/enhanced_features.py importable ---------------------------
# Assume we are run from the project root.
ROOT = os.getcwd()
SCRIPTS_DIR = os.path.join(ROOT, "scripts")
sys.path.insert(0, SCRIPTS_DIR)

from enhanced_features import sample_entropy  # noqa: E402

failures = 0


def check(name, condition):
    global failures
    if condition:
        print(f"PASS: {name}")
    else:
        print(f"FAIL: {name}")
        failures += 1


# --- Test 1: irregular signal should score higher than a regular one --------
rng = np.random.default_rng(42)
regular = np.sin(np.linspace(0, 20 * np.pi, 300))      # smooth, repeating wave
irregular = rng.random(300)                            # erratic random noise

se_regular = sample_entropy(regular)
se_irregular = sample_entropy(irregular)
print(f"  SampEn regular   = {se_regular:.3f}")
print(f"  SampEn irregular = {se_irregular:.3f}")
check("irregular SampEn > regular SampEn", se_irregular > se_regular)

# --- Test 2: constant array should be exactly 0.0 ---------------------------
constant = np.ones(50)
se_constant = sample_entropy(constant)
print(f"  SampEn constant  = {se_constant:.3f}")
check("SampEn of a constant array == 0.0", se_constant == 0.0)

# --- Test 3: enhanced CSV column + range checks (only if the file exists) ----
CSV_PATH = os.path.join(ROOT, "data", "processed", "cs1_enhanced_features.csv")
NEW_COLS = [
    "cv_hold", "cv_flight", "hold_skew", "hold_kurt", "hold_iqr",
    "hold_entropy", "sample_entropy_hold", "left_hold_mean", "right_hold_mean",
    "left_hold_std", "right_hold_std", "hold_mean_asymmetry",
    "hold_std_asymmetry", "left_hold_cv", "right_hold_cv",
    "pause_count", "pause_ratio", "pause_mean",
]

if os.path.exists(CSV_PATH):
    import pandas as pd

    df = pd.read_csv(CSV_PATH)
    missing = [c for c in NEW_COLS if c not in df.columns]
    check("all 18 new columns present in cs1_enhanced_features.csv", not missing)
    if missing:
        print(f"  missing columns: {missing}")

    asym = df["hold_mean_asymmetry"]
    check(
        "every hold_mean_asymmetry value is within [0, 1]",
        bool(((asym >= 0) & (asym <= 1)).all()),
    )
else:
    print(f"SKIP: {CSV_PATH} not found (run the pipeline first to test columns).")

# --- Summary ----------------------------------------------------------------
print()
if failures == 0:
    print("ALL TESTS PASSED")
    sys.exit(0)
else:
    print(f"{failures} TEST(S) FAILED")
    sys.exit(1)
