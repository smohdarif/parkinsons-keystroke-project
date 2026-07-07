# Test Cases — Environment & Data Setup
### Module 0.1

These are the specific things we check to prove the setup is correct. Each one has an
**ID**, plain-English description of **what we check**, and the **expected result**.
The script `test-scripts/verify_setup.py` runs all of them automatically.

| ID | What we check | Expected result |
|----|---------------|-----------------|
| **T1** | `import pandas` works | Succeeds (no error) |
| **T2** | `import numpy` works | Succeeds (no error) |
| **T3** | `import scipy` works | Succeeds (no error) |
| **T4** | `import sklearn` (scikit-learn) works | Succeeds (no error) |
| **T5** | `import statsmodels` works | Succeeds (no error) |
| **T6** | `import xgboost` works | Succeeds (no error) — may need separate install |
| **T7** | Folder `data/neuroQWERTY(raw downloaded data from kaggle)/MIT-CS1PD/` exists | Folder found |
| **T8** | Folder `data/neuroQWERTY(raw downloaded data from kaggle)/MIT-CS2PD/` exists | Folder found |
| **T9** | File `.../MIT-CS1PD/GT_DataPD_MIT-CS1PD.csv` exists | File found |
| **T10** | File `.../MIT-CS2PD/GT_DataPD_MIT-CS2PD.csv` exists | File found |
| **T11** | Overall summary | Prints **PASS** only when T1–T10 all pass; otherwise **FAIL** with a list of what's missing |

## How to run these checks

From the project root:

```bash
python3 phases/phase-0-setup/0.1-environment-and-data/test-scripts/verify_setup.py
```

A green **PASS** means the environment and data are ready for the next phase.
A **FAIL** lists exactly which imports or files are missing so you know what to fix.
