# PRD — External Validation (Tappy zero-shot test)

**Product Requirements Document**
Module: `scripts/tappy_external_validation.py`
Status: ✅ Done — with an honest **finding** (see TRACKER.md)

---

## What is this, in one sentence?

Take the model that learned to spot Parkinson's from **desktop-keyboard** typing
(the MIT data) and see whether it *still works* on a completely different dataset
of **phone** typing (Tappy) that it has never seen before.

---

## The problem (why we need this)

So far, the whole project has been trained and tested on **one** dataset: the MIT
neuroQWERTY data. We measured it honestly — we never let the model peek at the
answers — and it scored about **0.85 AUC** (AUC is a score from 0.5 = coin-flip
guessing to 1.0 = perfect; explained in `learning.md`).

But there is a subtle trap. Testing a model on *slices* of the **same** dataset
can still be **too optimistic**. Everyone in the MIT data typed on similar
computers, was recruited by the same team, in similar conditions. A model can
quietly learn quirks of *that one dataset* — the brand of keyboard, the room, the
recruiting style — instead of the disease itself.

Analogy: imagine you study for a history test using one teacher's practice
quizzes. You might score 90% on that teacher's real test — but partly because you
learned *that teacher's habits* (which topics they like, how they word
questions). The **real** proof you learned history is to sit a *different*
teacher's exam, cold. That is exactly what this module does.

The gold-standard test is: **train on one dataset, test on a totally separate
one collected by different people, on different hardware.** We have a perfect
second dataset already downloaded — **Tappy** (Adams 2017): 200+ people who typed
on their **phones** and **self-reported** whether they have Parkinson's.

The catch: a phone touchscreen is not a physical keyboard. The raw *timings* are
completely different (a thumb tap is not a finger key-press). So we cannot compare
raw numbers directly. But we *can* compare **shape-based** measurements — how
*variable* the timing is, how *lopsided* the left vs right hand is, how *jittery*
the rhythm is. Those should carry over even between devices. This module tests
exactly whether they do.

---

## Requirements (numbered)

- **R1 — Read Tappy labels.** For each Tappy user, read their `User_*.txt` file
  and extract the `Parkinsons: True/False` line into a 1/0 label.
- **R2 — Read Tappy typing data.** Parse the tab-separated Tappy data files into,
  per user, three lists: hold times (how long each key is held down), which hand
  (Left / Right / Space), and latency/flight times (the gap between keys).
- **R3 — Use only shape-based (scale-invariant) features.** Because phone timings
  differ from desktop timings, use **only the 11 features that measure *shape*,
  not absolute milliseconds** (list in HLD.md / DLD.md). No feature that depends
  on the raw size of a number is allowed.
- **R4 — Build matching tables.** Build a per-subject feature table for MIT and a
  per-subject feature table for Tappy using the **exact same 11 features and the
  exact same math**, so the two are comparable.
- **R5 — Zero-shot evaluation (the main event).** Train the model on **all 85
  MIT subjects**, then, without any further learning, predict every Tappy subject
  and report the AUC. "Zero-shot" = the model has seen *zero* Tappy examples.
- **R6 — Reference numbers.** Also report the within-MIT and within-Tappy
  cross-validation AUC, so we can tell *where* any failure comes from.
- **R7 — Honest verdict.** Report the result truthfully against the review's bar
  (> 0.70 zero-shot = a "major result"), even if the model fails to transfer.

---

## In scope

- Loading and labelling the Tappy files.
- Computing the 11 shared, shape-based features on both datasets.
- Training on 100% of MIT and predicting Tappy cold (zero-shot).
- Reporting AUC plus the two within-dataset reference AUCs.

## Out of scope

- **Fine-tuning / training on Tappy.** Letting the model learn from Tappy would
  defeat the entire purpose of an *external* test.
- **Absolute-timing features.** Any feature measured in raw milliseconds is
  excluded, because desktop and phone timings are not comparable.
- **The other Phase-5.3 housekeeping items** (rebuilding the base-feature CSVs,
  moving invalid scripts to `legacy/`) — tracked separately; this document
  covers the Tappy transfer experiment only.
- **IKDD dataset** — a known leakage trap (see Phase 4.1); not used.

---

## Definition of Done

One command, from the project root:

```bash
python3 scripts/tappy_external_validation.py
```

produces a printed report containing:

1. MIT subject count and PD/healthy split.
2. Tappy subject count (≥ 50 taps, with a label) and PD/healthy split.
3. Within-MIT 5-fold AUC and within-Tappy 5-fold AUC (reference numbers).
4. The headline **zero-shot train-MIT / test-Tappy AUC**, plus a plain verdict.

**Success criterion (the review's bar):** zero-shot Tappy AUC **≥ 0.70** would be
a genuinely publishable cross-dataset result.

**Actual outcome:** zero-shot AUC = **0.606** — *below* the bar. This is recorded
as an honest **finding**, not hidden. A clearly-stated limitation is exactly what
makes a science project *credible*: it tells the reader precisely where the model
does, and does not, work.
