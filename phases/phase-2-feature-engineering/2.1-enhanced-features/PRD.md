# PRD — Product Requirements Document

**Module:** Enhanced Feature Engineering (`scripts/enhanced_features.py`)
**Phase:** 2 — Feature Engineering
**Sub-part:** 2.1 — Enhanced Features

---

## What is this document?

A **PRD (Product Requirements Document)** is the "wish list + rulebook" you write
*before* building something. It says what problem you're solving, what the thing
must do, and how you'll know when you're finished. Think of it like the
instructions on the side of a LEGO box: what you're building and what "done"
looks like.

---

## 1. The Problem (in plain English)

Earlier in the project we turned raw typing recordings into a table of
**features** — a *feature* is just one measurable number that describes how a
person types (for example, "how long they held each key down"). A machine
learning model reads those numbers and tries to guess whether the typing came
from someone with Parkinson's disease or a healthy person.

The trouble was that the old feature table was **weak**:

- It was mostly plain averages and spreads (how big / how bumpy the numbers
  were). Useful, but not very revealing.
- **Two of the "advanced" features were secretly broken:**
  1. A feature called `sample_entropy` was supposed to measure how *irregular*
     someone's typing rhythm is. Instead, it accidentally returned the **standard
     deviation** (just a measure of spread). So it carried no real information —
     like a thermometer that always shows the room temperature no matter what you
     point it at.
  2. In another file (`advanced_feature_pipeline.py`) a function called
     `extract_features()` did all the work of computing features and then **forgot
     to hand them back** (a missing `return` line). So all that work was thrown
     away — like cooking a meal and then leaving it in the kitchen instead of
     serving it.
- The single **most powerful clue** known for this kind of data — the difference
  between the **left hand** and the **right hand** — was **not being computed at
  all.** (Parkinson's usually starts on one side of the body, so one hand's
  timing drifts away from the other.)

---

## 2. Requirements (numbered, what the module MUST do)

- **R1 — Fix sample entropy.** Replace the broken version with a *real* sample
  entropy that actually measures how irregular the typing rhythm is.
- **R2 — Add left/right-hand features.** Compute separate typing stats for the
  left hand and the right hand, and a single "asymmetry" number that says how
  lop-sided the two hands are.
- **R3 — Add richer descriptive features.** Add coefficient of variation (relative
  bumpiness), distribution shape (skew and kurtosis), spread of the middle values
  (IQR), histogram entropy, and pause statistics (long hesitations).
- **R4 — Keep every existing good feature.** Do **not** throw away the old table.
  *Merge* the 18 new features onto it so we end up with old + new together.
- **R5 — Fix the missing `return` bug** in `advanced_feature_pipeline.py` so its
  features are actually handed back.

---

## 3. In Scope

- Reading the RAW keystroke recordings and computing 18 new features.
- Fixing the two bugs described above.
- Merging the new features onto the existing per-file feature tables.
- Producing two enhanced output tables (one per dataset).

## 4. Out of Scope

- Training or tuning the machine learning model (that is a later phase).
- Collecting new keystroke data.
- A **backspace-rate** feature (nice idea, but needs the raw files re-parsed
  before they are cleaned — planned for later).
- Per-key **digraph** timing (how fast specific letter *pairs* are typed) — a
  future enhancement.

---

## 5. Definition of Done

We are finished when running one command produces **two** enhanced feature
tables that contain the old features **plus** all **18** new features **plus** the
correct label (Parkinson's = 1, healthy = 0) on every row:

| Output file | Rows | Columns |
|---|---|---|
| `cs1_enhanced_features.csv` | 62 | 38 |
| `cs2_enhanced_features.csv` | 54 | 38 |

And both bugs (the fake sample entropy, and the missing `return`) are fixed and
verified.
