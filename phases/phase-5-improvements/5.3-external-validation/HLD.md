# HLD — High-Level Design (External Validation)

The big-picture map of how the Tappy zero-shot test works. For the exact
functions, see `DLD.md`. For every term in plain English, see `learning.md`.

---

## The idea in one picture

We build **two comparable tables** — one from MIT desktop typing, one from Tappy
phone typing — using the *same* 11 shape-based measurements. Then we train only
on MIT and test cold on Tappy.

```
   MIT desktop data                         TAPPY phone data
   (already processed into                  (raw downloaded files:
    enhanced feature CSVs)                    User_*.txt + tab-separated taps)
          |                                          |
          |  build_mit_table()                       |  load_tappy_labels()
          |  (group by subject,                      |  load_tappy_user_data()
          |   average the 11 features)               |  (parse taps per user)
          v                                          v
   +---------------------+                   +---------------------+
   | MIT subject table   |                   | Tappy subject table |
   | 85 rows             |                   | 198 rows            |
   | 11 shape features   |  <-- SAME 11 -->  | 11 shape features   |
   | + label (PD/HC)     |     features      | + label (PD/HC)     |
   +---------------------+                   +---------------------+
          |                                          |
          |  (reference check)                       |  (reference check)
          |  within_cv_auc(mit) = 0.788              |  within_cv_auc(tappy) = 0.484
          |                                          |
          |                TRAIN on ALL 85 MIT       |
          +-----------------------+------------------+
                                  |
                                  v
                 +-------------------------------------+
                 | StandardScaler + LogisticRegression |   <- the model
                 | fit on 100% of MIT (no Tappy seen)  |
                 +-------------------------------------+
                                  |
                                  |  predict Tappy subjects ZERO-SHOT
                                  v
                 +-------------------------------------+
                 |  Zero-shot Tappy AUC = 0.606        |   <- THE MAIN RESULT
                 |  (review bar for "major" = 0.70)    |
                 +-------------------------------------+
```

---

## The pieces

| Piece | Function | What it does |
|---|---|---|
| Tappy labels | `load_tappy_labels()` | Reads `Parkinsons: True/False` from each `User_*.txt`. |
| Tappy taps | `load_tappy_user_data()` | Parses the tab-separated tap files into per-user hold / hand / flight lists. |
| Feature math | `compute_features()` + `sample_entropy()` | Turns raw tap lists into the 11 shape-based numbers. |
| Tappy table | `build_tappy_table()` | Joins labels + features into one row per qualifying subject. |
| MIT table | `build_mit_table()` | Averages the same 11 features per MIT subject from the enhanced CSVs. |
| Reference score | `within_cv_auc()` | 5-fold cross-validation AUC *inside* one dataset. |
| Main run | `__main__` block | Trains on all MIT, predicts Tappy, prints AUC + verdict. |

---

## The 11 shape-based ("scale-invariant") features

These are the *only* features used, because they describe the **shape** of the
typing rhythm, not its raw size in milliseconds — so they survive the jump from
desktop to phone (see `learning.md` for why):

```
cv_hold              cv_flight            hold_skew
hold_kurt            hold_entropy         sample_entropy_hold
hold_mean_asymmetry  hold_std_asymmetry   left_hold_cv
right_hold_cv        pause_ratio
```

---

## Why train on ALL of MIT (not a slice)?

For the *external* test we are not measuring MIT anymore — Tappy is the test set.
So we hand the model **every** MIT subject to learn from, giving it the best
possible chance, then judge it only on Tappy.

## Why report the two within-dataset AUCs too?

They tell us *where* a failure comes from:

- **Within-MIT = 0.788** — the 11 features *do* separate PD from healthy on
  desktop data. So the features themselves are not useless.
- **Within-Tappy = 0.484** — even a model *trained on Tappy itself* can barely
  tell the groups apart (0.5 = random). This is the key diagnostic: the failure
  is **not** just a desktop-vs-phone calibration mismatch. The signal the MIT
  model relies on **barely exists** in phone thumb-tapping. The Parkinson's
  typing signature is **modality-specific**.

---

## Headline

> Works **within** MIT desktop data (~0.85 AUC), but does **not** transfer
> zero-shot to mobile Tappy data (~0.61 AUC).
