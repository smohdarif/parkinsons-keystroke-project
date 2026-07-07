# PRD — Synthetic-Data Testing

**Product Requirements Document** (a written plan that says *what* we are building and *why*, before we build it).

---

## 1. The Problem (in plain English)

We built a machine-learning model (a computer program that learns patterns from
examples) that tries to spot **Parkinson's disease** by looking at how a person
types on a keyboard — the tiny timing details of each key press.

There is a big problem: **real Parkinson's typing data is scarce.** Only a small
number of real people have donated their keystroke data. And with real data,
there is a deeper problem we can *never* solve:

> **We don't know the "true" answer key.**

Think of it like a teacher grading a test *without* the answer sheet. If the
model gets 78% "right", is that because the disease is genuinely hard to detect
from typing? Or because our model is weak? Or because it is secretly *cheating*?
With real data we can't tell these apart, because nobody knows how hard the real
problem actually is.

**The solution: build fake-but-realistic data where WE write the answer key.**

We create *synthetic* (computer-generated, made-up) typing data. Because we
invent it, **we control the truth**: we decide exactly how big the real
difference between healthy people and Parkinson's people should be. Then we feed
it to the *exact same* model and check: does the model behave the way it should
when we already know the right answer?

If the model behaves correctly on data where we know the truth, we can trust its
behaviour on the real data where we don't.

---

## 2. Requirements (numbered list of what the tool must do)

1. **Generate synthetic subjects.** The tool must create made-up "people," each
   labelled as either healthy or Parkinson's, with realistic typing features.
2. **Tunable difficulty knobs.** The tool must let us turn dials that control:
   - `effect_size` — how big the real difference between the two groups is.
   - `noise` — how messy / random the measurements are.
   - `pd_fraction` — what fraction of the people have Parkinson's.
3. **Reuse the real pipeline.** The synthetic data must be scored with the
   *same* evaluation recipe used on the real data (GroupKFold split,
   StandardScaler, LogisticRegression) — no shortcuts, no special treatment.
4. **Reproducibility.** Given the same `seed` (a starting number for the random
   generator), the tool must produce the exact same data every time.
5. **Run four behaviour experiments** and print a readable report:
   - **Sanity** — with *no* real difference, the score must land near 0.5.
   - **Signal** — as the real difference grows, the score must climb.
   - **Noise** — as messiness grows, the score must fall gracefully.
   - **Imbalance** — with few patients, it must still detect them.
6. **One-command run.** A person must be able to run everything with
   `python3 scripts/synthetic_data.py` from the project root.

---

## 3. In Scope (what this module DOES cover)

- Generating synthetic keystroke *features* (already-summarised numbers), not
  raw keypress logs.
- Testing model **behaviour** — how the model reacts when difficulty changes.
- The six features that mirror the real feature set.

## 4. Out of Scope (what this module does NOT cover)

- Making the synthetic data indistinguishable from a real person's typing.
- Replacing the real dataset — synthetic data is for *testing*, not for the
  final medical claims.
- Simulating raw key-by-key event streams.
- Improving or tuning the model itself (that lives in the modeling phase).

---

## 5. Definition of Done (how we know we finished)

- [x] `generate()` produces a labelled table of synthetic subjects.
- [x] `evaluate()` scores it with the same GroupKFold + Scaler + LogisticRegression recipe.
- [x] `run_behaviour_suite()` prints all four experiments.
- [x] Sanity test scores near 0.5 (proves no cheating/leakage).
- [x] Signal test scores rise; Noise test scores fall; Imbalance test still detects patients.
- [x] The whole thing runs with one command from the project root.
