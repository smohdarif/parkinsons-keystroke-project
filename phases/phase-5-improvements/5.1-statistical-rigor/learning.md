# Learning — The Ideas Behind Statistical Rigor

This page explains every big idea in this module in plain English, with everyday
analogies. If you understand this page, you understand *why* honesty about
uncertainty matters more than a big-looking number.

---

## Why one split is unreliable

To test a model we hide some people from it, train on the rest, then see how well
it guesses the hidden ones. But **which** people we hide is a bit of a coin flip.
Hide the "easy" people and the score looks great; hide the tricky ones and it
looks worse.

Analogy: imagine grading a chef by cooking one meal for three friends. If those
three happen to love spicy food and the chef made curry, they'll rave. Three
*different* friends might have hated it. One tasting is not a fair review of the
chef — you need many tastings by many people.

We only have **85 people**. That is a small crowd, so the luck-of-the-split
effect is large: a single split's AUC can swing by about ±0.05. That is why the
old "0.880" was fragile — it was one tasting.

---

## Repeated cross-validation

**Cross-validation (CV)** is the fair-testing trick: split everyone into (say) 5
groups, then take turns — train on 4 groups, test on the 1 left out, and rotate
until every person has been tested exactly once by a model that never saw them.

**Repeated** cross-validation just does this many times with the groups shuffled
differently each time (we use **15 shuffles**, called *seeds*). Instead of one
score we get 15 scores. Now we can see not just how good the model is *on
average*, but how much it *bounces around*.

Analogy: don't judge a basketball player on one game — watch 15 games. The
average tells you their skill; the spread tells you how consistent they are.

> Small but important detail: the usual `GroupKFold` tool always splits the same
> way no matter the seed. So we wrote our own splitter (`grouped_folds`) that
> actually shuffles the people first — otherwise all 15 "different" runs would be
> identical.

---

## Standard deviation

**Standard deviation (std)** is a number that says *how spread out* a set of
numbers is. Small std = the numbers hug the average; big std = they scatter.

Our 15 AUCs had **mean = 0.854, std = 0.020**. That tiny std is good news: the
model scores consistently around 0.85 no matter how we shuffle the people. The
scores ranged from **0.826 to 0.893** — never wildly off.

Analogy: two archers both average a bullseye. One's arrows are all clustered in
the centre (small std, reliable); the other's are scattered all over the target
but happen to average the middle (big std, lucky). We want the clustered archer.

---

## Confidence interval (95% CI)

A **confidence interval** turns a single guess into an honest range. A **95%
confidence interval** means: "we're 95% confident the true value lives between
this low and this high number."

Our AUC's 95% CI is **[0.78, 0.94]**. So the honest claim is not "the model is
0.85" full stop — it's "the model is about 0.85, and the truth is very likely
between 0.78 and 0.94."

Analogy: a weather forecaster who says "high of exactly 72°F" is bluffing. One
who says "high of 68–76°F, 95% sure" is being honest about what they actually
know. Doctors and scientists trust the second forecaster.

---

## Bootstrap resampling

How do we *get* that confidence interval when we only have 85 people and can't go
collect thousands more? We fake extra datasets from the one we have, using a
clever trick called the **bootstrap**.

Picture the 85 people's results in a bag. Reach in, pull one out, **write it
down, and put it back** — repeat 85 times. Because you put each one back, some
people get picked twice and others not at all. That gives you a slightly
different "pretend study" of 85. Do this 2000 times, score each pretend study,
and look at the spread of the 2000 scores. The middle 95% of them *is* your
confidence interval.

The name comes from "pulling yourself up by your own bootstraps" — squeezing many
datasets out of the single one you actually have.

---

## Permutation test and p-value

The scariest question about any model is: *"Did it find a real pattern, or is it
just fooling itself on noise?"* The **permutation test** answers it by cheating on
purpose.

We take the true answers (who has Parkinson's) and **shuffle them randomly**, so
now the labels are nonsense. Then we retrain and score. We do this **500 times**.
If the model is finding a *real* signal, it should do badly on the nonsense
labels almost every time. If it can score just as high on scrambled answers, then
its "skill" was an illusion.

The **p-value** is the fraction of scrambled runs that matched or beat the real
score. Ours was **p = 0.002** — only about 1 in 500 nonsense runs did as well as
the real one. A p-value below 0.05 is the usual bar for "this is real"; 0.002 is
far below it. **The signal is real, not luck.**

Analogy: you claim you can tell Coke from Pepsi. To test you, we blindfold you and
give you 500 *randomly labelled* cups. If you "succeed" on the random labels as
often as on the real ones, you were guessing. If you almost never match the random
labels, your taste is real.

---

## Leave-One-Cohort-Out (LOCO)

Our 85 people came from **two separate recruitment rounds**, called cohorts CS1
and CS2 — different times, possibly different equipment and instructions. LOCO is
the toughest fairness test: **train only on one cohort, then test entirely on the
other**, a group the model has never encountered in any form.

Our result was **asymmetric** and we report it honestly:

- Train on CS2, test on CS1 → **0.906** (strong! it transfers well this way).
- Train on CS1, test on CS2 → **0.617** (weak — barely better than a coin flip
  is 0.5).

That gap is a genuine **limitation**. It warns that the nice pooled score leans
partly on the easy direction, and that a model trained on CS1 alone would
struggle on CS2-style data. Hiding this would be dishonest; documenting it is the
whole point of the module.

Analogy: a student who aced practice tests written by Teacher A but flopped on
Teacher B's exam hasn't fully mastered the subject — they partly learned Teacher
A's style. Good to know before graduation.

---

## Calibration & Brier score

A model can rank people correctly yet still lie about *how sure* it is. A
well-**calibrated** model means: when it says "70% chance of Parkinson's," about
70% of such people really do have it. Its confidence matches reality.

The **Brier score** measures this. It compares the model's probability to what
actually happened, and **lower is better** (0 is perfect, 0.25 is what you'd get
by always guessing 50/50). Ours is **0.144** — comfortably better than blind
guessing, meaning the probabilities are reasonably honest.

Analogy: a trustworthy weather app where "80% chance of rain" days actually rain
about 80% of the time. A badly calibrated app cries "100% rain!" and stays sunny.

---

## Sensitivity and specificity

Any yes/no medical test has two ways to be right and two ways to be wrong. These
two words capture it:

- **Sensitivity** (a.k.a. recall) = of the people who *really* have Parkinson's,
  what fraction did we correctly flag? High sensitivity = few sick people missed.
- **Specificity** = of the people who are *really* healthy, what fraction did we
  correctly clear? High specificity = few false alarms.

There's a trade-off: crank one up and the other tends to drop. So we fix
specificity at a strict **90%** (rarely alarm a healthy person) and ask how
sensitive we can still be. Answer: **0.738** — at that cautious setting we still
catch about 74% of real patients.

Analogy: a smoke alarm. Very sensitive = catches every fire but shrieks at toast
(low specificity). Very specific = never false-alarms but might sleep through a
real fire (low sensitivity). Screening tools lean toward sensitivity, because
missing a patient is worse than a false alarm you can double-check.

---

## ElasticNet regularisation

With 34 features but only 85 people, a model has almost enough knobs to
"memorise" the crowd instead of learning the disease — that's **overfitting**.
**Regularisation** is a penalty that discourages the model from leaning too hard
on any feature, keeping it humble and general.

**ElasticNet** is a popular flavour that does two things at once: it shrinks all
the feature weights (so none dominates) *and* pushes many weights all the way to
zero (so the model quietly ignores useless features). The result is a **sparser**
model — it uses fewer features, so a human can actually read and explain it.

In our run, ElasticNet LR (0.852) scored basically the same as plain LR (0.854).
So regularisation didn't buy accuracy here — but it gave a **simpler, more
interpretable** model for free, which is worth having.

Analogy: packing for a trip. A hoarder crams in every possible item "just in
case" (overfit, unexplainable suitcase). ElasticNet is the minimalist who packs
only what's genuinely needed — same trip, lighter bag, and they can tell you why
each item is there.

---

## The one lesson of this whole module

The old story was: *"My model gets 0.880."* The honest, defensible story is:

> **AUC ≈ 0.85, 95% CI [0.78–0.94], permutation p = 0.002** — and it transfers
> poorly from CS1 to CS2.

That is not a *worse* result. It is a **more trustworthy** one. The single most
valuable improvement in this project was not chasing a bigger average — it was
learning to report the uncertainty around it, and admitting where the model
breaks. That is what real science looks like.
