# CLAUDE.md — AI-Agent Onboarding (External Validation)

Quick orientation for an AI agent (or any new contributor) picking up this module.

## Purpose

Test whether the MIT-trained Parkinson's model **transfers** to a completely
separate dataset it has never seen: **Tappy** (Adams 2017), where 200+ people
typed on their **phones** and **self-reported** their Parkinson's status. This is
**external validation** — the gold-standard test — and it is done **zero-shot**
(train on MIT, predict Tappy cold, no fine-tuning).

**Outcome is a finding, not a win:** the model does **not** transfer. Zero-shot
AUC = **0.606** (below the review's 0.70 bar). Reported honestly as a limitation —
that is what makes the project credible. See `TRACKER.md` and `learning.md`.

## Key file

- `scripts/tappy_external_validation.py` — the whole module. Contains:
  - `TRANSFER_FEATURES` — the 11 scale-invariant ("shape") features (only these
    can be compared across desktop vs phone).
  - `sample_entropy()` / `_cv()` — feature math (`sample_entropy` is O(n²), capped
    to 500 points because some users have >100k taps).
  - `compute_features(hold, hand, flight)` — raw taps → the 11 features.
  - `load_tappy_labels()` / `load_tappy_user_data()` — parse the Tappy files.
  - `build_tappy_table()` / `build_mit_table()` — per-subject feature tables.
  - `within_cv_auc()` — reference 5-fold AUC inside one dataset.
  - `__main__` — trains on all MIT, predicts Tappy, prints AUC + verdict.

## How to run

From the **project root**:

```bash
python3 scripts/tappy_external_validation.py
```

**SLOW:** it parses ~849 Tappy files (622 tap files + 227 user files) and takes
roughly **40 seconds**. It prints subject counts, the two within-dataset
reference AUCs, and the headline zero-shot AUC.

## Fast standalone test

From the project root (does **not** parse the 849 files — runs in a blink):

```bash
python3 phases/phase-5-improvements/5.3-external-validation/test-scripts/test_tappy.py
```

Plain-assert script (no pytest). Checks: 11 transfer features;
`compute_features` on tiny synthetic arrays returns finite values with
`hold_mean_asymmetry` in [0,1]; `sample_entropy` of an irregular series > that of
a constant series (which is 0.0). Prints PASS/FAIL.

## Data locations

Everything lives under `data/tappy(raw downloaded data from kaggle)/archive (1)/`:

- `Archived-Data/Tappy Data/` — the tab-separated tap files (~622).
  Columns: `UserKey, Date, Time, Hand(L/R/S), HoldTime(ms), Direction,
  Latency(ms), Flight(ms)`.
- `Archived-users/Archived users/` — the `User_*.txt` label files (~227).
  Contains the `Parkinsons: True/False` line.

MIT features come from `data/processed/cs1_enhanced_features.csv` and
`cs2_enhanced_features.csv` (built in Phase 2).

## Real measured numbers (from the actual run)

- MIT: **85** subjects (42 PD, 43 healthy).
- Tappy (≥50 taps + label): **198** subjects (148 PD, 50 healthy — imbalanced).
- Within-MIT 5-fold AUC: **0.788** (features carry signal on desktop).
- Within-Tappy 5-fold AUC: **0.484** (≈ random — signal barely exists on phone).
- **Zero-shot MIT→Tappy AUC: 0.606** — the main result; weak; does not transfer.

## Gotchas

- Requires `numpy`, `pandas`, `scipy`, `scikit-learn`.
- Only the **11 scale-invariant features** may be used — never absolute-timing
  features, because desktop ms and phone ms are not comparable.
- Do **not** train on any Tappy data — that would destroy the "external" test.
- The within-Tappy 0.484 is the key diagnostic: the failure is a **modality gap**,
  not a calibration issue.
- Context: Adams 2017 got high accuracy on Tappy using **Tappy-native** digraph
  features — mobile keystroke dynamics work, just not with transferred desktop
  features.

## Docs in this folder

`PRD.md` (why), `HLD.md` (big-picture design + ASCII diagram), `DLD.md`
(function-level detail + Pseudo Logic), `learning.md` (concepts explained),
`test-cases.md` (checks), `TRACKER.md` (status + the finding).
