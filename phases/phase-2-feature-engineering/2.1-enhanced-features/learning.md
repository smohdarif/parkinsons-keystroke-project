# Learning — Every Term in Plain English

This page explains all the ideas behind the enhanced features, one at a time,
with everyday analogies. No prior maths needed.

---

## Feature

A **feature** is a single measurable number that describes something. If you were
describing a person, features might be "height in cm" and "shoe size." Here, each
feature is one number describing how someone types — like "average time a key was
held down." A machine learning model looks at a whole row of these numbers and
makes a guess (Parkinson's or healthy). Better features = better guesses.

---

## Coefficient of variation (CV)

The **coefficient of variation** answers: *"How bumpy is this, compared to how big
it is?"* You get it by dividing the spread by the average.

Analogy: a wobble of 1 cm is huge for a pencil but tiny for a skyscraper. CV puts
the wobble in perspective. A CV of 0.5 means the ups-and-downs are about half the
size of the average. It's great for fairly comparing a fast typist to a slow one,
because it isn't fooled by overall speed.

---

## Skew

**Skew** measures whether a set of numbers is **lopsided**. Imagine a see-saw of
data. If most values pile up on the low side with a long tail stretching to the
high side, it's "skewed." Parkinson's typing can be skewed because most key holds
are normal but a few are unusually long, dragging one side out.

---

## Kurtosis

**Kurtosis** measures whether the data has **fat tails** — lots of extreme,
far-out values. Low kurtosis = everything clusters near the middle, no surprises.
High kurtosis = you get occasional wild outliers. Parkinson's typing tends to
have more of these occasional very-long holds, which shows up as higher kurtosis.

---

## IQR (Interquartile Range)

The **IQR** is the spread of just the **middle 50%** of the numbers. Line all the
values up from smallest to largest, chop off the bottom quarter and the top
quarter, and measure how wide what's left is.

Analogy: it's like judging a diving competition by ignoring the highest and lowest
scores and looking at the middle judges. Because it throws out the extremes, the
IQR gives a robust picture of the "typical" spread that a few weird values can't
distort.

---

## Shannon entropy

**Shannon entropy** is a measure of **disorder or surprise**. Low entropy = very
predictable; high entropy = messy and unpredictable.

Analogy: a deck of cards fresh from the box (sorted) has low entropy — you can
predict the next card. A well-shuffled deck has high entropy. For typing, we chop
the hold times into 10 buckets (a histogram) and measure how spread-out and
disordered they are. A steady, repetitive rhythm scores low; an erratic one scores
high.

---

## Sample entropy (and why the old one was broken)

**Sample entropy (SampEn)** is a more specific kind of entropy. Instead of just
asking "how disordered are the values?", it asks: *"Do short patterns in the rhythm
repeat?"* It takes a short run of the timing, then looks through the rest of the
recording to see how often that same little pattern shows up again.

- **Regular typists** repeat their patterns a lot -> **low** sample entropy.
- **Parkinson's disrupts** this repetition -> **higher** sample entropy.

**Why the old one was broken:** the previous `sample_entropy()` function did *not*
actually measure any of this. It simply returned the **standard deviation** — a
plain measure of spread — and wore the name "sample entropy" as a disguise. That's
like a bathroom scale that always shows your height instead of your weight: it
gives you *a* number, but not the one you asked for, so the model learned nothing
useful from it. The fixed version does the real pattern-matching.

**Proof the fix works** (from our test run):

```
SampEn on a regular signal    : 0.278
SampEn on an irregular signal : 2.307   <-- correctly higher for erratic input
```

The irregular signal scores much higher, exactly as it should.

---

## Left/right-hand asymmetry — why it's the STAR feature

We compute the typing stats separately for the **left hand** and the **right
hand**, then measure how far apart they are. That gap is the **asymmetry**.

Here's the crucial biology: **Parkinson's disease usually begins on ONE side of
the body.** One hand starts to slow down or shake before the other. So the two
hands **de-synchronise** — their timing drifts apart.

- A **healthy** person types roughly the same with both hands -> asymmetry near 0
  (typically 0.0 to 0.03).
- A **patient** is often lop-sided -> a bigger asymmetry number.

This single idea is what made the original 2016 neuroQWERTY research paper work.
It's the most powerful signal in the whole dataset — which is why we call it the
star feature.

**Worked example:** left-hand average hold = 0.150 s, right-hand average = 0.120 s:

```
asymmetry = | 0.150 - 0.120 | / ( 0.150 + 0.120 ) = 0.030 / 0.270 = 0.111
```

That's an 11% imbalance between the hands — much higher than a healthy typist's
near-zero.

---

## Merging tables on a shared column

We had two separate tables: the **old** feature table and the **new** feature
table. Each table has a column called `filename`. **Merging** means lining the two
tables up side by side by matching rows that share the same `filename`.

Analogy: imagine two spreadsheets — one with students' names and grades, another
with the same students' names and attendance. You "merge on name" to get one
spreadsheet with grades *and* attendance next to each student. Here we merge on
`filename` so each person's old features and new features end up in the same row,
with nothing lost.
