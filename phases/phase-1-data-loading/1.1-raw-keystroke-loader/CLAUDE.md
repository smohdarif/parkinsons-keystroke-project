# CLAUDE.md — Onboarding for an AI Agent

Module 1.1 · Raw Keystroke Loader (Phase 1 · Data Loading)

Read this before touching anything in this module.

---

## Purpose

Turn one raw keystroke `.csv` file into four equal-length, cleaned NumPy arrays
`(keys, hold_times, press_times, release_times)` that Phase 2 (feature
engineering) consumes. This module only *loads and cleans* — it does not compute
features or train models.

---

## Key Paths (absolute)

- Dataset loader ("engine"):
  `data/neuroQWERTY(raw downloaded data from kaggle)/nqDataLoader.py`
- Wrapper we wrote ("front desk"):
  `scripts/unified_data_loader.py`
- Real CS1PD data files:
  `data/neuroQWERTY(raw downloaded data from kaggle)/MIT-CS1PD/data_MIT-CS1PD/`
- This module's docs:
  `phases/phase-1-data-loading/1.1-raw-keystroke-loader/`
- Test script:
  `phases/phase-1-data-loading/1.1-raw-keystroke-loader/test-scripts/test_loader.py`

---

## Entry Point

```python
keys, hold_times, press_times, release_times = nq.getDataFiltHelper(file_path)
```

- Lives in `nqDataLoader.py` (module-level function, not on the class).
- Internally: `loadDataFile()` → `sanityCheck()` → `filtData()`.
- The wrapper's `UnifiedDataLoader.load(path)` dispatches `.csv` → this function.

Raw CSV columns (note the non-obvious order): `col0=key`, `col1=hold time`,
`col2=release time`, `col3=press time`. The loader swaps so `press=col3`,
`release=col2`.

---

## Gotchas

1. **Run from the project root.** `unified_data_loader.py` adds the neuroQWERTY
   folder to `sys.path` using a **relative** path
   (`os.path.abspath("data/neuroQWERTY(...)/")`). If you run from a different
   working directory the import fails. The test script handles this by building
   an absolute path from `__file__`.
2. **The loader filters keys.** Output does **not** contain every key you typed —
   mouse events, `Shift`/`Alt`/`Control`, and `BackSpace` are removed, and
   invalid-timing rows are dropped. So the output is shorter than the raw file.
   That is expected, not a bug.
3. **Folder name has parentheses and spaces** (`neuroQWERTY(raw downloaded data
   from kaggle)`). Always quote it in shell commands and paths.
4. **Do NOT re-enable the IKDD (`.txt`) loader** for real results — it fabricates
   timestamps and causes data leakage. See `TRACKER.md`.
5. **`nqDataLoader.py` targets old Python quirks** (e.g. a `long` type in the
   unused `si` branch). Stick to the PD (`.csv`) path, which is the tested one.

---

## Definition of Done (quick check)

Run from project root:

```
python "phases/phase-1-data-loading/1.1-raw-keystroke-loader/test-scripts/test_loader.py"
```

Expect it to print **PASS**: four equal-length non-empty arrays, all hold times
in (0, 5), press times non-decreasing.
