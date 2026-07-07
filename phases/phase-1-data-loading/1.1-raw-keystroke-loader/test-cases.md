# Test Cases — Raw Keystroke Loader

Phase 1 · Module 1.1 · Data Loading

These are the checks we run to trust the loader. The automated version lives in
`test-scripts/test_loader.py` (run it from the project root).

| ID | What we check | Expected result |
|---|---|---|
| T1 | Load a known-good MIT CS1PD file with `nq.getDataFiltHelper` | Returns 4 arrays |
| T2 | The four arrays (keys, hold, press, release) are compared in length | All exactly the same length |
| T3 | The arrays are not empty after cleaning/filtering | Length is greater than 0 |
| T4 | Every returned hold time | Between 0 and 5 seconds (0 < hold < 5) |
| T5 | The returned press times | Non-decreasing — each one ≥ the one before |
| T6 | Hold time for the `"n"` keystroke in `1401114972.068_001_014.csv` | ≈ 0.1194 s (release 1.9508 − press 1.8314) |
| T7 | Non-typing keys (mouse, Shift/Alt/Control, BackSpace) | None remain in `keys` |
| T8 | A row with hold time ≥ 5 s or ≤ 0 | Dropped, never appears in output |
| T9 | A file that does not exist | Loader returns an error, does not crash the pipeline |
| T10 | A file with fewer than 5 valid keystrokes | Downstream feature step returns `None`, no crash |
