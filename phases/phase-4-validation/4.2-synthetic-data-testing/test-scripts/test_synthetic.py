"""
Standalone behaviour test for the synthetic-data module.

No pytest needed -- just plain asserts and prints. Run from the PROJECT ROOT:

    python3 phases/phase-4-validation/4.2-synthetic-data-testing/test-scripts/test_synthetic.py

What it checks (in plain English):
  1. NO signal  -> the model should be near random (AUC < 0.65).
  2. STRONG signal -> the model should score high (AUC > 0.90).
  3. MORE noise -> the model should do WORSE than with less noise.

Each check prints the AUC it saw and PASS/FAIL.
"""

import os
import sys

# Add the project's scripts/ folder to the import path so we can import the
# generator no matter where Python is started from (as long as it's the root).
HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "scripts"))

from synthetic_data import generate, evaluate  # noqa: E402


def check(name, condition, detail):
    """Print PASS/FAIL for one check and return True/False."""
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name}: {detail}")
    return condition


def main():
    print("Running synthetic-data behaviour tests...\n")
    results = []

    # --- Test 1: no signal => near random ---------------------------------
    auc_none = evaluate(generate(effect_size=0.0))
    print(f"AUC (effect_size=0.0, no signal)   = {auc_none:.3f}")
    results.append(check(
        "no-signal is near random",
        auc_none < 0.65,
        f"expected < 0.65, got {auc_none:.3f}",
    ))

    # --- Test 2: strong signal => high ------------------------------------
    auc_strong = evaluate(generate(effect_size=2.0))
    print(f"AUC (effect_size=2.0, strong)      = {auc_strong:.3f}")
    results.append(check(
        "strong-signal is high",
        auc_strong > 0.90,
        f"expected > 0.90, got {auc_strong:.3f}",
    ))

    # --- Test 3: more noise => worse --------------------------------------
    auc_low_noise = evaluate(generate(effect_size=1.0, noise=0.5))
    auc_high_noise = evaluate(generate(effect_size=1.0, noise=4.0))
    print(f"AUC (effect=1.0, noise=0.5, clean) = {auc_low_noise:.3f}")
    print(f"AUC (effect=1.0, noise=4.0, messy) = {auc_high_noise:.3f}")
    results.append(check(
        "more noise hurts",
        auc_low_noise > auc_high_noise,
        f"expected clean > messy, got {auc_low_noise:.3f} vs {auc_high_noise:.3f}",
    ))

    print()
    passed = sum(results)
    total = len(results)
    print(f"{passed}/{total} checks passed.")
    if passed != total:
        sys.exit(1)
    print("All behaviour tests passed -- the model behaves the way it should.")


if __name__ == "__main__":
    main()
