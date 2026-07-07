# PRD — Raw Keystroke Loader

**Product Requirements Document**
Phase 1 · Module 1.1 · Data Loading

---

## 1. The Problem (in plain English)

We are trying to spot early signs of Parkinson's disease by looking at *how*
someone types — not *what* they type, but the tiny timing patterns of their
fingers. Parkinson's affects movement, so the rhythm of typing can change in
ways that are too small for a human to notice but a computer can measure.

The raw data we downloaded (from a research dataset on Kaggle) comes as a pile
of **CSV files**. A CSV ("Comma-Separated Values") file is just a plain text
table — think of it as a spreadsheet saved as text, where each row is one line
and the columns are separated by commas.

Each row in these files records **one keystroke** (one press of one key) and the
timing around it. The trouble is that the raw files are messy:

- Some rows have **impossible numbers** — negative times, or a key supposedly
  held down for hours.
- Some rows are **not real typing** — mouse clicks, or the person holding
  `Shift` / `Ctrl`, or hitting `Backspace`.
- Some rows are **out of order** in time.

Before any machine learning can happen, we need a reliable tool that opens one
of these messy files and hands back clean, tidy lists of numbers.

**Goal of this module:** open a raw keystroke file and turn it into four
matching lists — *which key*, *how long it was held*, *when it was pressed*, and
*when it was released* — with all the junk removed.

---

## 2. Requirements

| # | Requirement |
|---|---|
| **R1** | Read one raw `.csv` file and return four arrays: `(keys, hold_times, press_times, release_times)`. |
| **R2** | The four arrays must always be **the same length** and line up row-for-row (item #3 in one array describes the same keystroke as item #3 in every other array). |
| **R3** | Remove **invalid rows**: hold time below 0 seconds, hold time of 5 seconds or more, any press/release time that is zero or negative, and keystrokes whose press times run backwards in time. |
| **R4** | Remove **non-typing keys**: mouse events, the long "meta" keys (`Shift`, `Alt`, `Control`), and `Backspace`. |
| **R5** | Provide one simple entry point that the rest of the project can call: `nq.getDataFiltHelper(file_path)`. |
| **R6** | Be robust: a single bad file should never crash the whole pipeline — callers wrap the loader in a try/except and skip files that fail. |

---

## 3. In Scope

- Loading the MIT **CS1PD** and **CS2PD** datasets (the two neuroQWERTY typing
  studies that use the same CSV layout).
- Cleaning and filtering rows as described in R3 and R4.
- Returning NumPy arrays ready for Phase 2 (feature engineering).

## 4. Out of Scope

- The **IKDD** "healthy typist" dataset. A loader for it exists in
  `unified_data_loader.py`, but it is **deliberately NOT used** for the honest
  evaluation. IKDD does not record real press/release timestamps, so the loader
  would have to *invent* them — and fake timestamps leak clues into the model
  (called "data leakage"). See `TRACKER.md` and Phase 4 for the full warning.
- Feature engineering (averages, variability, etc.) — that is Phase 2.
- Training or evaluating any model — later phases.

---

## 5. Definition of Done

This module is "done" when:

1. Given **any** MIT-CS1PD or CS2PD file, calling `nq.getDataFiltHelper(path)`
   returns four arrays of **equal length**.
2. Every returned **hold time** is between 0 and 5 seconds.
3. The returned **press times** are non-decreasing (in chronological order).
4. Only real typing keystrokes remain — no mouse, `Shift`/`Alt`/`Control`, or
   `Backspace`.
5. The test script `test-scripts/test_loader.py` prints **PASS** on a real file.
