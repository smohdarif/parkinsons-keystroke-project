# TRACKER — Domain Features v2

Status key: ✅ Done · ⚠️ Tried but rejected · 🔲 Planned

> **Headline:** the v2 features were fully **implemented and measured**, and then
> **deliberately not adopted** — they *reduce* accuracy at our current dataset
> size (N = 85 subjects). This is a documented negative result, not unfinished
> work.

---

## Status

| Item | Status | Notes |
|---|---|---|
| Confirm backspaces exist in raw data | ✅ Done | 4,064 backspaces across 103 of 116 files — feature is computable. |
| `_raw_rows()` raw reader (keeps backspaces) | ✅ Done | Bypasses the `FLT_NO_BACK` filter. |
| `backspace_features()` (4 features) | ✅ Done | rate, correction latency, resume latency, burst count. |
| `permutation_entropy()` | ✅ Done | Order 3, delay 1; normalised to [0, 1]. |
| `temporal_nonlinear_features()` (11 features) | ✅ Done | slope, third ratios, perm-entropy, RMSSD, Poincaré SD1/SD2, pause fractions. |
| `extract_v2()` + `build_v2_tables()` | ✅ Done | Merges 15 features onto the enhanced tables. |
| Per-group ablation vs baseline | ✅ Done | 15-seed repeated grouped CV, plain LR. |
| **Adopt backspace features into production** | ⚠️ Tried but rejected | Implemented and measured (0.842 vs 0.854 baseline) — **NOT adopted**; reduces accuracy at N = 85. |
| **Adopt temporal-trend features into production** | ⚠️ Tried but rejected | Implemented and measured (0.830 vs 0.854) — **NOT adopted**; reduces accuracy at N = 85. |
| **Adopt nonlinear-dynamics features into production** | ⚠️ Tried but rejected | Implemented and measured (0.847 vs 0.854) — **NOT adopted**; reduces accuracy at N = 85. |
| **Adopt all 15 v2 features into production** | ⚠️ Tried but rejected | Implemented and measured (0.797 vs 0.854) — **NOT adopted**; overfits at N = 85. |
| Digraph / hand-transition features | 🔲 Planned | Proposed in the review; not built in this module. |
| Between-session variability features | 🔲 Planned | Proposed in the review; not built in this module. |
| Re-test v2 features on a larger dataset | 🔲 Planned | Revisit if N grows to hundreds of subjects. |

---

## Results (plain Logistic Regression, 15-seed repeated grouped CV)

| Feature set | AUC | Verdict |
|---|---|---|
| Enhanced features only (baseline) | **0.854 ± 0.020** | reference |
| + backspace features only | 0.842 ± 0.027 | 🔻 worse |
| + temporal-trend features only | 0.830 ± 0.023 | 🔻 worse |
| + nonlinear-dynamics features only | 0.847 ± 0.019 | 🔻 worse |
| + all 15 v2 features | 0.797 ± 0.026 | 🔻🔻 much worse |

**Conclusion:** every addition lowered accuracy. The features are not "bad" —
there just isn't enough data (85 subjects) to learn from more of them without
overfitting. They may help once the dataset grows to hundreds of subjects.

---

## Changelog

- **2026-07-07** — Implemented all 15 v2 features (backspace, temporal-trend,
  nonlinear-dynamics), merged them onto the enhanced tables, and ran the
  per-group ablation.
- **2026-07-07** — Recorded the negative result: every feature family lowered
  AUC. Marked all v2 features ⚠️ *tried but rejected*. Decision: **do not merge
  into the production pipeline at N = 85.**
- **2026-07-07** — Documented the module (PRD, HLD, DLD, learning, test cases,
  this tracker, CLAUDE onboarding) and added the fast unit test
  `test-scripts/test_v2_features.py`.
