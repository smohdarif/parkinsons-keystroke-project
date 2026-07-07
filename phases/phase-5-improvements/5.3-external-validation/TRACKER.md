# TRACKER — External Validation

Status key: ✅ Done · ⚠️ Partial / needs attention · 🔲 Planned

## Status

| Item | Status | Notes |
|---|---|---|
| Tappy user-metadata loader | 🔲 | user_id → label, sex, age band, hand affected |
| Tappy session loader | 🔲 | Reconstruct press_times from cumulative latency |
| Tappy feature parity (v2 features where semantically valid) | 🔲 | Mask + `feature_available` column for missing ones |
| MIT training-median imputation for Tappy missing cols | 🔲 | Never use Tappy statistics |
| Fit Module-5.1 best pipeline on 100% MIT | 🔲 | Includes isotonic calibration |
| Zero-shot Tappy evaluation | 🔲 | AUC, sens@90-spec, PPV, NPV, Brier |
| AUC-drop reporting vs MIT internal CV | 🔲 | Central number of the module |
| Ablation without imputed columns | 🔲 | Sanity check on imputation impact |
| `base_features.py` — reproduce base 16 features | 🔲 | Fills the reproducibility gap |
| Diff regenerated CSVs against checked-in ones | 🔲 | Document any drift |
| Move invalid scripts to `scripts/legacy/` | 🔲 | + `README.md` explaining each |
| Update `run_baselines.py` threshold sweep to LR | 🔲 | Small in-place fix |
| Update `phases/CLAUDE.md` with base-features step | 🔲 | Canonical run order |
| Runnable test script | 🔲 | `test-scripts/test_external.py` |

## Success criteria

- **Zero-shot Tappy AUC ≥ 0.70** (subject level).
- **AUC drop from MIT internal CV ≤ 0.20**.
- `scripts/base_features.py` reproduces `cs1_features.csv` /
  `cs2_features.csv` — either byte-for-byte, or with every difference
  documented and justified in this TRACKER.
- No invalid script remains inside `scripts/` (all moved to
  `scripts/legacy/`).

## Changelog

- **2026-07-07** — Module scaffolded (PRD / HLD / DLD / TRACKER) alongside
  `expert-review.md`. No code yet.
