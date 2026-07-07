# PRD — Product Requirements Document
### Module 0.1: Environment & Data Setup

> **What is a PRD?** A "Product Requirements Document" is the very first thing you
> write before building something. It answers three simple questions: *What problem
> are we solving? What must the finished thing do? How will we know it's done?*
> Think of it like the recipe card you write **before** you start cooking.

---

## 1. The Problem

Before anyone can train a computer to spot Parkinson's from typing, two boring-but-
essential things have to be true:

1. The **software tools** the project needs (little helper programs) must be
   installed on the computer.
2. The **data** (the typing files and the answer key that says who has Parkinson's)
   must be sitting in the right folders where the scripts expect to find them.

If either of those is missing, every other part of the project fails immediately —
like trying to bake a cake with no oven and no flour.

This module makes the project **reproducible**: that means *anyone*, on *any*
computer, can follow the steps and get the exact same thing running. No guessing,
no "well, it worked on my laptop."

---

## 2. Goals

- **G1** — Get all required software tools installed with one clear command.
- **G2** — Confirm the two typing datasets and their two answer-key files are
  present and in the correct folders.
- **G3** — Provide a single script anyone can run that checks everything at once
  and says a clear **PASS** or **FAIL**.
- **G4** — Write it all down so plainly that a beginner could do it unaided.

---

## 3. Requirements

| ID | Requirement (what must be true) |
|----|----------------------------------|
| **R1** | Python 3 must be installed and usable from the command line. |
| **R2** | These six software tools must import without error: `pandas`, `numpy`, `scipy`, `scikit-learn`, `statsmodels`, `xgboost`. |
| **R3** | The folder `data/neuroQWERTY(raw downloaded data from kaggle)/MIT-CS1PD/` must exist (the first dataset: 62 typing files from 31 people). |
| **R4** | The folder `data/neuroQWERTY(raw downloaded data from kaggle)/MIT-CS2PD/` must exist (the second dataset: 54 typing files from 54 people). |
| **R5** | The answer-key file `GT_DataPD_MIT-CS1PD.csv` must exist inside the CS1PD folder. |
| **R6** | The answer-key file `GT_DataPD_MIT-CS2PD.csv` must exist inside the CS2PD folder. |
| **R7** | Every script must be run from the **project root** folder (the top folder), e.g. `python3 scripts/enhanced_features.py`. |
| **R8** | A verification script must exist that checks R2–R6 and prints a clear PASS/FAIL summary. |

---

## 4. In Scope

- Installing the Python software tools listed in R2.
- Confirming the two **MIT neuroQWERTY** datasets and their answer keys are present.
- A runnable check script (`test-scripts/verify_setup.py`).

## 5. Out of Scope

- Actually building features or training models (that happens in later phases).
- The **IKDD "healthy" dataset** that also lives in the project. It is deliberately
  **not used** for the honest evaluation, because its keystroke timestamps were
  *synthesized* (made up by a computer, not really typed). Mixing it in would cause
  **data leakage** — the model could cheat by spotting which dataset a sample came
  from instead of learning the disease. So we leave it out.
- Downloading the data from Kaggle (assumed already downloaded).

---

## 6. Definition of Done

A checklist. When every box is ticked, this module is finished:

- [ ] Python 3 runs from the command line.
- [ ] `pandas`, `numpy`, `scipy`, `scikit-learn`, `statsmodels`, `xgboost` all import.
- [ ] The `MIT-CS1PD/` and `MIT-CS2PD/` data folders exist.
- [ ] Both ground-truth files (`GT_DataPD_MIT-CS1PD.csv`, `GT_DataPD_MIT-CS2PD.csv`) exist.
- [ ] `python3 phases/phase-0-setup/0.1-environment-and-data/test-scripts/verify_setup.py`
      prints **PASS**.
- [ ] A new person could follow this documentation and reach PASS without help.
