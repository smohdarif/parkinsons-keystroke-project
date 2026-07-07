# HLD — High-Level Design

**High-Level Design** = the big-picture map of how the pieces fit together,
*before* we zoom into the exact code. Like the drawing of a house from the
outside before you look at the wiring diagram.

---

## The Big Idea

We build a **generator** — a factory that stamps out made-up people (some
healthy, some with Parkinson's). The factory has **knobs** we can turn to make
the problem easier or harder. Whatever the factory produces, we push it through
the **same scoring machine** we use on the real data. Finally, we collect the
scores into a **behaviour report** made of four experiments.

Three main parts:

1. **The Generator** (`generate`) — the people factory with tunable knobs.
2. **The Evaluator** (`evaluate`) — the *identical* scoring machine from the
   real pipeline.
3. **The Behaviour Suite** (`run_behaviour_suite`) — runs 4 experiments and
   prints the report.

---

## The Tunable Knobs (the dials on the factory)

| Knob | Plain-English meaning | Analogy |
|------|-----------------------|---------|
| `effect_size` | How big the *real* difference between the two groups is. | How far apart two runners actually are. |
| `noise` | How messy / random each measurement is. | Fog on the track — hides who's ahead. |
| `pd_fraction` | What fraction of people have Parkinson's. | How rare the thing we're hunting for is. |

---

## The Scoring Machine (same as the real pipeline — no cheating)

- **GroupKFold** — a way to split data so that all sessions from one person stay
  together (either all in "study" or all in "test"), never split across both. It
  stops the model from *memorising* a person and then recognising them again.
- **StandardScaler** — puts every feature on the same scale (like converting
  inches and pounds into a common ruler) so no feature bullies the others.
- **LogisticRegression** — a simple, honest model that draws a line to separate
  the two groups and outputs a probability.
- **AUC** (Area Under the Curve) — the final score. **1.0 = perfect**,
  **0.5 = pure guessing** (a coin flip).

---

## ASCII Diagram

```
                        ┌──────────── TUNABLE KNOBS ────────────┐
                        │  effect_size   noise   pd_fraction    │
                        │  (real diff)  (messy)  (how rare)     │
                        └───────────────────┬───────────────────┘
                                            │
                                            ▼
                        ┌───────────────────────────────────────┐
                        │            generate()                  │
                        │   "the people factory"                 │
                        │                                        │
                        │   80 subjects × 2 sessions = 160 rows  │
                        │   each with 6 typing features + label  │
                        └───────────────────┬───────────────────┘
                                            │  DataFrame (a table)
                                            ▼
                        ┌───────────────────────────────────────┐
                        │            evaluate()                  │
                        │   SAME recipe as the real pipeline:    │
                        │                                        │
                        │   GroupKFold ─► StandardScaler ─►      │
                        │                 LogisticRegression     │
                        │                                        │
                        │   returns one AUC score (0.5 .. 1.0)   │
                        └───────────────────┬───────────────────┘
                                            │
                                            ▼
                        ┌───────────────────────────────────────┐
                        │        run_behaviour_suite()           │
                        │        4 experiments -> report:        │
                        │                                        │
                        │   1. Sanity   (no signal -> ~0.5)      │
                        │   2. Signal   (more signal -> higher)  │
                        │   3. Noise    (more noise -> lower)    │
                        │   4. Imbalance(rare PD -> still finds) │
                        └───────────────────────────────────────┘
```

---

## Why This Design Works

Because the **only** thing that changes between experiments is a knob *we* set,
any change in the score must come from that knob — not from a bug or a fluke. And
because the scoring machine is byte-for-byte the same one used on the real data,
whatever we learn about its behaviour here transfers directly to our confidence
in the real results.
