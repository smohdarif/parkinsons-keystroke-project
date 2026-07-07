# DLD — Detailed-Level Design (External Validation)

The zoomed-in blueprint for `scripts/tappy_external_validation.py`: every
function, its inputs and outputs, and *why* the tricky choices were made. New to
the concepts? Read `learning.md` first.

---

## Constants

| Name | Value | Meaning |
|---|---|---|
| `TAPPY_ROOT` | `data/tappy(raw downloaded data from kaggle)/archive (1)` | Base folder of the downloaded Tappy dataset. |
| `DATA_DIR` | `<TAPPY_ROOT>/Archived-Data/Tappy Data` | The tap-timing files (~622 files). |
| `USER_DIR` | `<TAPPY_ROOT>/Archived-users/Archived users` | The per-user label files (~227 files). |
| `TRANSFER_FEATURES` | list of 11 names | The only features used — all shape-based (see below). |
| `MIN_KEYS` | `50` | A Tappy user needs at least 50 valid taps to get a feature vector. |

---

## The 11 transfer features (and why *only* these 11)

```
cv_hold, cv_flight, hold_skew, hold_kurt, hold_entropy, sample_entropy_hold,
hold_mean_asymmetry, hold_std_asymmetry, left_hold_cv, right_hold_cv, pause_ratio
```

**Why only these 11 and not all 34 the project has?** Because the two datasets
were typed on totally different hardware. A desktop key-press and a phone
thumb-tap have completely different *absolute* durations (measured in
milliseconds). Any feature that depends on the raw size of a number — e.g. "mean
hold time = 95 ms" — is meaningless to compare across a keyboard and a
touchscreen.

These 11 are all **scale-invariant** ("shape") features: ratios, lopsidedness,
and jitter/irregularity measures. They describe the *shape* of the typing rhythm,
not how big the numbers are, so they can (in principle) be compared across
devices. Full explanation with an analogy in `learning.md`.

---

## Functions

### `sample_entropy(x, m=2, r=0.2, cap=500) -> float`

Measures how **irregular / unpredictable** a sequence is. A perfectly regular
metronome scores near 0; a chaotic, jittery series scores high.

- **Input:** `x` — a list/array of numbers (here, hold times).
- **Output:** a single float (0.0 for constant or too-short input).
- **How:** counts how often short windows of the series repeat within a tolerance
  `tol = r * std(x)`, at window length `m` and `m+1`, and returns
  `-log(matches_at_m+1 / matches_at_m)`.

**Why the `cap=500`?** Sample entropy is an **O(n²)** algorithm — its work grows
with the *square* of the number of points. Double the points, quadruple the time.
Some Tappy users have **more than 100,000 taps**; running it on all of them would
take effectively forever. So if a series is longer than 500 points, we evenly
**subsample** it down to 500 first (`np.linspace(...)` picks evenly spaced
points). 500 is plenty to estimate irregularity, keeps every user fast, and keeps
the number comparable to MIT's much shorter series.

### `_cv(a) -> float`

Coefficient of variation = `std(a) / mean(a)`. A pure "how spread out relative to
its own size" number (returns 0.0 for empty input or zero mean).

### `compute_features(hold, hand, flight) -> dict`

The heart of the module — turns one subject's raw taps into the 11 features.

- **Inputs:**
  - `hold` — array of hold times **in seconds** (how long each key was held).
  - `hand` — array of `'L'` / `'R'` characters (which hand pressed the key).
  - `flight` — array of flight/latency times **in seconds** (gap between keys).
- **Output:** a dict with the 11 feature names → values.
- **What it computes:**
  - `cv_hold`, `cv_flight` — spread-relative-to-mean of holds and flights.
  - `hold_skew`, `hold_kurt` — the lopsidedness and "peakedness" of the hold-time
    distribution (shape descriptors).
  - `hold_entropy` — histogram entropy of hold times (how spread across bins).
  - `sample_entropy_hold` — irregularity of the hold-time series (see above).
  - `hold_mean_asymmetry` = `|mean_left − mean_right| / (mean_left + mean_right)`
    — how **lopsided** the two hands are on average. Always between 0 and 1
    (0 = perfectly even hands, 1 = maximally lopsided).
  - `hold_std_asymmetry` — same idea for the *spread* of each hand.
  - `left_hold_cv`, `right_hold_cv` — per-hand coefficient of variation.
  - `pause_ratio` — fraction of gaps longer than 0.5 s (how often the typist
    pauses).

### `load_tappy_labels() -> dict`

- Globs `USER_*.txt` in `USER_DIR`.
- For each file, the user key is the filename between `User_` and `.txt`.
- Reads line by line; finds the line starting with `Parkinsons:` and takes
  `True` → `1`, `False` → `0`.
- **Output:** `{user_key: 0/1}` for every user that has a valid Parkinsons line.

### `load_tappy_user_data() -> dict`

Parses the tab-separated tap files. Each data line has **8 columns**:

```
UserKey | Date | Time | Hand(L/R/S) | HoldTime(ms) | Direction | Latency(ms) | Flight(ms)
```

- Splits each line on tabs; skips lines with fewer than 8 fields.
- Reads column 0 (`UserKey`), column 3 (`Hand`), column 4 (`HoldTime`, ms → s),
  column 6 (`Latency`, ms → s, used as the flight analogue).
- **Sanity filters** (drop obviously bad rows): hold must be `0 < hold < 5`
  seconds, latency must be `0 ≤ latency < 10` seconds, hand must be `L`/`R`/`S`.
- **Output:** `{user_key: {"hold": [...], "hand": [...], "flight": [...]}}`.

### `build_tappy_table() -> DataFrame`

- Gets labels + raw tap data.
- Keeps a user only if it **has a label** and has **≥ 50 taps** (`MIN_KEYS`).
- Runs `compute_features` per kept user; attaches `subject_id`, `label`,
  `n_keys`.
- **Output:** one row per qualifying Tappy subject. Result: **198 subjects
  (148 PD, 50 healthy)** — note the heavy imbalance (about 75% PD).

### `build_mit_table() -> DataFrame`

- Reads the two MIT enhanced-feature CSVs
  (`data/processed/cs1_enhanced_features.csv`, `cs2_enhanced_features.csv`).
- Groups by subject (`pID`), **averages** the 11 transfer features per subject,
  keeps the subject's label.
- **Output:** one row per MIT subject. Result: **85 subjects (42 PD, 43
  healthy)**.

### `within_cv_auc(df) -> float`

The reference "how well does this dataset separate on its own" score.

- 5-fold **StratifiedKFold** (keeps the PD/healthy ratio in each fold).
- Each fold: `StandardScaler` + `LogisticRegression(class_weight="balanced")`.
- Collects out-of-fold predicted probabilities and returns the AUC.
- Results: within-MIT = **0.788**, within-Tappy = **0.484**.

---

## Pseudo Logic

Plain-English, numbered steps of the whole run (the `__main__` block):

1. **Build the MIT table.** Read both MIT enhanced CSVs, group rows by subject,
   average the 11 shape features per subject, keep each subject's PD/healthy
   label. → 85 subjects.
2. **Build the Tappy table.**
   a. Read every `User_*.txt` and record each user's `Parkinsons: True/False`.
   b. Read every tap file; for each user collect hold time, hand, and latency,
      throwing away obviously broken rows.
   c. For each user that has a label **and** at least 50 taps, compute the 11
      shape features. → 198 subjects (148 PD, 50 healthy).
3. **Reference check 1 — within MIT.** Run 5-fold cross-validation *inside* MIT
   using only the 11 features. → AUC 0.788 (the features do carry signal on
   desktop data).
4. **Reference check 2 — within Tappy.** Same, *inside* Tappy. → AUC 0.484
   (≈ random — even a Tappy-trained model can barely separate the groups; the
   signal is nearly absent on phones).
5. **Train the real model.** Fit `StandardScaler + LogisticRegression` on **all
   85 MIT subjects** (100% of MIT). The model never sees any Tappy data.
6. **Predict Tappy zero-shot.** Feed all 198 Tappy subjects to the MIT-trained
   model and get a PD probability for each.
7. **Score it.** Compute the AUC of those predictions against the real Tappy
   labels. → **0.606**.
8. **Print the verdict.** Compare to the review's bar: > 0.70 = "major result",
   > 0.60 = "weak transfer, domain gap dominates", else "does NOT transfer".
   Our 0.606 lands in the **weak-transfer** zone — honestly reported as: the
   model does **not** meaningfully transfer to mobile data.

---

## Key design decisions, summarised

| Decision | Why |
|---|---|
| Only 11 scale-invariant features | Desktop ms ≠ phone ms; only *shape* is comparable across devices. |
| `sample_entropy` capped to 500 points | It is O(n²); some users have >100k taps — would be impossibly slow. |
| `MIN_KEYS = 50` | A handful of taps is too few to estimate stable shape features. |
| Train on 100% of MIT | Tappy is the test set; give the model all the training data it can get. |
| `class_weight="balanced"` | Tappy is ~75% PD; without balancing the model could lazily favour PD. |
| Report both within-dataset AUCs | Pinpoints *where* transfer fails (features vs modality gap). |
