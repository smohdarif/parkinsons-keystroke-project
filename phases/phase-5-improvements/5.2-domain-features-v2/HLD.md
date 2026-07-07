# HLD — Domain Features v2

**High-Level Design**
Module: `5.2-domain-features-v2` · Code: `scripts/phase5_experiments.py`

---

## The big picture

A **High-Level Design** is the map, not the street directions: it shows the main
pieces and how data flows between them, without the line-by-line detail (that
lives in `DLD.md`).

The job of this module is simple to describe: take the raw typing recordings,
squeeze 15 new numbers out of each one, glue those numbers onto the feature table
we already had, and then run a fair contest — model *with* the new numbers versus
model *without* them — to see which wins.

---

## Data flow

```
                 ┌───────────────────────────────────────────────┐
                 │  RAW keystroke files (one CSV per session)     │
                 │  data/neuroQWERTY.../MIT-CS1PD, MIT-CS2PD      │
                 │  columns: key, hold-time, ..., press-time      │
                 └───────────────────────────────────────────────┘
                        │                              │
        (keeps backspaces)                    (normal filtered read
         _raw_rows()                           via nqDataLoader)
                        │                              │
                        ▼                              ▼
       ┌──────────────────────────┐      ┌──────────────────────────────┐
       │ backspace_features()      │      │ temporal_nonlinear_features() │
       │  4 error-correction nums  │      │  11 trend/rhythm/pause nums   │
       │  • backspace_rate         │      │  • hold_slope, third ratios   │
       │  • correction/resume lat. │      │  • perm_entropy, rmssd, SD1/2 │
       │  • burst count            │      │  • pause fractions 1/2/3 s    │
       └──────────────────────────┘      └──────────────────────────────┘
                        │                              │
                        └──────────────┬───────────────┘
                                       ▼
                         ┌──────────────────────────┐
                         │      extract_v2()         │
                         │  15 v2 features for ONE   │
                         │  session (one file)       │
                         └──────────────────────────┘
                                       │
                                       ▼
                         ┌──────────────────────────┐
                         │     build_v2_tables()     │
                         │  loop over all files,     │
                         │  MERGE onto the existing  │
                         │  ENHANCED feature CSVs    │
                         │  (by filename)            │
                         └──────────────────────────┘
                                       │
                                       ▼
                         ┌──────────────────────────┐
                         │  aggregate to ONE row     │
                         │  per SUBJECT (mean)       │
                         │  → 85 subjects            │
                         └──────────────────────────┘
                                       │
                                       ▼
          ┌───────────────────────────────────────────────────────┐
          │            PER-GROUP ABLATION (the fair contest)        │
          │  15-seed repeated grouped cross-validation, plain LR    │
          │                                                         │
          │   baseline (enhanced only) ............ 0.854           │
          │   + backspace group ................... 0.842  🔻       │
          │   + temporal-trend group .............. 0.830  🔻       │
          │   + nonlinear group ................... 0.847  🔻       │
          │   + ALL v2 features ................... 0.797  🔻🔻      │
          └───────────────────────────────────────────────────────┘
                                       │
                                       ▼
                    VERDICT: reject v2 features at N = 85
```

---

## Why the design looks like this

- **Two separate readers.** The normal data loader *deletes* backspaces before you
  ever see them (a filter called `FLT_NO_BACK`). Backspaces are exactly what the
  error-correction features need, so `backspace_features()` re-reads the raw file
  with its own parser that *keeps* them. Everything else uses the normal filtered
  read.
- **Merge, never overwrite.** We attach the new columns onto the existing enhanced
  table instead of building a fresh one, so the "before" and "after" tables differ
  by *exactly* the 15 new columns — nothing else. That is what makes the contest
  fair.
- **Aggregate to one row per person.** We test at the *subject* level (85 people),
  not the *session* level, because the medical question is "does this person have
  PD?", and because testing per-session would let the same person leak into both
  the study material and the exam (cheating).
- **Add one group at a time.** Testing each feature family on its own (an
  *ablation*) tells us *which* idea helped or hurt, instead of just "the bundle."

---

## Interfaces to the rest of the project

- **Reads:** raw CSVs under `data/neuroQWERTY(...)`; the enhanced tables
  `data/processed/cs1_enhanced_features.csv` and `cs2_enhanced_features.csv`
  (produced by Phase 2.1).
- **Reuses:** the evaluation machinery from Phase 5.1 (repeated grouped CV,
  bootstrap CI) that lives in the same `scripts/phase5_experiments.py`.
- **Writes:** nothing to the production pipeline. The verdict was negative, so the
  only output is knowledge (printed to the console and recorded in these docs).
