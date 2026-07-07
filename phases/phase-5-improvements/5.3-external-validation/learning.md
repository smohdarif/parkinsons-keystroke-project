# learning.md — The Ideas Behind This Module

Every concept in this module explained in plain English, with analogies. No code
— just the ideas you need to understand *why* this experiment matters and what
its "failure" actually teaches us.

---

## 1. What is external validation, and why is it the gold standard?

**External validation** means testing your model on a **completely separate
dataset** — collected by different people, on different equipment, in a different
place — that the model has never seen and that you never used while building it.

Analogy: a chef enters a cooking contest. In *practice* at home, using their own
kitchen, own oven, own ingredients, their dish is amazing. But the real test is
the contest kitchen: unfamiliar oven, someone else's ingredients, a strict clock.
If the dish is *still* great there, the chef is genuinely skilled. If it falls
apart, then a lot of the "skill" was really just knowing their own kitchen.

Why external validation is the **gold standard** for a medical model:

- Testing on slices of the **same** dataset can flatter you — the model might be
  memorising quirks of *that* dataset (the equipment, the recruiting, the room)
  instead of learning the actual disease.
- A model is only useful in the real world if it works on **new** patients, on
  **new** devices. External validation is the closest thing to that real test.

---

## 2. "Zero-shot" — testing cold, with no practice

**Zero-shot** means the model makes predictions on a new kind of data having seen
**zero** examples of it during training. No warm-up, no practice, no adjustment.

Analogy: a spelling-bee champion trained only on *English* words is suddenly asked
to spell *French* words — with no French practice at all. Whatever they get right
is pure transfer of general skill; whatever they get wrong shows the limits of
that transfer.

Here: we train the model on MIT desktop typing, then ask it to judge Tappy phone
typists **cold**. That is the strictest, most honest test of transfer.

---

## 3. The domain / modality gap (desktop keyboard vs phone touchscreen)

A **domain gap** (or **modality gap**) is the difference between the world the
model learned in and the world you are now testing it in.

Analogy: you learn to drive in a big automatic car in an empty parking lot. Then
you are handed a tiny manual scooter in busy city traffic. It is *still* "driving"
— steering, watching the road — but so much is different (the controls, the speed,
the environment) that your skill may not carry over cleanly.

Our gap: **physical keyboard vs phone touchscreen.**

- On a keyboard you press *keys* with many fingers; a "hold time" is a mechanical
  key-press.
- On a phone you *tap glass* with your thumbs; a "hold" is a fingertip touching a
  screen.

These produce very different timings and very different movements. That gap is the
central challenge this module tests.

---

## 4. Scale-invariant ("shape") features vs absolute features

- An **absolute feature** depends on the raw *size* of a number. Example: "average
  hold time = 95 milliseconds." A keyboard and a touchscreen simply produce
  different-sized numbers, so comparing absolute features across them is like
  comparing a temperature in Fahrenheit to one in Celsius without converting —
  the raw numbers don't line up.
- A **scale-invariant** (or **shape**) feature describes the *pattern* of the
  numbers, independent of their size. Examples: "how spread out are the times
  *relative to their own average*" (coefficient of variation), "how lopsided are
  the two hands" (asymmetry), "how jittery/irregular is the rhythm" (entropy).

Analogy: two songs, one played on a tiny music box and one on a giant pipe organ.
The *pitches* (absolute) are wildly different in volume and tone — but the
*melody's shape* (which notes go up, which go down, the rhythm) can be the same
tune. Shape features capture the melody, not the instrument.

That is why this module uses **only the 11 shape features**: they are the only
ones that could *possibly* survive the jump from keyboard to phone.

---

## 5. AUC, and why a within-dataset AUC near 0.5 means "no signal"

**AUC** (Area Under the Curve) is our score. Think of it as: *pick one real
patient and one healthy person at random — how often does the model rank the
patient as more likely to have Parkinson's?*

- **1.0** = perfect: always right.
- **0.5** = a coin flip: the model has learned **nothing**; it is guessing.
- Below 0.5 = worse than guessing (usually just noise).

So when the **within-Tappy** score comes out at **0.484**, that is essentially
0.5 — random. And crucially, this is a model *trained on Tappy itself*. It means:
using these 11 shape features, you **cannot** tell PD from healthy in the Tappy
data even when you train directly on it. The signal these features rely on is
almost **not there** in phone thumb-tapping.

This is the single most important clue in the whole module (see section 9).

---

## 6. Self-reported labels — noisy answer keys

A **label** is the "correct answer" we grade against — here, does this person have
Parkinson's or not?

In the MIT data, labels come from **clinical diagnosis**. In Tappy, labels are
**self-reported**: users ticked a box saying whether they have Parkinson's.

Analogy: a clinical diagnosis is like a grade from a qualified teacher who marked
your exam carefully. A self-report is like asking students to grade *themselves* —
mostly honest, but some will be mistaken, some undiagnosed, some at a different
stage of the disease. The answer key itself has **errors** in it.

Noisy labels make it *harder* to score well and harder to trust any score — a real
weakness of the Tappy data, and one of our honest caveats.

---

## 7. Class imbalance — when one group is much bigger

**Class imbalance** is when one group vastly outnumbers the other.

In Tappy, **148 of 198** subjects are PD and only **50** are healthy — about 75%
PD. That is heavily imbalanced.

Analogy: a jar with 148 red marbles and 50 blue. A lazy guesser who shouts "RED!"
every time is right 75% of the time while *never* actually finding a blue marble.
"75% accuracy" sounds good but is useless.

Two defences we use:

- **AUC as the score** (not plain accuracy) — AUC does not reward the "always guess
  the big group" trick.
- **`class_weight="balanced"`** — tells the model to pay *extra* attention to the
  rare group so it can't ignore it.

Even so, heavy imbalance plus noisy labels makes Tappy a genuinely hard and
somewhat unreliable test — another honest caveat.

---

## 8. Why the model was trained on ALL of MIT

Normally we hold some data back to test on. But here **Tappy is the test set**, so
we don't need to hold back any MIT data. We give the model *all 85* MIT subjects
to learn from — the best possible preparation — and then judge it only on Tappy.
This gives transfer the fairest possible chance.

---

## 9. What actually happened — and why the "failure" is the finding

The three numbers, read together, tell a clear story:

| Test | AUC | Meaning |
|---|---|---|
| Within-MIT (desktop) | **0.788** | The 11 shape features **do** separate PD from healthy on desktop typing. |
| Zero-shot MIT → Tappy | **0.606** | Weak. Below the 0.70 "major result" bar. |
| Within-Tappy (phone) | **0.484** | ≈ random. Even trained *on* Tappy, these features barely separate the groups. |

Here is the key reasoning. If the only problem were a *calibration* mismatch (the
model's internal thresholds tuned for desktop-sized numbers), then a model
*trained on Tappy itself* would still score well — it would just need to re-learn
the thresholds. But the within-Tappy score is **0.484 ≈ random**. So the problem
is deeper than calibration: **the desktop hold-time signals the MIT model leans on
barely exist in mobile thumb-tapping.**

**Conclusion:** the Parkinson's keystroke signature is **modality-specific**. The
way the disease shows up in *keyboard* typing is not the same as the way it shows
up in *phone* typing, and the shape features that work on one do not carry the
signal on the other.

Honest headline:

> Works **within** MIT desktop data (~0.85 AUC), but does **not** transfer
> zero-shot to mobile Tappy data (~0.61 AUC).

**Why this is a *good* result to report.** In real science, saying clearly "here
is exactly where my model breaks" is what makes the whole project *trustworthy*. A
project that only ever reports wins looks like it is hiding something. A stated,
well-understood limitation is a sign of a careful, honest scientist.

---

## 10. But wait — keystroke dynamics *do* work on phones (Adams 2017)

An important piece of context so nobody draws the wrong conclusion.

A published paper — **Adams (2017)** — got **high accuracy** detecting Parkinson's
on this **same Tappy dataset**. So mobile typing absolutely *does* contain a real
Parkinson's signal. The catch: Adams used **Tappy-native features** — measurements
designed specifically for phone typing, especially **digraph** features (the
timing between *pairs* of keys, like the gap from one letter to the next). He did
**not** try to reuse desktop features.

Analogy: French and English are both real, expressive languages. Our English-only
champion failing at French does *not* mean French is "unlearnable" — it means you
have to actually *learn French* to speak it. Likewise, the Parkinson's signal is
there on phones; you just have to build **phone-specific** features to capture it,
not transfer desktop ones.

So the honest, complete takeaway is:

- Keystroke dynamics for Parkinson's **works** on desktop (our project, ~0.85).
- It **works** on mobile too (Adams 2017) — *with the right, phone-native
  features*.
- But the *specific desktop features* we built do **not** transfer to phones. The
  signature is modality-specific, and each device needs features designed for it.
