# HLD — High-Level Design

**Domain Features v2**
Module: *planned* `scripts/domain_features_v2.py`
Status: 🔲 Not started

---

## The big picture

Take the raw keystroke CSVs (same source Phase 2 uses) and run **five extra
extractor passes** on top of the Phase-2 features. Each pass adds one category
of PD-specific signal that the current pipeline misses. Then merge everything
onto the existing enhanced CSVs so downstream evaluators can compare v1 vs v2
apples-to-apples.

---

## The assembly line (ASCII diagram)

```
        raw MIT keystrokes (CS1PD + CS2PD)
                        │
                        ▼
              ┌──────────────────────┐
              │  LOAD raw            │   keep backspaces this time!
              │  (modified nq loader) │   so error features can be computed
              └──────────────────────┘
                        │
      ┌─────────┬───────┼───────┬──────────┐
      ▼         ▼       ▼       ▼          ▼
 ┌────────┐┌────────┐┌───────┐┌────────┐ ┌─────────┐
 │TEMPORAL││DIGRAPH ││ERROR  ││ PAUSE  │ │NONLINEAR│
 │trends  ││/ hand  ││backspa││EXTENDED│ │DFA MSE  │
 │slopes  ││transit-││ce rate││bursts  │ │PermEn   │
 │DFA MSE ││ions    ││        ││         │ │Poincaré │
 └────────┘└────────┘└───────┘└────────┘ └─────────┘
      │         │        │       │           │
      └─────────┴────────┼───────┴───────────┘
                         ▼
              ┌────────────────────────┐
              │  MERGE onto existing   │
              │  enhanced CSVs         │
              └────────────────────────┘
                         │
                         ▼
              ┌────────────────────────┐
              │  BETWEEN-SESSION       │
              │  variability (per pID) │
              └────────────────────────┘
                         │
                         ▼
        data/processed/cs1_features_v2.csv
        data/processed/cs2_features_v2.csv
```

---

## The five feature-family passes

### 1. Within-session temporal trends
For each session, compute over the ordered hold-time and flight-time series:
- linear slope of the series vs its index
- first-third vs last-third mean and std ratios
- rolling-window CV (windows of 30, 60, 120 keys) → mean, std, slope of CV

**PD signal:** progressive slowing and rising variability within a session is
the phenotypic signature of bradykinesia.

### 2. Long-range dependence & complexity
- **DFA α** on hold and flight (long-range correlation exponent)
- **Multiscale SampEn** at scales 1–5 (complements the existing single-scale)
- **Permutation entropy** (order 3, delay 1) — robust to noise, cheap
- **Lag-1 autocorrelation** on hold and flight

**PD signal:** PD keystroke series show altered scaling exponents and reduced
multiscale complexity relative to healthy controls.

### 3. Digraph / hand-transition timing
Bucket every consecutive key pair by transition type and compute mean & CV of
press-to-press latency per bucket:
- `same_hand_same_finger` (highest bradykinesia sensitivity)
- `same_hand_diff_finger`
- `cross_hand`
- plus overall latency mean / CV

**Why buckets, not raw bigrams:** at N = 85 subjects, per-bigram features
overfit. Hand-transition buckets are the compact form.

### 4. Backspace / error features
Extract from the raw stream **before** `FLT_NO_BACK` filtering:
- `backspace_rate` = backspaces / total keys
- `mean_correction_latency` = time from erroneous key to backspace
- `mean_resume_latency` = time from backspace to next content key
- `backspace_burst_count` = runs of ≥ 2 consecutive backspaces

**PD signal:** documented elevated error rates and correction dynamics in PD
typing (Adams 2017, Iakovakis 2018).

### 5. Extended pause + burst structure
- Fractions of flight > 1 s, > 2 s, > 3 s (beyond the existing 0.5 s threshold)
- Typing bursts (segments between long pauses): count, mean length, duration,
  length CV.

### 6. Between-session variability (post-merge step)
For every subject with ≥ 2 sessions (CS1 has many), compute the std of key
features across their sessions and merge as a **subject-level attribute**
broadcast to each of their session rows. Single-session subjects get the cohort
median. Also add a boolean `has_repeat_session` flag.

---

## Inputs and outputs

| | |
|---|---|
| **Input** | Raw MIT keystrokes in `data/neuroQWERTY(...)/MIT-CS1PD/…` and `MIT-CS2PD/…` plus the existing Phase-2 enhanced CSVs |
| **Output** | `data/processed/cs1_features_v2.csv`, `cs2_features_v2.csv` — Phase-2 columns **+** ~20–25 new columns |
| **Run with** | `python3 scripts/domain_features_v2.py` (planned) |
