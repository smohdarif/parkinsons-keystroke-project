# learning.md — The Ideas Behind This Module

This file explains the *concepts* in plain English, with analogies. No code —
just the ideas you need to understand *why* synthetic-data testing is clever.

---

## 1. What is synthetic data, and why is it useful?

**Synthetic data** is data a computer makes up on purpose, following rules we
choose — as opposed to *real* data collected from real people.

Analogy: a flight simulator. Before a pilot flies a real plane with real
passengers, they practise in a simulator where the instructor can *dial in* a
storm, an engine failure, or a calm sunny day — on demand. The simulator isn't
"real," but because the instructor controls everything, they can see exactly how
the pilot reacts to each situation.

Why it's useful here:
- **We know the answer key.** We *decide* whether a difference exists, so we can
  check whether the model finds it.
- **Real data is scarce.** We only have a handful of real Parkinson's typists;
  synthetic data is unlimited.
- **We can run experiments.** We can turn the difficulty up and down and watch
  the score respond — impossible with a fixed real dataset.

---

## 2. "Effect size" — how big is the real difference?

**Effect size** answers: *how far apart are the two groups, really?*

We measure it in **standard-deviation units** (stds). A standard deviation is
the "normal amount of wobble" in a measurement.

Analogy: heights of 13-year-olds vs 18-year-olds.
- If 18-year-olds are on average **one whole std** taller, that's a *big,
  obvious* difference (effect size = 1.0) — you'd spot it in a crowd.
- If they're only **a tenth of a std** taller (effect size = 0.1), the groups
  overlap so much you basically can't tell them apart.

In our generator, `effect_size` is exactly this dial:
- `effect_size = 0.0` -> the groups are *identical*. There is nothing to find.
- `effect_size = 2.0` -> the groups barely overlap. Very easy to tell apart.

That's why our Signal experiment shows AUC climbing from 0.44 (at 0.0) all the
way to 0.999 (at 2.0): the bigger the true difference, the easier the job.

---

## 3. Signal vs Noise

- **Signal** = the *real* pattern we want to find (here: the true difference
  between healthy and Parkinson's typing).
- **Noise** = the random, meaningless wobble that hides the signal.

Analogy: trying to hear a friend (the **signal**) at a party. If the room is
quiet, you hear every word. As the music gets louder (the **noise**), you catch
less and less, until you can't make out anything at all.

The relationship is a tug-of-war:
- More signal (bigger effect size) -> easier to detect.
- More noise -> harder to detect, even if the signal is the same.

Our Noise experiment shows this: with the signal fixed at effect_size = 1.0,
turning noise up (0.5 -> 4.0) drags the AUC down (0.996 -> 0.597). Crucially it
*falls gracefully* — it doesn't crash or jump around, which is exactly how a
healthy model should behave.

---

## 4. Why the NO-signal test MUST score ~0.5 AUC (the anti-cheating check)

**AUC** (Area Under the Curve) is our score:
- **1.0** = perfect separation.
- **0.5** = pure guessing, a coin flip.

Now the key insight. In our Sanity experiment we set `effect_size = 0.0`, which
means **healthy and Parkinson's subjects are literally the same** — there is
*no* real difference. So the *only* correct behaviour is: the model should be
unable to tell them apart, scoring **~0.5** (guessing).

Our measured result: **mean AUC = 0.469** across five seeds. 

Why this matters so much: it is a trap we set for our *own* pipeline. If the
model had scored *high* here — say 0.85 — that would be alarming, because there
is genuinely nothing to detect. A high score would mean the model is **cheating**
in one of two ways:

- **Data leakage** — information about the answer sneaks into the features. For
  example, if the same person's sessions ended up on both sides of the split,
  the model could just *memorise* the person instead of learning the disease.
  (This is exactly what GroupKFold prevents.)
- **Hallucinating signal** — the model latching onto a random fluke and calling
  it a pattern.

Because the Sanity test lands near 0.5, we have proof the pipeline is honest: it
does not leak, and it does not invent patterns that aren't there. That is what
lets us *trust* the high scores it gives on real data.

---

## 5. Class imbalance

**Class imbalance** is when one group is much rarer than the other.

Analogy: a bag with 90 red marbles and 10 blue marbles. A lazy guesser could
shout "RED!" every time and be right 90% of the time — while *never* actually
finding a single blue marble. Sounds accurate, but it's useless if blue is the
thing you care about.

In real medical data, patients are usually the *rare* group. So we must check:
when Parkinson's subjects are rare, can the model still find them?

Two defences in our pipeline:
- **`class_weight="balanced"`** tells the model to pay *extra* attention to the
  rare group, so it can't get lazy and ignore them.
- **AUC as the score** (instead of plain accuracy) doesn't reward the
  "always guess the common class" trick.

Our Imbalance experiment proves it works: even when only 15% of subjects are
patients, the AUC stays at 0.907 — essentially the same as the balanced 50/50
case (0.902). The model keeps finding the rare patients.
