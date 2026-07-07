# Learning Notes — Domain Features v2

This file explains every idea in this module in plain English, with analogies.
No prior knowledge assumed. The most important section is the last one —
**overfitting** — because that is the reason this whole experiment landed where it
did.

---

## First, the punchline

We built 15 clever new features, added them to the model, and the model got
*worse*, not better. That sounds like bad news. It is actually a genuinely useful
scientific result, and understanding *why* it happened teaches the single most
important lesson in machine learning. Stick with the last section.

---

## What is a "feature"?

A **feature** is one number that describes something about a typing session — for
example "average time a key is held down" or "how often you hit backspace." The
model looks at a list of these numbers for a person and guesses PD or healthy.
More features = more clues. But — as we will see — *more clues is not always
better when you have very few examples to learn from.*

---

## Backspace / error-rate as a PD signal

When you type, you make mistakes and hit backspace to fix them. People with
Parkinson's tend to make and correct more mistakes, and the *timing* of those
corrections changes (they can be slower to notice, or slower to get going again).

So we measured:
- **`backspace_rate`** — how often you delete, as a share of all keys.
- **`mean_correction_latency`** — how long between the last key and the backspace
  (how quickly you catch the mistake).
- **`mean_resume_latency`** — how long from the backspace to your next key (how
  quickly you get moving again after fixing it).
- **`backspace_burst_count`** — how many times you hit backspace several times in
  a row (deleting a whole chunk).

> **Fun fact that matters:** the raw data really does contain backspaces —
> **4,064 of them across 103 of the 116 files**. The normal pipeline throws them
> away with a filter, so we had to re-read the files without that filter. The
> feature is perfectly computable. It just didn't help the model here.

---

## Within-session slope (bradykinesia — slowing down mid-session)

**Bradykinesia** is a Greek-rooted word: *brady* = slow, *kinesia* = movement. It
is one of the defining signs of Parkinson's — movements get slower and smaller,
especially with repetition and fatigue.

If bradykinesia shows up in typing, then a PD patient might *start* a session
typing at a decent pace and gradually *slow down* as the session goes on.

**`hold_slope`** captures exactly that. Imagine plotting every key-hold time
(y-axis) against its position in the session (x-axis: 1st key, 2nd key, ...), then
drawing the single straight line that best fits the dots. The **slope** (tilt) of
that line is the feature. Tilting upward = holding keys longer and longer over
time = slowing down.

*Analogy:* it's like timing a runner's laps. One fast lap tells you little. But if
each lap is slower than the last, the *trend* tells you they're tiring.

---

## First-third vs last-third comparison

The slope is one way to spot slowing; the "thirds" comparison is a simpler,
sturdier way. Split the session into three equal parts and compare the last third
to the first third:
- **`hold_third_ratio`** = (average hold time in the last third) ÷ (average in the
  first third). Bigger than 1 means the person got slower.
- **`hold_third_std_ratio`** = the same, but comparing the *spread* (how erratic
  the timing is) instead of the average. Bigger than 1 means the person got
  *shakier / less consistent* by the end.

*Analogy:* compare the first three questions of an exam to the last three. If the
last three took much longer, the person was tiring — even if their overall average
looked fine.

---

## Permutation entropy

**Entropy** is a measure of unpredictability / disorder. **Permutation entropy**
measures how unpredictable the *up-and-down pattern* of a sequence is, ignoring
the exact values.

How it works: slide a little 3-wide window along the hold times. In each window,
note only the *order* of the three values — is it "small, medium, big"? "big,
small, medium"? There are only 6 possible orderings for 3 items. Count how often
each ordering shows up across the whole session. If one ordering dominates
(regular, predictable rhythm), entropy is **low**, near 0. If all 6 orderings
appear about equally (chaotic, unpredictable rhythm), entropy is **high**, near 1.

*Analogy:* listen to a drummer. A steady beat is low entropy (predictable). A
drummer randomly changing the pattern every bar is high entropy. Some PD research
suggests motor control changes the "randomness texture" of movement, which is what
this feature tries to capture.

---

## RMSSD — the typical jump between neighbours

**RMSSD** stands for **R**oot **M**ean **S**quare of **S**uccessive **D**ifferences.
Long name, simple idea: look at how much each hold time jumps from the one right
before it, and report the typical size of that jump.

Steps: take the difference between key 1 and key 2, key 2 and key 3, and so on;
square each difference (so negatives don't cancel positives); average them; take
the square root. A big RMSSD means jittery, jumpy timing from one key to the next;
a small RMSSD means smooth, steady timing.

*Analogy:* driving with a steady foot keeps a near-constant speed (small RMSSD);
riding the brake and gas keeps lurching (big RMSSD). RMSSD is borrowed from
heart-rate research, where beat-to-beat jumpiness is medically meaningful.

---

## Poincaré plot (SD1 / SD2)

A **Poincaré plot** is a trick from heart-rate science. You take your sequence of
hold times and make dots by pairing each value with the *next* one: dot 1 =
(hold₁, hold₂), dot 2 = (hold₂, hold₃), and so on. You get a cloud of dots.

- **`hold_sd1`** = how wide the cloud is *across* the diagonal line — this captures
  **short-term**, neighbour-to-neighbour wobble.
- **`hold_sd2`** = how long the cloud stretches *along* the diagonal — this
  captures **long-term**, overall variability.
- **`hold_sd_ratio`** = `sd1 ÷ sd2` — the balance between the two.

*Analogy:* imagine dotting each day's temperature against the next day's. A tight
round blob means steady weather; an elongated smear means big long-term swings.
SD1 is the "day-to-day surprise," SD2 is the "season-long drift."

---

## The BIG lesson: overfitting and the features-per-subject problem

This is the reason every new feature made things worse. Read slowly — it's the
most valuable idea in the whole project.

### Memorising vs understanding

Picture two students preparing for a maths exam using 85 practice problems.

- **Student A (understanding)** learns the *general method*. They can solve new
  problems they've never seen, because they grasped the underlying pattern.
- **Student B (memorising)** memorises the exact answer to each of the 85
  problems. They score perfectly on those 85 — but on the *real* exam, with new
  problems, they fall apart. They never learned the pattern; they learned the
  answer key.

A machine learning model can be either student. **Overfitting** is when the model
becomes Student B: it memorises the specific people in the training data instead
of learning the general "what PD typing looks like" pattern. It looks great on the
data it has seen and does *worse* on new people — which is the only thing that
matters.

### Why more features push a model toward memorising

Every feature is a "knob" the model can turn to fit the data. With a handful of
knobs, the model *has* to find a simple, general pattern — there aren't enough
knobs to memorise. But give it *lots* of knobs, and it can twist them into a
custom shape that fits every training person exactly, quirks and noise included.
That's memorising. And memorised noise doesn't transfer to new people.

### The features-per-subject problem (why N = 85 is the villain)

The safety of a model depends not on the number of features alone, but on the
**ratio of features to examples**. A rough rule of thumb: you want *several*
examples for every feature.

We have only **85 subjects**. We already use **34 features**. That's about
**2.5 people per feature** — already tight, already a little risky. Now add **15
more** features → **49 features for 85 people** → only about **1.7 people per
feature**. We handed the model far more knobs, without giving it a single extra
person to learn from. So it did exactly what the theory predicts: it memorised
harder and generalised worse.

That is the whole story in the numbers:

| Features used | People per feature (approx.) | AUC |
|---|---|---|
| 34 (baseline) | ~2.5 | **0.854** |
| 34 + 4 backspace | ~2.2 | 0.842 |
| 34 + 6 temporal | ~2.1 | 0.830 |
| 34 + 5 nonlinear | ~2.2 | 0.847 |
| 34 + all 15 | ~1.7 | 0.797 |

More knobs, fewer people-per-knob, lower score. Every time.

### The honest, hopeful conclusion

These features are **not bad**. They're grounded in real Parkinson's research, and
they compute correctly on real data. They simply **need more people to be worth
their cost.** If this dataset grew from 85 subjects to *hundreds*, the
people-per-feature ratio would recover, the memorising pressure would ease, and
these same 15 features might finally earn their place.

Knowing *why* something failed — and under what conditions it might succeed — is
worth far more than a lucky number. That's real science.
