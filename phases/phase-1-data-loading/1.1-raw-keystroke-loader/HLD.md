# HLD — Raw Keystroke Loader

**High-Level Design**
Phase 1 · Module 1.1 · Data Loading

---

## 1. The Big Picture

This module has **two pieces of code** that work as a team:

1. **`nqDataLoader.py`** — the "engine". This file came *with the dataset*, written
   by the researchers who collected the data. It does the heavy lifting: opening
   the file, reading the numbers, throwing out junk rows, and filtering out
   non-typing keys.

2. **`unified_data_loader.py`** — a thin "wrapper" we wrote on top. A *wrapper* is
   like a friendly front desk: the rest of our project doesn't need to know
   which engine to call for which file type — it just asks the wrapper, and the
   wrapper picks the right engine.

Think of it like ordering food: `unified_data_loader.py` is the waiter who takes
your order, and `nqDataLoader.py` is the kitchen that actually cooks it.

---

## 2. How the Pieces Fit Together

```
        raw .csv file
        (one typing session, e.g. 1401114972.068_001_014.csv)
              │
              ▼
   ┌──────────────────────────────┐
   │   unified_data_loader.py      │   "the waiter" (wrapper we wrote)
   │   UnifiedDataLoader.load()    │
   │                               │
   │   .csv  → load_mit()  ────────┼──┐
   │   .txt  → load_ikdd() (unused)│  │
   └──────────────────────────────┘  │
                                      │ calls
                                      ▼
   ┌──────────────────────────────────────────────┐
   │   nqDataLoader.py   "the kitchen" (dataset)    │
   │                                                │
   │   getDataFiltHelper(file_path)                 │
   │        │                                       │
   │        ▼                                       │
   │   loadDataFile()   read numbers from the CSV   │
   │        │                                       │
   │        ▼                                       │
   │   sanityCheck()    drop impossible rows        │
   │        │                                       │
   │        ▼                                       │
   │   filtData()       drop mouse/Shift/Backspace  │
   └──────────────────────────────────────────────┘
              │
              │  returns 4 equal-length NumPy arrays
              ▼
   keys ─┐  hold_times ─┐  press_times ─┐  release_times ─┐
         └──────────────┴───────────────┴─────────────────┘
              │
              ▼
   ┌──────────────────────────────┐
   │   PHASE 2 — Feature Engineering│  (averages, variability, rhythm...)
   └──────────────────────────────┘
```

---

## 3. What Comes Out

The engine returns **four arrays that line up**. An *array* is just an ordered
list of values (see `learning.md`). "Line up" means row #5 in every array is
about the exact same keystroke:

| Array | Meaning |
|---|---|
| `keys` | which key was pressed (e.g. `"n"`) |
| `hold_times` | how long the key was held down, in seconds |
| `press_times` | the moment the key went down (a timestamp, in seconds) |
| `release_times` | the moment the key came back up (a timestamp, in seconds) |

These four arrays are the *only* thing Phase 2 needs. Everything downstream
builds on this clean output.

---

## 4. Worked Example (a real keystroke)

From the real file **`1401114972.068_001_014.csv`**, look at the keystroke
`"n"`:

- **press time** = 1.8314 seconds (finger goes down)
- **release time** = 1.9508 seconds (finger comes up)
- **hold time** = release − press = 1.9508 − 1.8314 = **0.1194 seconds**

So this letter was held for about a tenth of a second — a perfectly normal,
quick tap. The loader keeps it. (A row claiming a 5-second hold would be thrown
out, because nobody holds a letter for 5 seconds while typing normally.)

---

## 5. Design Choices, Explained

- **Why reuse the dataset's loader instead of writing our own?** The researchers
  who built the dataset know its exact quirks (like the odd column order — see
  `DLD.md`). Reusing their tested code avoids subtle bugs.
- **Why a wrapper on top?** So later phases have *one* place to call, and so we
  can add support for other file types later without touching the rest of the
  code.
- **Why does the `.txt` / IKDD path exist but stay unused?** It was an
  experiment. It is kept for reference but excluded from real results because it
  fakes timestamps (data leakage). See `TRACKER.md`.
