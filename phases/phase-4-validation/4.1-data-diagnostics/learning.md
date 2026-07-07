# Learning — The Ideas Behind Data Diagnostics

This page explains every big idea in this module in plain English, with everyday
analogies. If you understand this page, you understand *why* we do the whole
detective phase.

---

## Class balance (and why accuracy can lie)

**Class balance** means: of all our samples, how many are healthy and how many
have Parkinson's? If it's roughly 50/50, the data is *balanced*. If it's lopsided
— like our master dataset's **533 healthy vs. 116 Parkinson's** — it's
*imbalanced*.

Why does imbalance make **accuracy** misleading? Accuracy is just "what fraction
did the model get right." Imagine a school where 95% of students pass a class. A
lazy fortune-teller who *always* predicts "pass" — without even meeting the
students — would be 95% accurate. Sounds great, but it never once identified a
student who was actually going to fail, which is the whole point.

Same trap here: if 82% of people are healthy, a model that *always* says "healthy"
scores 82% accuracy while catching **zero** patients. That's why we also watch
**AUC** and **recall** (how many real patients we actually caught) and use
**balanced class weights** so the model doesn't get lazy.

---

## Mutual information (MI)

**Mutual information** answers: *"How much does knowing this feature reduce my
uncertainty about the answer?"*

Analogy: you're guessing what someone ordered at a restaurant. If I tell you "they
ordered a drink," that barely helps — everyone orders a drink. But if I tell you
"they ordered from the kids' menu," that tells you a *lot* about who they are.
The kids-menu clue has high mutual information; the drink clue has low.

MI's superpower is that it catches **non-linear** (bendy, not-a-straight-line)
clues that plain correlation would miss. Higher MI = more useful feature.

---

## Correlation

**Correlation** is a number from −1 to +1 that measures a **straight-line**
relationship between a feature and the answer.

- **+1**: as the feature goes up, the answer goes up (perfectly, in a line).
- **−1**: as the feature goes up, the answer goes down.
- **0**: no straight-line relationship.

Analogy: taller people tend to weigh more — height and weight have positive
correlation. But correlation is **blind to curves**. If a relationship is
U-shaped (bad at both extremes, good in the middle), correlation reports ~0 even
though there's a real pattern. That's exactly why we *also* use mutual
information, which can see curves.

---

## Kolmogorov–Smirnov (KS) test and "dataset shift"

**Dataset shift** is when two batches of data secretly measure the same thing
differently — maybe CS1 was typed on laptops and CS2 on phones, or different
people, or different software. The numbers *look* comparable but aren't.

The **Kolmogorov–Smirnov (KS) test** is a statistical way to ask: *"Do these two
piles of numbers come from the same distribution, or not?"* It looks at the shapes
of the two distributions and finds the biggest gap between them.

- A **big** KS statistic / **small** p-value = "these two datasets really do
  differ on this feature." Warning sign!
- A **small** KS statistic / **large** p-value = "these two look the same." Good.

Analogy: two teachers each grade the same essay. If Teacher A always gives grades
around 90 and Teacher B around 70, their "grade distributions" are shifted — a
student trained to please Teacher A would be confused by Teacher B. Same problem
for a model trained on CS1 and tested on CS2. We must **know** about shift before
we brag that our model "generalises."

---

## Overfitting

**Overfitting** is when a model *memorises* the training data instead of learning
the real pattern. It aces the material it has already seen but flops on anything
new.

Analogy: a student who memorises the exact answers to last year's practice exam,
word for word, and then panics when this year's questions are worded differently.
They didn't learn the subject — they learned the answer key.

We catch overfitting by comparing two scores: the **training** score (the practice
test the model has already seen) and the **test** score (a fresh exam). If
training is, say, 99% but test is 65%, that huge gap screams "overfit." A healthy
model has scores that are close together.

---

## Why clinical columns (`nqScore`, `updrs108`) must be excluded

This is the most important idea in the whole module: **data leakage**, a fancy
word for accidental cheating.

Our model is supposed to detect Parkinson's from **typing behaviour alone**. But
two columns in the data — `nqScore` and `updrs108` — are **clinical scores filled
in by a doctor**. `updrs108` in particular is basically the doctor's diagnosis
written as a number. Those columns are *answers derived from a human expert*, not
measurements of typing.

If we let the model see `updrs108`, it wouldn't learn anything about typing at all
— it would just read the doctor's answer and repeat it, scoring nearly 100%. That's
like being handed the answer key and calling yourself a genius. The score would be
a **complete lie** the moment we tried it on a real, undiagnosed person (who
obviously has no doctor's score yet).

So the **leakage guard** deletes those columns before the model ever sees them.
Along with the ID and filename columns (which reveal the *source* of the data — the
other leakage trap described in the PRD), this keeps the model honest: it must
earn its score using real typing signal, nothing else.
