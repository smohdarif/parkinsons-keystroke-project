# Learning — Concepts in Plain English
### Module 0.1: Environment & Data Setup

This page explains, with everyday analogies, every technical idea you meet while
setting up this project. No prior knowledge needed.

---

## What is a "package"?

A **package** is a bundle of ready-made code that someone else wrote and shared, so
you don't have to build it yourself. Think of it like a boxed cake mix: instead of
milling your own flour, you grab a package that already does a hard job for you.
`pandas` and `numpy` are packages.

## What is a "virtual environment"?

Imagine every project gets its own **separate toolbox** instead of throwing all tools
into one giant shared drawer. A **virtual environment** is that separate toolbox for
one project. It keeps this project's package versions from clashing with another
project's — so upgrading a tool here can't accidentally break something over there.
It's optional but tidy; many people use one per project.

## The specific tools we use

- **pandas** — a super-powered spreadsheet inside your code. It holds data in
  labelled rows and columns and lets you slice, filter, and combine it easily.
- **numpy** — a fast calculator for huge lists of numbers. If pandas is the
  spreadsheet, numpy is the lightning-fast math engine underneath.
- **scipy** — an extra science kit built on numpy: statistics, signal math, and more.
- **scikit-learn** (written as `sklearn` in code) — the main **machine learning**
  toolbox. Machine learning means teaching a computer to spot patterns from examples
  instead of hand-writing every rule. scikit-learn provides the ready-made "learners."
- **statsmodels** — tools for classic statistics: measuring and testing how numbers
  relate to each other.
- **xgboost** — a particularly strong "learner" that combines many small, simple
  guessers into one powerful team. It frequently gives the best scores on tabular
  (spreadsheet-style) data like ours.

## What is a "dataset"?

A **dataset** is simply a collection of data gathered for a purpose. Ours are
recordings of people typing — specifically the *timing* of their key presses. We have
two: **CS1PD** (62 typing files from 31 people) and **CS2PD** (54 files from 54
people). Think of a dataset as a big folder full of filled-in worksheets.

## What is a "ground-truth" file?

**Ground truth** is the trusted, correct answer. Our ground-truth files
(`GT_DataPD_MIT-CS1PD.csv` and `GT_DataPD_MIT-CS2PD.csv`) are the **answer keys**:
for each person they record whether that person truly has Parkinson's. When we test
the computer's guesses, we compare them against this answer key — just like a teacher
grades your test against the official answer sheet.

## What does "reproducible" mean?

Something is **reproducible** when anyone can follow the same steps and get the same
result — every time, on any computer. It's the difference between a written recipe
(anyone can bake the same cake) and "grandma just knows" (only works when grandma is
there). This whole setup module exists to make the project reproducible: same tools,
same data, same place, same outcome.

## Why we skip the IKDD "healthy" dataset

There's a third dataset in the project (IKDD "healthy") that we deliberately **do not
use**. Its typing timestamps were **synthesized** — made up by a computer rather than
recorded from real typing. If we mixed it in, the model could cheat by learning to
spot *which dataset* a sample came from instead of learning the actual disease. That
sneaky cheating is called **data leakage**, and it makes scores look great while being
worthless in the real world. Leaving IKDD out keeps our evaluation honest.
