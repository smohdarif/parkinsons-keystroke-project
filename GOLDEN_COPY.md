# How We Improved the Parkinson's Typing Detector — From 70% to ~85%

**A step-by-step guide for Yusuf.**
This is the "golden copy": start here to understand what the project does, what
we changed, which file does what, and *why* each change worked.

---

## 1. What the project does (the big idea)

Parkinson's disease slowly damages the part of the brain that controls smooth,
fine movement. Long before it's obvious, it changes tiny things — like the
**rhythm of someone's typing**. We don't care *what* a person types, only the
*timing*: how long each key is held down and the gaps between keys.

The goal: feed a computer these timing patterns and have it decide **"Parkinson's"
or "healthy."**

We measure success with **AUC** — a score from 0.50 (pure guessing) to 1.00
(perfect). Think of it as a report-card grade for the model.

> **Where we started:** ~70% accuracy, **AUC ≈ 0.74**.
> **Where we ended:** **AUC ≈ 0.85** — an honest, carefully-measured result that
> matches published university research on the same data.

---

## 2. The pipeline in four steps (and the main file for each)

Data flows through four stages. Each stage has one main file.

```
 Raw typing files
      │   ①  read & clean
      ▼
 nqDataLoader.py  /  unified_data_loader.py
      │   ②  turn timing into "features" (numbers)
      ▼
 scripts/enhanced_features.py
      │   ③  train models & score them honestly
      ▼
 scripts/run_baselines.py
      │   ④  prove the result is real
      ▼
 scripts/synthetic_data.py  +  scripts/diagnostic_audit.py
```

### Step ① — Read and clean the typing data
**Main file:** `data/neuroQWERTY(...)/nqDataLoader.py` (used via
`scripts/unified_data_loader.py`)

Each raw file lists every keystroke: which key, how long it was held, when it was
pressed and released. This step throws away junk (impossible 5-second holds,
mouse clicks, Shift/Ctrl) and gives clean lists of numbers.

*Plain terms:* **hold time** = how long a key is down. **flight time** = the gap
before the next key.

### Step ② — Turn typing into features
**Main file:** `scripts/enhanced_features.py`

A model can't learn from raw keystrokes — it needs **features** (summary numbers).
This file computes them. The most important one we added:

- **Left-vs-right-hand asymmetry** (`hold_mean_asymmetry`). Parkinson's usually
  starts on **one side of the body**, so one hand's timing drifts away from the
  other. A healthy person types symmetrically; a patient often doesn't. This one
  idea is the heart of why the model works.

Other useful features: variability of hold times, "sample entropy" (how erratic
the rhythm is), and pauses/hesitations.

### Step ③ — Train the models and score them honestly
**Main file:** `scripts/run_baselines.py`

This trains three models and measures them. Three things here matter a lot (see
§4 for why):
- **Feature scaling** (`StandardScaler`) — puts every feature on the same size.
- **Split by patient** (`GroupKFold`) — the same person is never in both the
  study set and the test set, so the model can't cheat by memorising people.
- **Judge per person** — one prediction per patient, not per typing test.

### Step ④ — Prove the result is real
**Main files:** `scripts/synthetic_data.py`, `scripts/diagnostic_audit.py`

We built fake data where we *know* the answer, and confirmed the model scores
~0.50 (random) when there's no real signal, and climbs when there is. This proves
the model isn't cheating or hallucinating. `diagnostic_audit.py` checks the data
for hidden problems.

---

## 3. The improvement story, step by step

We started with the simplest, plainest setup and fixed one thing at a time. Each
fix and what it did to the score (measured on the best model, Logistic
Regression):

| Step | What we changed | AUC | Why it helped |
|---|---|---|---|
| Start | Plain model, raw features | **0.60–0.74** | Baseline. |
| 1 | **Scaled the features** | **0.75** | The model was being fooled by features that were simply bigger numbers. Scaling makes it judge them fairly. |
| 2 | **Added better features** (hand asymmetry, entropy, pauses) | **0.81** | Gave the model the *right clues* — signals that actually reflect Parkinson's. |
| 3 | **Judged per person, not per typing test** | **~0.85** | More realistic and more stable. A doctor cares about the person, not one test. |

So the jump from ~70% to ~85% came from **better features + smarter, honest
evaluation** — not from a fancier model.

---

## 4. Which model won, and why it performed well

We tested three models:

| Model | What it is | Score (AUC) |
|---|---|---|
| **Logistic Regression** | The simplest — a weighted straight-line boundary. | **~0.85 (winner)** |
| Random Forest | Hundreds of decision trees that vote. | ~0.81 |
| XGBoost | Trees built in sequence, each fixing the last. | ~0.81 |

**Why the simplest model won — and this is the key lesson:**

- **The dataset is small (about 85 people).** Complex models (Random Forest,
  XGBoost) are powerful but need *lots* of examples. With few people they start
  **memorising** the training data instead of learning the real pattern — this is
  called **overfitting**. The simple model can't memorise, so it generalises
  better.
- **The features already do the hard work.** Because Step ② built strong,
  meaningful features (especially hand asymmetry), the model only has to draw a
  fairly simple line between the groups. It doesn't need a complicated model.
- **The biology lines up with the features.** Parkinson's makes movement
  *slower*, *more variable*, and *one-sided*. Our best features measure exactly
  those things — hand asymmetry, variability, and pauses — which is why the model
  has real, explainable signal rather than luck.

**The takeaway for any small medical-AI project:** spend your effort on good
features and honest testing, not on bigger models.

---

## 5. How to run it yourself

From the project's main folder, in order:

```bash
python3 scripts/enhanced_features.py   # Step ②: build the features
python3 scripts/run_baselines.py       # Step ③: train + score the models
python3 scripts/synthetic_data.py      # Step ④: sanity-check the behaviour
```

(You need `xgboost` installed: `pip install xgboost`.)

---

## 6. What Yusuf can honestly say about this project

> "I built a model that detects Parkinson's from typing rhythm. Starting from a
> 70% baseline, I improved it to **AUC ≈ 0.85** by engineering better features —
> especially left-vs-right-hand asymmetry — and by testing it honestly (splitting
> by patient so it can't cheat). That matches published university research on
> this dataset. I also tested its limits and documented where it doesn't work."

That last sentence matters: a project that **states its limits** is far more
credible than one that claims a suspiciously perfect score.

---

## 7. Want to go deeper?

Every stage is documented in plain language under `phases/` (one folder per
step, each with a design doc, a "learning" explainer, and tests). We also did an
expert-guided round of extra testing — measuring the result's confidence range
and checking whether it transfers to other datasets — written up in
`phases/phase-5-improvements/`. You don't need it to understand the project; it's
there for when you want the advanced story.

**Files to know:**

| File | What it's for |
|---|---|
| `scripts/enhanced_features.py` | Builds the features (Step ②) |
| `scripts/run_baselines.py` | Trains and scores the models (Step ③) |
| `scripts/synthetic_data.py` | Sanity-checks model behaviour (Step ④) |
| `scripts/diagnostic_audit.py` | Checks the data for hidden problems |
| `phases/` | Plain-language docs for every step |
