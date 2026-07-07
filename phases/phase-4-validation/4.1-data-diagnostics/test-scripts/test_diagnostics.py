"""
test_diagnostics.py — plain-assert tests for the Data-Diagnostics module.

No pytest required. Run from the PROJECT ROOT:

    python3 phases/phase-4-validation/4.1-data-diagnostics/test-scripts/test_diagnostics.py

What it does:
  1. Loads the CS1 and CS2 enhanced feature tables (or SKIPS if they are missing).
  2. For a few shared numeric features, runs a Kolmogorov-Smirnov test between
     CS1 and CS2 and asserts every p-value is a valid probability in [0, 1].
  3. Computes and prints the class balance for the combined data.
  4. Prints PASS or FAIL at the end.
"""

import os
import sys

import pandas as pd
from scipy.stats import ks_2samp

# ---------------------------------------------------------------------------
# Locate the data files. Paths are relative to the PROJECT ROOT.
# ---------------------------------------------------------------------------
CS1_PATH = "data/processed/cs1_enhanced_features.csv"
CS2_PATH = "data/processed/cs2_enhanced_features.csv"

# Columns that are answers / IDs, not real typing features. We never KS-test these.
LEAKAGE_COLS = {"label", "gt", "pID", "file", "filename",
                "file_1", "file_2", "nqScore", "updrs108"}


def main():
    # --- Step 1: load data, or SKIP cleanly if it's not there ---------------
    if not (os.path.exists(CS1_PATH) and os.path.exists(CS2_PATH)):
        print("SKIP: enhanced feature CSVs not found.")
        print(f"      Looked for:\n        {CS1_PATH}\n        {CS2_PATH}")
        print("      Run this from the project root, or generate the feature "
              "files first.")
        return

    cs1 = pd.read_csv(CS1_PATH)
    cs2 = pd.read_csv(CS2_PATH)
    print(f"Loaded CS1 {cs1.shape} and CS2 {cs2.shape}")

    # --- Step 2: KS test on a few shared numeric features -------------------
    # A "shared numeric feature" is a column that (a) exists in both datasets,
    # (b) is a number, and (c) is not a leakage/ID column.
    shared_numeric = [
        c for c in cs1.columns
        if c in cs2.columns
        and c not in LEAKAGE_COLS
        and pd.api.types.is_numeric_dtype(cs1[c])
        and pd.api.types.is_numeric_dtype(cs2[c])
    ]

    # Just check a handful, as the task asks.
    features_to_test = shared_numeric[:5]
    assert len(features_to_test) > 0, "No shared numeric features to test!"
    print(f"Running KS test on {len(features_to_test)} shared features: "
          f"{features_to_test}")

    for feature in features_to_test:
        # ks_2samp asks: do CS1 and CS2 look like the same distribution?
        ks_stat, ks_p = ks_2samp(cs1[feature].dropna(), cs2[feature].dropna())
        print(f"  {feature:>20s} | ks_stat={ks_stat:.4f} | p={ks_p:.4f}")
        # A p-value is a probability, so it MUST live in [0, 1].
        assert 0.0 <= ks_p <= 1.0, f"KS p-value out of range for {feature}: {ks_p}"

    # --- Step 3: class balance for the combined data ------------------------
    combined = pd.concat([cs1, cs2], ignore_index=True)
    assert "label" in combined.columns, "No 'label' column found!"
    balance = combined["label"].value_counts().sort_index()
    total = int(balance.sum())
    print("\nCombined class balance (0 = healthy, 1 = Parkinson's):")
    for label_value, count in balance.items():
        pct = 100.0 * count / total if total else 0.0
        print(f"  label {label_value}: {int(count)} ({pct:.1f}%)")

    # --- Done ---------------------------------------------------------------
    print("\nPASS: all diagnostic checks passed.")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as err:
        print(f"\nFAIL: {err}")
        sys.exit(1)
