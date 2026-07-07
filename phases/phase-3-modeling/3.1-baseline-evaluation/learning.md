# learning.md — Every Term in Plain English

This is the dictionary for the whole Modeling & Evaluation phase. If any word in
the other documents looks confusing, it is explained here — with an everyday
analogy for each one.

---

## Model / classifier

A **model** (also called a **classifier** when its job is to sort things into
groups) is a computer program that learns patterns from examples and then makes
guesses about new examples.

**Analogy:** it is like a student who studies lots of solved practice problems,
then takes a real test on questions they have never seen. Here, the "guess" is:
*Parkinson's* or *not Parkinson's* based on how someone types.

---

## Training vs testing

- **Training** = the studying part. We show the model many people whose true
  answer we already know, and it learns the patterns.
- **Testing** = the exam. We hide the answers and see if the model guesses
  correctly on people it has never studied.

**The golden rule:** never test on the same data you trained on. That would be
like giving a student the exam questions to study the night before — of course
they'd ace it, but it proves nothing.

---

## Cross-validation

We don't have unlimited people, so we can't waste half of them just for testing.
**Cross-validation** is a clever way to use everyone for both jobs — fairly.

We chop the data into **folds** (equal-sized chunks). Then we train on all but
one fold and test on the held-out fold. We rotate so *every* fold gets a turn
being the exam. With 5 folds we do this 5 times.

**Analogy:** five friends studying for a test. Each round, four teach and quiz
the fifth. After five rounds everyone has been quizzed exactly once — and
nobody was quizzed on notes they wrote themselves.

---

## GroupKFold — and WHY grouping by patient stops cheating

Normal cross-validation splits rows randomly. But in this project **each person
did several typing sessions**, so one person can appear in several rows.

If you split randomly, session #1 of a person could land in training and
session #2 of the *same person* in testing. The model could then win by
recognizing **the person** ("oh, this is Alex again") instead of learning
**the disease**. That is a fake-high score — a subtle form of cheating called
**data leakage**.

**GroupKFold** fixes this: you give it a "group" label (here, the patient ID),
and it guarantees all rows from one group stay entirely on one side — training
*or* testing, never both.

**Analogy:** if you're testing whether a tutoring method works, you don't put a
student's Monday session in the "study" pile and their Tuesday session in the
"exam" pile. You keep each student wholly on one side, so you measure the
*method*, not your memory of the student. **This is the single most important
thing to get right in medical machine learning.**

---

## Feature scaling / StandardScaler (and why Logistic Regression needs it)

A **feature** is one measured number (for example, the average pause length
between keystrokes). Different features live on wildly different scales — one
might be tiny (0.1 seconds), another huge (200 counts).

**StandardScaler** rescales every feature so they all have the same average (0)
and the same spread (1). Now no feature looks "more important" just because its
raw numbers happen to be bigger.

**Why Logistic Regression especially needs it:** Logistic Regression multiplies
each feature by a weight and adds them up. A feature with big raw numbers hijacks
that sum and drowns out the small-numbered ones — even if the small one is more
useful. Scaling gives every feature a fair say.

**Analogy:** judging a talent show where one judge scores 0–10 and another scores
0–1000. Unless you put them on the same scale first, the second judge secretly
decides the whole contest. In this project, adding scaling alone lifted Logistic
Regression's AUC from **0.60 to 0.75**.

---

## Session-level vs subject-level

- **Session-level** = one row per *typing test*. A person who tested 3 times
  shows up as 3 rows.
- **Subject-level** = one row per *person*, made by averaging all their sessions
  together.

A doctor asks "does *this person* have Parkinson's?", not "is *this one typing
test* positive?" So subject-level is more realistic. Averaging also smooths out
one-off flukes (a bad night, a sticky keyboard), making the score more stable.
That's why subject-level AUC (**0.88**) is both higher and more trustworthy than
session-level AUC (**0.81**).

---

## Class imbalance & balanced class weights

**Class imbalance** means one group has many more examples than the other (say,
60% one label, 40% the other).

The danger: a lazy model can score 60% just by *always* guessing the bigger
group — without learning anything. **Balanced class weights**
(`class_weight="balanced"`) tell the model to care about each group equally, so
getting the small group right counts just as much.

**Analogy:** a class of 60 righties and 40 lefties. A design that "works" only
because it ignores the 40 lefties isn't really working. Balancing forces the
model to serve both.

---

## The five report cards

Imagine the model is screening people. Each guess falls into one of four boxes:

- **True Positive (TP):** said sick, and they are sick. ✅
- **False Positive (FP):** said sick, but they are healthy (false alarm). ❌
- **True Negative (TN):** said healthy, and they are healthy. ✅
- **False Negative (FN):** said healthy, but they are actually sick (a miss). ❌❌

### AUC (Area Under the ROC Curve)
A single score from **0.5 (a coin flip / useless)** to **1.0 (perfect)** that
measures how well the model *ranks* sick people above healthy people across all
possible decision lines. It doesn't depend on where you draw the line, so it's a
great overall grade.
**Analogy:** how good the model is at putting the sicker person higher on a
"most likely sick" leaderboard.

### Accuracy
Of all guesses, what fraction were correct: `(TP + TN) / everyone`.
Simple, but misleading when classes are imbalanced (see above).

### Precision
Of everyone the model *called sick*, what fraction really were:
`TP / (TP + FP)`. High precision = few false alarms.
**Analogy:** when the smoke alarm goes off, how often is there really a fire?

### Recall (a.k.a. sensitivity)
Of everyone who *is actually sick*, what fraction did we catch:
`TP / (TP + FN)`. High recall = few misses.
**Analogy:** of all the real fires, how many did the alarm actually catch?
**For a medical screen, recall matters most — missing a sick person is the worst
outcome.**

### F1 score
A single number that blends precision and recall (their "harmonic mean"). It's
high only when *both* are decent — it punishes ignoring either one.
**Analogy:** a combined grade that won't let you ace one half while flunking the
other.

---

## Decision threshold

The model doesn't just say "sick/healthy" — it outputs a **probability** (a
confidence from 0 to 1). The **threshold** is the line where we decide "call it
sick." Default is 0.5.

- Lower the line (e.g. 0.3) → catch more real patients (**recall up**) but more
  false alarms (**precision down**).
- Raise the line (e.g. 0.6) → fewer false alarms but you miss more patients.

**Analogy:** how sensitive you set a metal detector. Very sensitive = catches
every weapon but beeps at belt buckles too. For a screening tool you usually
accept extra false alarms to avoid missing a sick person, so you pick a *lower*
threshold. Our sweep shows exactly this trade-off (see the results below).

---

## Out-of-fold prediction

During cross-validation, **every row gets predicted exactly once — by a model
that never saw it during training.** Pooling all these "out-of-fold" predictions
and scoring them together gives one honest overall grade using all the data,
with no cheating.

**Analogy:** everyone in the study group gets quizzed once, always by teammates
who didn't help them prepare that particular topic. Add up all the quizzes and
you get a fair class grade.

---

## The results (so the terms above have real numbers)

**Subject-level (85 subjects, 5 folds):**

| Model | AUC | Accuracy | Precision | Recall | F1 | |
|---|---|---|---|---|---|---|
| LogisticRegression | 0.880 | 0.871 | 0.878 | 0.857 | 0.867 | ← best |
| RandomForest | 0.811 | | | | | |
| XGBoost | 0.809 | | | | | |

**Session-level (116 rows, 85 groups):** LogisticRegression AUC 0.809,
RandomForest 0.771, XGBoost 0.744.

**Where the improvement came from (honest attribution):**

| Setup | LogReg AUC |
|---|---|
| Old features, no scaling (his original) | 0.60 |
| + feature scaling | 0.75 |
| + new features (hand asymmetry, sample entropy, pauses) | 0.81 |
| + subject-level aggregation (**final**) | **0.88** |

**Threshold sweep (XGBoost, subject-level):**

| Threshold | Precision | Recall | F1 | |
|---|---|---|---|---|
| 0.3 | 0.654 | 0.810 | 0.723 | ← catches 81% of patients |
| 0.4 | 0.717 | 0.786 | 0.750 | |
| 0.5 | 0.727 | 0.762 | 0.744 | |
| 0.6 | 0.750 | 0.714 | 0.732 | |

**Context:** the original number was ~70% accuracy / ~0.74 AUC. Published
research on this data (Giancardo et al., 2016) reported ~0.81 AUC — so a
subject-level ~0.88 is excellent, and it was earned with no data leakage
(patients and controls come from the same MIT recording setup, split by person).
