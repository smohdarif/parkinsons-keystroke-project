# DLD — Detailed-Level Design

**Module:** Enhanced Feature Engineering (`scripts/enhanced_features.py`)

---

## What is this document?

A **DLD (Detailed-Level Design)** is the close-up, nuts-and-bolts version of the
HLD. If the HLD is the theme-park map, the DLD is the wiring diagram for each
ride. Here we describe exactly what each function takes in, gives back, and does
step by step.

---

## 1. The functions

### `sample_entropy(x, m=2, r=0.2)`

- **What it takes in:** `x`, a list of numbers — here, the hold times (how long
  each key was held down). `m` = the *template length*, i.e. how many values in a
  row we compare at once (default 2). `r` = the *tolerance*, how close two values
  must be to count as "the same" (default 0.2, meaning 0.2 x the spread of the
  data).
- **What it gives back:** a single number, always 0 or higher. **Low = regular,
  predictable rhythm. High = irregular, erratic rhythm.**
- **What it does:** it counts how often short runs of the typing rhythm *repeat*
  within the tolerance, first for runs of length `m`, then for runs of length
  `m+1`, and reports how much rarer the longer runs are. Erratic typing has fewer
  repeats, so the number comes out higher.
- **Safe behaviour:** if the list is too short (fewer than `m + 2` values) or
  totally flat (no spread at all), it safely returns `0.0` instead of crashing.

### `extract_new_features(file_path)`

- **What it takes in:** `file_path`, the location of one raw keystroke file.
- **What it gives back:** a **dictionary** (a labelled bag of values — each value
  has a name, like `"cv_hold": 0.42`) containing the `filename` plus all 18 new
  features. If the file has too little data (fewer than 5 hold times), it returns
  `None` so it can be skipped.
- **What it does:** loads and cleans the raw file, computes the descriptive
  features, splits the hold times by which hand pressed each key, computes the
  left/right asymmetry, computes pause statistics, and packs everything into the
  dictionary.

### `build(existing_csv, raw_dir, out_csv)`

- **What it takes in:** `existing_csv` (the old feature table to keep), `raw_dir`
  (the folder full of raw files), and `out_csv` (where to save the result).
- **What it gives back:** the merged table (and saves it to `out_csv`).
- **What it does:** loops over every raw file in the folder, calls
  `extract_new_features()` on each, stacks the results into a table, and
  **merges** that table onto `existing_csv` using the shared `filename` column.
  If one raw file is broken, it prints a warning and keeps going.

---

## 2. The 18 new features

| # | Feature | What it means (plain English) |
|---|---|---|
| 1 | `cv_hold` | Relative bumpiness of hold times (spread divided by average). |
| 2 | `cv_flight` | Relative bumpiness of flight times (gaps between presses). |
| 3 | `hold_skew` | Is the hold-time distribution lopsided to one side? |
| 4 | `hold_kurt` | Does it have fat tails — occasional very-long holds? |
| 5 | `hold_iqr` | Spread of just the middle 50% of hold times. |
| 6 | `hold_entropy` | Disorder of a 10-bin histogram of hold times (Shannon entropy). |
| 7 | `sample_entropy_hold` | Irregularity of the hold-time rhythm (the FIXED sample entropy). |
| 8 | `left_hold_mean` | Average hold time for left-hand keys. |
| 9 | `right_hold_mean` | Average hold time for right-hand keys. |
| 10 | `left_hold_std` | Spread of hold times for left-hand keys. |
| 11 | `right_hold_std` | Spread of hold times for right-hand keys. |
| 12 | `hold_mean_asymmetry` | How lop-sided the two hands' averages are — **the KEY feature.** |
| 13 | `hold_std_asymmetry` | How lop-sided the two hands' spreads are. |
| 14 | `left_hold_cv` | Relative bumpiness of left-hand hold times. |
| 15 | `right_hold_cv` | Relative bumpiness of right-hand hold times. |
| 16 | `pause_count` | How many long hesitations (gaps > 0.5 s) there were. |
| 17 | `pause_ratio` | What fraction of the gaps were long hesitations. |
| 18 | `pause_mean` | Average length of those long hesitations. |

**The star feature, `hold_mean_asymmetry`, is computed as:**

```
hold_mean_asymmetry = | mean(left) - mean(right) | / ( mean(left) + mean(right) )
```

The vertical bars mean "absolute value" (drop any minus sign — we only care how
*far apart* the hands are, not which one is slower). A value of 0 means the hands
are perfectly balanced; a bigger value means more imbalance.

**Worked example:** left-hand average hold = 0.150 s, right-hand average = 0.120 s:

```
| 0.150 - 0.120 | / ( 0.150 + 0.120 ) = 0.030 / 0.270 = 0.111
```

So this person has an 11% imbalance between their hands.

---

## 3. Hand assignment

Which hand types which key, based on standard touch typing:

- **LEFT** = `q w e r t a s d f g z x c v b`
- **RIGHT** = `y u i o p h j k l n m`

Every key press is sorted into the correct hand's bucket using these lists.

---

## Pseudo Logic

*"Pseudo logic" means the recipe written in plain English steps — not real code,
just the idea, so anyone can follow along.*

### `extract_new_features(file_path)`

1. Open the raw file and get four things: the **keys** pressed, the **hold times**
   (how long each key was held), the **press** times, and the **release** times.
2. If there are fewer than 5 hold times, give up on this file (return `None`) —
   too little data to trust.
3. Compute **flight times** = the gaps between one key press and the next.
4. Compute the descriptive numbers: relative bumpiness of holds and flights
   (`cv_hold`, `cv_flight`), the distribution shape (`hold_skew`, `hold_kurt`),
   the middle spread (`hold_iqr`), the histogram disorder (`hold_entropy`), and
   the irregularity (`sample_entropy_hold`) using the fixed sample-entropy
   function.
5. Look at each key and decide which **hand** typed it (using the LEFT/RIGHT
   lists). Put its hold time in that hand's bucket.
6. For each hand, compute the average (`mean`) and spread (`std`) of its hold
   times, plus its relative bumpiness (`cv`).
7. Compute the **asymmetry**: how far apart the two hands' averages are, divided by
   their total — and the same for their spreads.
8. Find the long **pauses**: flight gaps longer than 0.5 seconds. Count them
   (`pause_count`), find what fraction of all gaps they are (`pause_ratio`), and
   their average length (`pause_mean`).
9. Pack the `filename` plus all 18 numbers into one labelled bag (a dictionary)
   and hand it back.

### `sample_entropy(x, m=2, r=0.2)`

1. If the list `x` is too short (fewer than `m + 2` values), return `0.0`.
2. Set the **tolerance** = `r` x (spread of `x`), i.e. how close two values must
   be to count as "matching." If the spread is 0 (all values identical), return
   `0.0`.
3. Count **B** = how many pairs of length-`m` runs (default length 2) match each
   other within the tolerance (never counting a run matching itself).
4. Count **A** = the same thing for length-`m+1` runs (default length 3).
5. If either count is 0, return `0.0` (not enough repeats to measure).
6. Otherwise return `-log(A / B)`. Because longer runs match less often, `A` is
   smaller than `B`; the more erratic the typing, the smaller `A/B` gets, so the
   final number comes out **higher**.
