# TRACKER — Domain Features v2

Status key: ✅ Done · ⚠️ Partial / needs attention · 🔲 Planned

## Status

| Item | Status | Notes |
|---|---|---|
| Modified raw loader that keeps backspaces | 🔲 | `FLT_NO_MOUSE | FLT_NO_LONG_META` only |
| Temporal-trend features (slope, first/last-third, rolling CV) | 🔲 | 8–10 new columns |
| DFA α on hold and flight | 🔲 | Depends on `nolds` (add to requirements) |
| Multiscale SampEn (scales 1–5) | 🔲 | Coarse-grain + SampEn |
| Permutation entropy (order 3, delay 1) | 🔲 | 1 column |
| Poincaré SD1 / SD2 / ratio on hold | 🔲 | 3 columns |
| RMSSD on hold | 🔲 | 1 column |
| Lag-1 autocorrelation of hold and flight | 🔲 | 2 columns |
| Hand-transition bucket latencies (mean + CV) | 🔲 | 6–8 columns |
| Backspace / error features (extracted before filtering) | 🔲 | 4 columns |
| Extended pause thresholds (1 s / 2 s / 3 s) | 🔲 | 3 columns |
| Burst statistics (count, length, duration, CV) | 🔲 | 4 columns |
| Between-session variability (per pID) | 🔲 | Broadcast; impute for singletons |
| Merge cleanly onto Phase-2 CSVs | 🔲 | Preserve every existing column |
| Unit tests (shape, no-NaN, monotonicity) | 🔲 | `test-scripts/test_features_v2.py` |
| Add `nolds` (or equivalent) to project deps | 🔲 | `pip install nolds` |
| Downstream re-evaluation on `cs*_features_v2.csv` | 🔲 | Run Module 5.1 on v2 tables |

## Success criteria

- `cs1_features_v2.csv` and `cs2_features_v2.csv` exist with **all Phase-2
  columns preserved** plus ≥ 20 new numeric columns.
- Unit tests pass; no NaNs on non-degenerate sessions.
- After Module 5.1 evaluation on v2, the **best model's 95% CI lower bound
  strictly exceeds** the v1 lower bound (otherwise the gain is inside noise).

## Changelog

- **2026-07-07** — Module scaffolded (PRD / HLD / DLD / TRACKER) alongside
  `expert-review.md`. No code yet.
