# HLD — High-Level Design

**External Validation**
Modules: *planned* `scripts/external_validation_tappy.py`,
                   `scripts/base_features.py`
Status: 🔲 Not started

---

## The big picture

Prove the model transfers to a completely different device and cohort. The
"training universe" is MIT neuroQWERTY (physical keyboard, N = 85 subjects);
the "external universe" is Tappy (mobile touch, N ≈ 200+ subjects). We train
on all of MIT with the best pipeline from Module 5.1, then evaluate zero-shot
on Tappy.

Two smaller tracks run alongside as reproducibility hygiene:

- Extract the missing generator for the base feature CSVs.
- Move invalid scripts out of the main `scripts/` folder.

---

## The assembly line (ASCII diagram)

```
   ┌──────────────────────────────┐        ┌──────────────────────────┐
   │ MIT neuroQWERTY (v2 feats)   │        │ Tappy raw files          │
   │ 85 subjects, GroupKFold      │        │ ~200 subjects, mobile    │
   └──────────────────────────────┘        └──────────────────────────┘
                  │                                       │
                  ▼                                       ▼
   ┌──────────────────────────────┐        ┌──────────────────────────┐
   │  TRAIN best model            │        │  TAPPY loader            │
   │  (from Module 5.1)           │        │  keys / hold / press /   │
   │  on 100% MIT subjects        │        │  release + PD label      │
   │  + calibration               │        └──────────────────────────┘
   └──────────────────────────────┘                       │
                  │                                       ▼
                  │                          ┌──────────────────────────┐
                  │                          │  FEATURE parity          │
                  │                          │  (v2 features where      │
                  │                          │  possible, mask+impute   │
                  │                          │  the rest with MIT       │
                  │                          │  training medians)       │
                  │                          └──────────────────────────┘
                  │                                       │
                  └───────────────────┬───────────────────┘
                                      ▼
                        ┌────────────────────────┐
                        │  ZERO-SHOT PREDICT     │
                        │  subject-level agg.    │
                        └────────────────────────┘
                                      │
                                      ▼
                        ┌────────────────────────┐
                        │  metrics + AUC drop    │
                        │  vs MIT internal       │
                        └────────────────────────┘
                                      │
                                      ▼
              results/metrics/external_validation_tappy.csv


   ┌──────────────────────────────┐        ┌──────────────────────────┐
   │  base_features.py (new)      │        │  legacy scripts move     │
   │  → cs1_features.csv          │        │  build_master_dataset,   │
   │  → cs2_features.csv          │        │  run_80_20_split, etc.   │
   │  documents each feature      │        │  → scripts/legacy/ +     │
   │                              │        │  README explaining why   │
   └──────────────────────────────┘        └──────────────────────────┘
```

---

## The three big ideas on the line

### 1. Zero-shot, not fine-tuned
The whole point of external validation is that Tappy is untouched during
training. Anything else (transfer learning, domain adaptation, joint training)
is a valid follow-up but not "external validation."

### 2. Feature parity via masking + MIT-median imputation
Tappy anonymises key identity (only `hand ∈ {L, R}` is preserved), so
finger-level features (`same_hand_same_finger`) are unavailable on Tappy. The
right move is to compute what you can, mask what you cannot, and impute the
missing columns with the **MIT training median** — never Tappy's own median
(that would leak Tappy statistics into the "trained" pipeline). Report AUC
both with and without imputed features to see how much they were carrying.

### 3. Base-feature reproducibility
Today's `cs1_features.csv` / `cs2_features.csv` are checked into the repo but
have no generator. Someone re-running the project from scratch is stuck.
Producing `scripts/base_features.py` closes the loop and makes the whole
pipeline fully reproducible from raw data.

---

## Inputs and outputs

| | |
|---|---|
| **Input (MIT)** | `data/processed/cs1_features_v2.csv`, `cs2_features_v2.csv` from Module 5.2 |
| **Input (Tappy)** | `data/tappy(...)/archive (1)/Archived-Data/Tappy Data/*.txt` and user metadata files |
| **Output (features)** | `data/processed/tappy_features_v2.csv` |
| **Output (metrics)** | `results/metrics/external_validation_tappy.csv` |
| **Output (repro)** | `scripts/base_features.py`; regenerated `cs1_features.csv`, `cs2_features.csv` |
| **Output (hygiene)** | `scripts/legacy/` with the invalid scripts and a `README.md` |
| **Run with** | `python3 scripts/base_features.py`; `python3 scripts/external_validation_tappy.py` |
