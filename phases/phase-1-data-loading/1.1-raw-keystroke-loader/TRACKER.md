# Tracker — Raw Keystroke Loader

Phase 1 · Module 1.1 · Data Loading

Legend: ✅ done · ⚠️ exists but has a caveat · 🔲 not started

---

## Status

| Item | Status | Notes |
|---|---|---|
| Load MIT CS1PD files | ✅ | via `nqDataLoader.getDataFiltHelper` (dataset-provided) |
| Load MIT CS2PD files | ✅ | same CSV layout, same loader |
| Cleaning rules (sanityCheck) | ✅ | drops hold<0, hold≥5, times≤0, out-of-order presses |
| Filtering rules (filtData) | ✅ | drops mouse, Shift/Alt/Control, BackSpace |
| Wrapper entry point | ✅ | `unified_data_loader.py` → `UnifiedDataLoader.load(path)` |
| Robust to bad files | ✅ | callers wrap the loader in try/except and skip failures |
| Test script | ✅ | `test-scripts/test_loader.py`, run from project root |
| IKDD (`.txt`) loader | ⚠️ | **Exists but intentionally NOT used.** See warning below. |
| Column-order gotcha documented | ✅ | release=col2, press=col3 — see `DLD.md` |

---

## ⚠️ Important warning: the IKDD loader is NOT used

`unified_data_loader.py` contains a `load_ikdd()` method for the IKDD "healthy
typist" dataset. It is kept for reference only and is **excluded from all honest
results**.

Reason: IKDD does not record real press/release timestamps. To make it fit our
format, the loader would have to **invent** timestamps
(`pressArr = np.linspace(...)`). Fake, evenly-spaced timestamps accidentally
hand the model a giveaway signal about which dataset a sample came from — this is
called **data leakage** (the model "cheats" by learning the source instead of
the disease). Using it would make results look great but mean nothing. See
Phase 4 for the full explanation.

---

## Changelog

| Date | Change |
|---|---|
| 2026-07-07 | Documented module 1.1: PRD, HLD, DLD, learning, test-cases, tracker, CLAUDE, plus runnable test script. |
| (earlier) | Reused dataset's `nqDataLoader.py`; added `unified_data_loader.py` wrapper. |
| (earlier) | Added IKDD loader, then quarantined it due to timestamp-leakage risk. |
