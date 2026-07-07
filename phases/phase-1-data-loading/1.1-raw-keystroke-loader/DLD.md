# DLD — Raw Keystroke Loader

**Detailed-Level Design**
Phase 1 · Module 1.1 · Data Loading

---

## 1. The Key Function

```python
keys, hold_times, press_times, release_times = nq.getDataFiltHelper(file_path)
```

| | |
|---|---|
| **What you give it** | `file_path` — a string, the location of one raw `.csv` file |
| **What you get back** | four **NumPy arrays**, all the same length |
| **Array 1** | `dataKeys` — the key labels (e.g. `"n"`) |
| **Array 2** | `dataHT` — hold times, in seconds |
| **Array 3** | `dataTimeStart` — press timestamps, in seconds |
| **Array 4** | `dataTimeEnd` — release timestamps, in seconds |

A *NumPy array* is a fast, number-friendly list (explained in `learning.md`).
"Same length" and "line up" means position #10 in all four arrays describes the
same single keystroke.

---

## 2. What the Raw CSV Actually Contains

Each line of the raw file is one keystroke with **four comma-separated columns**.
Here is the tricky part — the columns are **not** in the order you'd guess:

| Column | Position | Meaning |
|---|---|---|
| `col0` | 1st | **key label** — which key, e.g. `"n"` |
| `col1` | 2nd | **hold time** — how long it was held (seconds) |
| `col2` | 3rd | **release time** — timestamp when the key came up |
| `col3` | 4th | **press time** — timestamp when the key went down |

> **Watch out:** release time comes *before* press time in the file (column 2 vs
> column 3), even though in real life you press *before* you release. The loader
> knows this and swaps them into the correct order internally
> (`dataTimeStart = col3`, `dataTimeEnd = col2`).

### A real row

From `1401114972.068_001_014.csv`:

```
"n", 0.1194, 1.9508, 1.8314
 │      │       │       └── col3 = press time  = 1.8314 s
 │      │       └────────── col2 = release time = 1.9508 s
 │      └────────────────── col1 = hold time    = 0.1194 s
 └───────────────────────── col0 = key          = "n"
```

Check: release − press = 1.9508 − 1.8314 = **0.1194 s**, which matches the
hold-time column exactly. 

---

## 3. Cleaning Rules (`sanityCheck`)

After the numbers are read in, a row is **dropped** if **any** of these are true:

| Rule | Drop the row when... | Why |
|---|---|---|
| C1 | hold time **< 0** | You can't release a key before you press it — impossible. |
| C2 | hold time **≥ 5 seconds** | Nobody holds a letter for 5+ seconds while typing; the person paused or walked away. |
| C3 | press time **≤ 0** | A timestamp of zero or negative is garbage. |
| C4 | release time **≤ 0** | Same — garbage timestamp. |
| C5 | press times go **backwards** in time | Keystrokes should march forward in time; a row that jumps back is corrupted ordering. |

---

## 4. Filtering Rules (`filtData`)

Even valid rows may be keys we don't want. The loader uses **bit flags** (little
on/off switches) to choose which to remove. For this module the switches turned
ON are `FLT_NO_MOUSE | FLT_NO_LONG_META | FLT_NO_BACK`:

| Flag | Removes | Example labels dropped |
|---|---|---|
| `FLT_NO_MOUSE` | mouse events | `"mouse1"`, `"mouseWheel"` |
| `FLT_NO_LONG_META` | long modifier keys | `"Shift_L"`, `"Alt_R"`, `"Control_L"` |
| `FLT_NO_BACK` | the backspace key | `"BackSpace"` |

These are not normal "rhythm" keystrokes, so they'd add noise unrelated to
finger motor control. (See `learning.md` for the reasoning.)

---

## 5. Pseudo Logic

Plain-English, numbered steps for what `getDataFiltHelper` does:

```
1. OPEN the CSV file at file_path.
2. READ every line into four columns:
      col0 = key label
      col1 = hold time
      col2 = release time
      col3 = press time
3. STORE them, but SWAP the timestamps so the order is natural:
      press   = col3   (the earlier moment)
      release = col2   (the later moment)
4. CLEAN (sanityCheck) — go through the rows and DROP a row if:
      a. hold time  < 0            (impossible)
      b. hold time  >= 5 seconds   (not real typing)
      c. press time  <= 0          (garbage timestamp)
      d. release time <= 0         (garbage timestamp)
      e. press times run backwards (rows out of order)
5. FILTER (filtData) — DROP a row if its key is:
      a. a mouse event
      b. a long meta key (Shift / Alt / Control)
      c. the BackSpace key
6. RETURN the four surviving, lined-up arrays:
      (keys, hold_times, press_times, release_times)
```

---

## 6. Failure Behaviour

- If the file does not exist, `loadDataFile` returns an error string instead of
  crashing.
- Callers (in later phases) wrap the loader in a `try/except` so one broken file
  is skipped and the rest keep processing (requirement R6).
