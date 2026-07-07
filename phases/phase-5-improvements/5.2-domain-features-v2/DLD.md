# DLD — Domain Features v2

**Detailed-Level Design**
Module: `5.2-domain-features-v2` · Code: `scripts/phase5_experiments.py`

---

A **Detailed-Level Design** is the zoomed-in blueprint: the exact functions, what
goes in, what comes out, and — in the **Pseudo Logic** section — the algorithm
written as plain numbered steps you could follow with a pencil.

Every function below lives in `scripts/phase5_experiments.py`.

---

## The 15 v2 features (the full list)

| # | Feature | Family | Plain meaning |
|---|---|---|---|
| 1 | `hold_slope` | temporal-trend | Are your key-hold times drifting up (slowing) across the session? |
| 2 | `hold_third_ratio` | temporal-trend | Mean hold in the last third ÷ mean hold in the first third. |
| 3 | `hold_third_std_ratio` | temporal-trend | Same idea for the *spread* (std) instead of the mean. |
| 4 | `pause_frac_1s` | temporal-trend | Fraction of gaps between keys longer than 1 second. |
| 5 | `pause_frac_2s` | temporal-trend | Fraction of gaps longer than 2 seconds. |
| 6 | `pause_frac_3s` | temporal-trend | Fraction of gaps longer than 3 seconds. |
| 7 | `hold_perm_entropy` | nonlinear | How unpredictable the up-and-down *pattern* of hold times is. |
| 8 | `hold_rmssd` | nonlinear | Typical size of the jump from one hold time to the next. |
| 9 | `hold_sd1` | nonlinear | Short-term (beat-to-beat) variability of hold times. |
| 10 | `hold_sd2` | nonlinear | Long-term (overall) variability of hold times. |
| 11 | `hold_sd_ratio` | nonlinear | `sd1 / sd2` — balance of short-term vs long-term wobble. |
| 12 | `backspace_rate` | backspace | Backspaces ÷ total keys. |
| 13 | `mean_correction_latency` | backspace | Average time from the previous key to the backspace. |
| 14 | `mean_resume_latency` | backspace | Average time from a backspace to the next key. |
| 15 | `backspace_burst_count` | backspace | How many runs of ≥ 2 backspaces in a row. |

---

## Functions

### `_raw_rows(file_path) → list[(key, hold, press)]`
Opens one raw CSV and reads every row **without** dropping backspaces (the normal
loader drops them). Keeps only sane rows (`0 ≤ hold < 5` seconds, `press > 0`),
then sorts by press time so keystrokes are in the order they were typed.
- **In:** path to one raw session file.
- **Out:** list of `(key_name, hold_time, press_time)` tuples in time order.

### `backspace_features(rows) → dict` (4 features)
Given the rows from `_raw_rows`, finds every `"BackSpace"` key and computes the
four error-correction numbers. Returns safe zeros if the file is empty.
- **In:** the list of `(key, hold, press)` tuples.
- **Out:** `{backspace_rate, mean_correction_latency, mean_resume_latency,
  backspace_burst_count}`.

### `permutation_entropy(x, order=3, delay=1) → float`
Measures how unpredictable the *shape* of a sequence is, scaled to `[0, 1]`. It
slides a small window (default 3 samples) along the array, records the *rank
order* inside each window (e.g. "low-high-middle"), counts how often each ordering
appears, and returns the normalised entropy of those counts. A flat or perfectly
increasing signal → near 0; a jumbled signal → near 1.
- **In:** a 1-D array (here, hold times).
- **Out:** a single float in `[0, 1]`.

### `temporal_nonlinear_features(hold, press) → dict` (11 features)
Computes the temporal-trend + nonlinear + pause features from the hold-time array
and press-time array:
- **Trend:** `hold_slope` (line fitted through hold-vs-index),
  `hold_third_ratio`, `hold_third_std_ratio`.
- **Nonlinear:** `hold_perm_entropy` (calls `permutation_entropy`),
  `hold_rmssd`, `hold_sd1`, `hold_sd2`, `hold_sd_ratio` (the Poincaré numbers).
- **Pauses:** `pause_frac_1s`, `pause_frac_2s`, `pause_frac_3s` (from the gaps
  between successive press times).
- **In:** `hold` (array of hold times), `press` (array of press times).
- **Out:** dict of the 11 features. Guards small/degenerate inputs so no `NaN`.

### `extract_v2(file_path) → dict | None`
Ties it together for **one** session file: gets the normally-filtered hold/press
arrays via `nqDataLoader`, and if there are at least 5 keystrokes, combines
`temporal_nonlinear_features(...)` and `backspace_features(_raw_rows(...))` into
one dict of 15 features plus the `filename`. Returns `None` for tiny/empty files.

### `build_v2_tables() → {"CS1": df, "CS2": df}`
Loops over both cohorts. For each, reads the existing enhanced-feature CSV, runs
`extract_v2` on every raw file, and **merges** the 15 new columns onto the
enhanced table by `filename`. Adds a `cohort` label. This is the table the
ablation runs on.

> The evaluation functions (`repeated_cv`, `oof_probabilities`, `bootstrap_ci`,
> `report`, etc.) are shared with Phase 5.1 and documented there; this module only
> adds the *features* and calls that machinery.

---

## Pseudo Logic

Plain-English steps for the whole module, start to finish:

1. **Find the raw files.** For cohort CS1 and cohort CS2, list every raw
   keystroke CSV.
2. **For each file, read it twice:**
   1. Once the *normal* way (backspaces removed) → get the hold-time and
      press-time arrays.
   2. Once the *raw* way (`_raw_rows`, backspaces kept) → get the ordered list of
      keys and their times.
3. **Skip tiny files.** If fewer than 5 keystrokes survived, throw the file out
   (too little to learn from).
4. **Compute the temporal + nonlinear + pause features** from the hold/press
   arrays:
   - Fit a straight line through (hold time vs keystroke number); its steepness is
     `hold_slope`.
   - Split the session into thirds; divide last-third mean by first-third mean →
     `hold_third_ratio` (and the same for the spread).
   - Slide a 3-wide window along the hold times, note the rank-order in each
     window, and compute how mixed-up those orderings are → `hold_perm_entropy`.
   - Take the jumps between neighbouring hold times → `hold_rmssd`, and the
     Poincaré spread numbers `hold_sd1`, `hold_sd2`, `hold_sd_ratio`.
   - Look at the gaps between key presses; what fraction exceed 1 s, 2 s, 3 s →
     the three `pause_frac_*` numbers.
5. **Compute the backspace features** from the raw key list:
   - Count backspaces ÷ total keys → `backspace_rate`.
   - For each backspace: time since the previous key → correction latency; time to
     the next key → resume latency; average each.
   - Count the runs of ≥ 2 backspaces in a row → `backspace_burst_count`.
6. **Bundle** all 15 numbers with the file name into one row.
7. **Merge** every row onto the existing enhanced feature table (match by file
   name). Now each session has the old features *plus* the 15 new ones.
8. **Collapse to one row per person** by averaging that person's sessions
   (85 people total).
9. **Run the fair contest (ablation).** Score the model with:
   - only the old (enhanced) features → the baseline;
   - old + backspace family;
   - old + temporal-trend family;
   - old + nonlinear family;
   - old + all 15.
   Each score is an AUC averaged over 15 different random fold shufflings.
10. **Compare and record the verdict.** Every addition lowered the AUC, so we
    report "rejected at N = 85" and change nothing in production.
