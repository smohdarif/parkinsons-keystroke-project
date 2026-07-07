# TRACKER — Synthetic-Data Testing

Legend: ✅ done and working &nbsp;•&nbsp; ⚠️ works but has a caveat &nbsp;•&nbsp; 🔲 not started

## Status

| Item | Status | Notes |
|------|--------|-------|
| `generate()` — synthetic subject factory | ✅ | 160 rows / 80 subjects by default; 6 features + label. |
| `evaluate()` — same pipeline as real data | ✅ | GroupKFold + StandardScaler + LogisticRegression -> AUC. |
| `run_behaviour_suite()` — 4 experiments | ✅ | Prints all four sections. |
| Experiment 1: Sanity (no signal ~0.5) | ✅ | Mean AUC 0.469 — correctly near random. Proves no leakage. |
| Experiment 2: Signal grows | ✅ | AUC climbs 0.444 -> 0.999 as effect_size 0.0 -> 2.0. |
| Experiment 3: Noise rises | ✅ | AUC falls 0.996 -> 0.597 as noise 0.5 -> 4.0. |
| Experiment 4: Imbalance | ✅ | AUC ~0.90 held even at pd_fraction 0.15. |
| One-command run from root | ✅ | `python3 scripts/synthetic_data.py`. |
| Standalone assertion test script | ✅ | `test-scripts/test_synthetic.py` (plain asserts, no pytest). |
| Documentation (PRD/HLD/DLD/learning/tests) | ✅ | This folder. |
| Realism of synthetic features vs real data | ⚠️ | Features are *plausible*, not validated against real distributions — by design (out of scope). |

## Changelog

- **2026-07-07** — Wrote full documentation set (PRD, HLD, DLD, learning,
  test-cases, this tracker, CLAUDE.md) and the standalone `test_synthetic.py`
  assertion script. Recorded the real measured AUC numbers from the actual run.
- **2026-07-07** — Confirmed all four experiments behave as expected; Sanity
  test near 0.5 confirms the pipeline does not leak or hallucinate signal.
