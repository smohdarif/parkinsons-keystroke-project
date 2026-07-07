# Tracker

A quick status board for this module. Legend:

- ✅ = Done and working
- ⚠️ = Partly done / needs attention
- 🔲 = Planned, not started yet

---

## Status

| Item | Status | Notes |
|---|---|---|
| Real sample entropy (fix bug #1) | ✅ | Verified: irregular (2.307) > regular (0.278). |
| Fix missing `return` in `advanced_feature_pipeline.py` (bug #2) | ✅ | Features are now actually handed back. |
| Left/right-hand asymmetry | ✅ | `hold_mean_asymmetry`, `hold_std_asymmetry` — the star feature. |
| CV / skew / kurtosis / IQR / entropy | ✅ | Descriptive shape and variability features added. |
| Pause features | ✅ | Long gaps > 0.5 s: count, ratio, mean. |
| Merge with existing features (keep old) | ✅ | Inner join on `filename`; nothing old lost. |
| Output tables | ✅ | `cs1_enhanced_features.csv` (62x38), `cs2_enhanced_features.csv` (54x38). |
| Backspace-rate feature | 🔲 | Needs raw files re-parsed before they are cleaned. |
| Per-key digraph timing | 🔲 | Future idea: timing of specific letter pairs. |

---

## Changelog

- **2026-07-03** — Added 18 new features and merged them onto the existing tables.
  Produced `cs1_enhanced_features.csv` (62 rows, 38 cols) and
  `cs2_enhanced_features.csv` (54 rows, 38 cols).
- **2026-07-03** — Fixed bug #1: `sample_entropy` now computes a real sample
  entropy instead of returning the standard deviation. Verified irregular > regular.
- **2026-07-03** — Fixed bug #2: `extract_features()` in
  `advanced_feature_pipeline.py` now returns its features (was missing a `return`).
- **2026-07-03** — Added the star feature `hold_mean_asymmetry` plus the full
  left/right-hand statistics.
