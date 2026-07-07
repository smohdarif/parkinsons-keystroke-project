# DLD — Detailed-Level Design
### Module 0.1: Environment & Data Setup

> **What is a DLD?** A "Detailed-Level Design" is the zoomed-in blueprint. Where the
> HLD showed the subway map, the DLD gives the exact street addresses — the precise
> tool names, install commands, folder paths, and how to run each script.

---

## 1. Python dependencies (the software tools we install)

A **dependency** is a helper program our code relies on. Ours are:

| Tool | What it does (plain English) |
|------|------------------------------|
| `pandas` | Works with tables of data, like a super-powered spreadsheet. |
| `numpy` | Does fast math on big lists of numbers. |
| `scipy` | Extra science and statistics math built on top of numpy. |
| `scikit-learn` | The main "machine learning" toolbox — training and scoring models. (Imported in code as `sklearn`.) |
| `statsmodels` | Statistics tools for measuring and testing relationships in data. |
| `xgboost` | A powerful, popular model that often wins at this kind of task. |

---

## 2. How to install them (pip)

**pip** is Python's "app store" — a command that downloads and installs tools.
Run this once from the project root:

```bash
pip3 install pandas numpy scipy scikit-learn statsmodels xgboost
```

> **Note:** `xgboost` sometimes does not install automatically with the others. If
> the verify script says it is missing, install it on its own:
> `pip3 install xgboost`

---

## 3. Data directories and ground-truth files

All paths below are relative to the **project root**.

| What | Path |
|------|------|
| Dataset 1 folder (CS1PD) | `data/neuroQWERTY(raw downloaded data from kaggle)/MIT-CS1PD/` |
| Dataset 1 typing files | `.../MIT-CS1PD/data_MIT-CS1PD/` |
| Dataset 1 answer key | `.../MIT-CS1PD/GT_DataPD_MIT-CS1PD.csv` |
| Dataset 2 folder (CS2PD) | `data/neuroQWERTY(raw downloaded data from kaggle)/MIT-CS2PD/` |
| Dataset 2 typing files | `.../MIT-CS2PD/data_MIT-CS2PD/` |
| Dataset 2 answer key | `.../MIT-CS2PD/GT_DataPD_MIT-CS2PD.csv` |

A **ground-truth file** (the `GT_...csv` files) is the "answer key": for each person
it records whether they really have Parkinson's. Models are graded against it.

---

## 4. How to run each script (ALWAYS from the project root)

Scripts use paths like `data/...`, which only work if you are standing in the top
folder. So you must first move into the project root, then run:

```bash
# Move into the project root (do this once per terminal session)
cd /Users/arifshaikh/Documents/GitHub/parkinsons-keystroke-project

# Example: run the feature-extraction script
python3 scripts/enhanced_features.py

# Run the setup checker for THIS module
python3 phases/phase-0-setup/0.1-environment-and-data/test-scripts/verify_setup.py
```

> **The #1 gotcha:** if you `cd` into the `scripts/` folder and run the script from
> there, the `data/...` paths break and everything fails. Always run from the root.

---

## 5. Pseudo Logic

Plain-English numbered steps for setting up and verifying the environment. (Real code
would follow these steps; this is the "thinking" written out first.)

**Setting up:**
1. Make sure Python 3 is installed (type `python3 --version` — it should print a
   version number).
2. Open a terminal and move into the project root folder with `cd`.
3. Install the six tools with the single `pip3 install ...` command above.
4. If `xgboost` fails, install it separately.

**Verifying:**
5. Try to import each of the six tools one at a time.
6. For each one, remember whether it succeeded or failed; collect the failures in a list.
7. Check that the two dataset folders (`MIT-CS1PD`, `MIT-CS2PD`) exist.
8. Check that the two answer-key CSV files exist.
9. Collect everything that is missing into a list.
10. If nothing is missing, print **PASS**. Otherwise print **FAIL** and list exactly
    what is missing so the user knows what to fix.
