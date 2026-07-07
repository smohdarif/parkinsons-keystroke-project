# DLD — Detailed-Level Design

**Detailed-Level Design** = the close-up, function-by-function explanation. This
is where we zoom in from the big map (HLD) to the actual gears.

Source file: `scripts/synthetic_data.py`

---

## The `FEATURE_BASELINES` dictionary

A **dictionary** in Python is a lookup table of `name -> value` pairs (like a
phone book: name -> number). Here, each entry is:

```
"feature_name": (healthy_mean, healthy_std)
```

The six features and their healthy baselines:

| Feature | healthy mean | healthy std | Plain-English meaning |
|---------|-------------|-------------|-----------------------|
| `mean_hold` | 0.12 | 0.03 | Average time a key is held down. |
| `cv_hold` | 0.35 | 0.10 | How *inconsistent* the hold times are (higher = more jittery). |
| `hold_mean_asymmetry` | 0.03 | 0.02 | Difference between the left and right hands. |
| `sample_entropy_hold` | 1.20 | 0.40 | How unpredictable / irregular the rhythm is. |
| `pause_ratio` | 0.05 | 0.03 | Fraction of time spent pausing between keys. |
| `mean_flight_time` | 0.25 | 0.08 | Average time *between* letting go of one key and pressing the next. |

- **mean** = the typical value (the middle of the pack).
- **std** (standard deviation) = how spread out the values normally are. A small
  std means everyone is clustered near the mean; a big std means they're spread
  wide. Think of it as the "normal wobble."

**How Parkinson's changes these numbers:** for a Parkinson's subject, we shift
the mean **UP** by `effect_size * std`. So `effect_size = 1.0` moves the
Parkinson's average one whole "normal wobble" above the healthy average. All six
features move up because Parkinson's typing tends to show *more* variability,
*more* asymmetry, *more* entropy, and *more* pauses.

**Two layers of randomness per person:**
1. A **stable personal offset** — each subject gets a fixed quirk drawn once
   (`std * 0.3`), applied to *all* their sessions. (Like how one person always
   types a bit slower than another — their personal baseline.)
2. **Per-session jitter** — fresh random wobble added to *each* session
   (`std * noise`). (Like how even the same person types slightly differently
   Monday vs Tuesday.)

This two-layer trick is what makes GroupKFold matter: because a person's offset
repeats across their sessions, the model could "cheat" by memorising the person —
so we must keep all their sessions on the same side of the split.

---

## Function: `generate(n_subjects, sessions_per_subject, effect_size, noise, pd_fraction, seed)`

Builds the synthetic table of people.

| Parameter | Default | What it does |
|-----------|---------|-------------|
| `n_subjects` | 80 | How many made-up people to create. |
| `sessions_per_subject` | 2 | How many typing sessions each person contributes. |
| `effect_size` | 0.8 | How many "normal wobbles" (stds) Parkinson's shifts each feature. `0.0` = groups identical (no signal). |
| `noise` | 1.0 | Multiplier on the per-session random spread. Higher = messier. |
| `pd_fraction` | 0.5 | Fraction of subjects who have Parkinson's. |
| `seed` | 42 | Starting number for the random generator, so results repeat exactly. |

**Returns:** a pandas **DataFrame** (a spreadsheet-like table) with columns
`subject_id`, `label` (1 = Parkinson's, 0 = healthy), and the six features. With
defaults this is **160 rows** (80 subjects × 2 sessions).

---

## Function: `evaluate(df)`

Scores a synthetic table exactly like the real pipeline (`run_baselines.py`).

- Pulls out the feature columns (everything except `subject_id` and `label`).
- Uses **GroupKFold** with up to 5 folds, grouped by `subject_id`, so no person
  appears in both the training and testing halves.
- For each fold, builds a Pipeline: `StandardScaler` -> `LogisticRegression`
  (with `class_weight="balanced"` so rare patients still count).
- Collects **out-of-fold predictions** (each person is scored only by a model
  that never saw them), then returns a single **AUC**.

**Returns:** one number between 0.5 (guessing) and 1.0 (perfect).

---

## Function: `run_behaviour_suite()`

Runs the four experiments and prints a report. No inputs, no return — it just
prints. See the exact recipe and the real measured numbers below.

---

## Pseudo Logic

### `generate()` — step by step

1. Create a random-number generator seeded with `seed` (so it's repeatable).
2. Make an empty list `rows` to collect table rows.
3. For each subject number from 0 up to `n_subjects`:
   1. Flip a weighted coin: mark this subject as Parkinson's with probability
      `pd_fraction`, otherwise healthy.
   2. Draw this subject's **personal offset** for each feature — a small fixed
      quirk (spread `std * 0.3`) that will apply to all their sessions.
   3. For each of `sessions_per_subject` sessions:
      1. Start a row with the subject's ID and label.
      2. For each of the six features:
         - If Parkinson's, compute a `shift` of `effect_size * std`; else `0`.
         - Value = healthy mean + shift + personal offset + fresh random jitter
           (spread `std * noise`).
         - Clamp the value to be at least 0 (times can't be negative).
      3. Add the finished row to `rows`.
4. Turn `rows` into a DataFrame and return it.

### Experiment 1 — Sanity (no real difference)

1. Set `effect_size = 0.0` (healthy and Parkinson's are *identical*).
2. Generate + evaluate five times with five different seeds.
3. Average the five AUCs.
4. **Expect ~0.5.** Measured mean = **0.469**. This proves the pipeline is not
   leaking or inventing signal — with nothing to find, it correctly finds
   (almost) nothing.

### Experiment 2 — Signal grows

1. Fix everything except `effect_size`.
2. Sweep `effect_size` through `[0.0, 0.25, 0.5, 1.0, 1.5, 2.0]`.
3. Evaluate at each and print the AUC.
4. **Expect AUC to climb.** Measured:

   | effect_size | AUC |
   |-------------|-----|
   | 0.00 | 0.444 |
   | 0.25 | 0.538 |
   | 0.50 | 0.690 |
   | 1.00 | 0.902 |
   | 1.50 | 0.983 |
   | 2.00 | 0.999 |

### Experiment 3 — Noise rises (effect fixed at 1.0)

1. Fix `effect_size = 1.0`.
2. Sweep `noise` through `[0.5, 1.0, 2.0, 4.0]`.
3. Evaluate at each and print the AUC.
4. **Expect AUC to fall gracefully.** Measured:

   | noise | AUC |
   |-------|-----|
   | 0.5 | 0.996 |
   | 1.0 | 0.902 |
   | 2.0 | 0.716 |
   | 4.0 | 0.597 |

### Experiment 4 — Imbalance (effect fixed at 1.0)

1. Fix `effect_size = 1.0`.
2. Sweep `pd_fraction` through `[0.5, 0.3, 0.15]` (patients get rarer).
3. Evaluate at each and print the AUC.
4. **Expect it to still detect rare patients.** Measured:

   | pd_fraction | AUC |
   |-------------|-----|
   | 0.50 | 0.902 |
   | 0.30 | 0.900 |
   | 0.15 | 0.907 |

**Overall interpretation:** the model behaves correctly in every case — silent
when there's nothing to find, sharper as the signal grows, weaker (but not
broken) under noise, and steady even when patients are rare. This is strong
evidence that the real-data results are trustworthy.
