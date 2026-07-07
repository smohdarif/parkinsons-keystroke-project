#!/usr/bin/env python3
"""
Test script for the Raw Keystroke Loader (Phase 1, Module 1.1).

Plain asserts + prints, no pytest. Run from the PROJECT ROOT:

    python "phases/phase-1-data-loading/1.1-raw-keystroke-loader/test-scripts/test_loader.py"

It loads one real MIT-CS1PD file and checks that the loader returns four
equal-length, non-empty, valid arrays.
"""

import os
import sys
import glob

# --- Locate the project root and the dataset folder -------------------------
# This file lives at:
#   <root>/phases/phase-1-data-loading/1.1-raw-keystroke-loader/test-scripts/test_loader.py
# so the project root is four directories up from this file.
THIS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(THIS_DIR, "..", "..", "..", ".."))

NEURO_QWERTY_DIR = os.path.join(
    PROJECT_ROOT, "data", "neuroQWERTY(raw downloaded data from kaggle)"
)
CS1_DATA_DIR = os.path.join(NEURO_QWERTY_DIR, "MIT-CS1PD", "data_MIT-CS1PD")

# Add the neuroQWERTY folder to the import path so we can import the loader.
sys.path.append(NEURO_QWERTY_DIR)
import nqDataLoader as nq  # noqa: E402


def fail(msg):
    print("FAIL: " + msg)
    sys.exit(1)


def main():
    # --- Pick the first .csv file via glob ----------------------------------
    csv_files = sorted(glob.glob(os.path.join(CS1_DATA_DIR, "*.csv")))
    if not csv_files:
        fail("No .csv files found in {}".format(CS1_DATA_DIR))

    file_path = csv_files[0]
    print("Loading file: {}".format(os.path.basename(file_path)))

    # --- Load it ------------------------------------------------------------
    keys, hold_times, press_times, release_times = nq.getDataFiltHelper(file_path)

    # T2/T3: four arrays, equal length, non-empty
    lengths = [len(keys), len(hold_times), len(press_times), len(release_times)]
    if len(set(lengths)) != 1:
        fail("Arrays are not equal length: {}".format(lengths))
    print("OK  T2: all four arrays equal length ({} keystrokes)".format(lengths[0]))

    if lengths[0] == 0:
        fail("Arrays are empty after cleaning/filtering")
    print("OK  T3: arrays are non-empty")

    # T4: all hold times between 0 and 5 seconds
    for i, ht in enumerate(hold_times):
        if not (0 < float(ht) < 5):
            fail("Hold time out of range at index {}: {}".format(i, ht))
    print("OK  T4: all hold times are between 0 and 5 seconds")

    # T5: press times are non-decreasing
    for i in range(1, len(press_times)):
        if float(press_times[i]) < float(press_times[i - 1]):
            fail(
                "Press times decrease at index {}: {} < {}".format(
                    i, press_times[i], press_times[i - 1]
                )
            )
    print("OK  T5: press times are non-decreasing (in chronological order)")

    print("\nPASS: raw keystroke loader works on a real file.")


if __name__ == "__main__":
    main()
