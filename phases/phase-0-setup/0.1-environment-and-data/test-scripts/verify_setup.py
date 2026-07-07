#!/usr/bin/env python3
"""
verify_setup.py — Module 0.1 environment & data checker.

Run this from the PROJECT ROOT:

    python3 phases/phase-0-setup/0.1-environment-and-data/test-scripts/verify_setup.py

What it does (plain English):
  1. Tries to import the six software tools the project needs and reports which
     (if any) are missing.
  2. Checks that the two MIT data folders exist.
  3. Checks that the two ground-truth (answer-key) CSV files exist.
  4. Prints a clear PASS / FAIL summary.

No pytest, no fancy framework -- just imports, plain asserts, and prints so a
beginner can read exactly what happened.
"""

import importlib
import os
import sys

# --- Where is the project root? ---------------------------------------------
# This script lives four folders deep:
#   <root>/phases/phase-0-setup/0.1-environment-and-data/test-scripts/verify_setup.py
# We walk four parents up to find the root, so the data checks work no matter
# where the script is launched from.
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", "..", "..", ".."))

DATA_ROOT = os.path.join(
    PROJECT_ROOT, "data", "neuroQWERTY(raw downloaded data from kaggle)"
)

# The six tools we need. (scikit-learn is imported as "sklearn".)
REQUIRED_PACKAGES = [
    "pandas",
    "numpy",
    "scipy",
    "sklearn",       # this is scikit-learn
    "statsmodels",
    "xgboost",
]

# The folders and answer-key files that must exist.
REQUIRED_DIRS = [
    os.path.join(DATA_ROOT, "MIT-CS1PD"),
    os.path.join(DATA_ROOT, "MIT-CS2PD"),
]
REQUIRED_FILES = [
    os.path.join(DATA_ROOT, "MIT-CS1PD", "GT_DataPD_MIT-CS1PD.csv"),
    os.path.join(DATA_ROOT, "MIT-CS2PD", "GT_DataPD_MIT-CS2PD.csv"),
]


def check_imports():
    """Try importing each tool. Return the list of ones that FAILED."""
    print("1) Checking Python packages (software tools)...")
    missing = []
    for pkg in REQUIRED_PACKAGES:
        try:
            importlib.import_module(pkg)
            label = "scikit-learn" if pkg == "sklearn" else pkg
            print(f"   [OK]      {label}")
        except ImportError:
            label = "scikit-learn" if pkg == "sklearn" else pkg
            print(f"   [MISSING] {label}   -> install with: pip3 install {label}")
            missing.append(label)
    return missing


def check_paths():
    """Check the data folders and answer-key files. Return list of what's MISSING."""
    print("\n2) Checking data folders...")
    missing = []
    for d in REQUIRED_DIRS:
        if os.path.isdir(d):
            print(f"   [OK]      {os.path.relpath(d, PROJECT_ROOT)}")
        else:
            print(f"   [MISSING] {os.path.relpath(d, PROJECT_ROOT)}")
            missing.append(d)

    print("\n3) Checking ground-truth (answer-key) files...")
    for f in REQUIRED_FILES:
        if os.path.isfile(f):
            print(f"   [OK]      {os.path.relpath(f, PROJECT_ROOT)}")
        else:
            print(f"   [MISSING] {os.path.relpath(f, PROJECT_ROOT)}")
            missing.append(f)
    return missing


def main():
    print("=" * 64)
    print("Module 0.1 setup check")
    print(f"Project root: {PROJECT_ROOT}")
    print("=" * 64)

    missing_pkgs = check_imports()
    missing_paths = check_paths()

    print("\n" + "=" * 64)
    if not missing_pkgs and not missing_paths:
        print("RESULT: PASS  -- environment and data are ready. ")
        print("=" * 64)
        # Plain asserts double as a machine-checkable confirmation.
        assert not missing_pkgs
        assert not missing_paths
        sys.exit(0)
    else:
        print("RESULT: FAIL  -- fix the items below, then run this script again.")
        if missing_pkgs:
            print("\n  Missing packages:")
            for p in missing_pkgs:
                print(f"    - {p}   (pip3 install {p})")
        if missing_paths:
            print("\n  Missing data folders/files:")
            for p in missing_paths:
                print(f"    - {os.path.relpath(p, PROJECT_ROOT)}")
        print("=" * 64)
        sys.exit(1)


if __name__ == "__main__":
    main()
