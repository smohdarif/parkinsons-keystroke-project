# Phase 1 — Data Loading

Reads raw keystroke CSV files and turns each into four aligned arrays: which
key, hold time, press time, release time — cleaned of junk rows and non-typing
keys.

## Modules
- **1.1-raw-keystroke-loader** — `nqDataLoader.py` (dataset-provided) does the
  heavy lifting; `scripts/unified_data_loader.py` is a thin wrapper.

## Key point
Entry point: `nq.getDataFiltHelper(path)` → `(keys, hold_times, press_times,
release_times)`. Rows with hold time < 0 or ≥ 5 s, non-positive times, or
out-of-order presses are dropped; mouse / Shift / Ctrl / BackSpace keys are
filtered out.
