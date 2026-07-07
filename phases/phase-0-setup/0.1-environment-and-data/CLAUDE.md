# CLAUDE.md — Onboarding notes for an AI agent
### Module 0.1: Environment & Data Setup

**Purpose of this module.** Get the project reproducibly runnable: install the Python
dependencies and confirm the raw data + ground-truth files are in place. This is the
first stage of the pipeline (raw data → features → models → results); it does not do
any feature extraction or modeling.

## Key paths (all relative to project root)

- Datasets root: `data/neuroQWERTY(raw downloaded data from kaggle)/`
  - `MIT-CS1PD/` — 62 typing files, 31 subjects; typing files in `data_MIT-CS1PD/`
  - `MIT-CS2PD/` — 54 typing files, 54 subjects; typing files in `data_MIT-CS2PD/`
- Ground-truth (answer keys):
  - `.../MIT-CS1PD/GT_DataPD_MIT-CS1PD.csv`
  - `.../MIT-CS2PD/GT_DataPD_MIT-CS2PD.csv`
- Raw-file loader shipped with the dataset: `data/neuroQWERTY(raw downloaded data from kaggle)/nqDataLoader.py`
- This module's docs + checker: `phases/phase-0-setup/0.1-environment-and-data/`

## Dependencies

`pandas`, `numpy`, `scipy`, `scikit-learn` (imported as `sklearn`), `statsmodels`,
`xgboost`. Install: `pip3 install pandas numpy scipy scikit-learn statsmodels xgboost`.

## How to run scripts

Always from the **project root**:

```bash
python3 scripts/enhanced_features.py
python3 phases/phase-0-setup/0.1-environment-and-data/test-scripts/verify_setup.py
```

## Gotchas

- **Scripts MUST be run from the project root.** They use relative paths like
  `data/...` and `sys.path.append` on the dataset folder; running from inside
  `scripts/` breaks those paths.
- **xgboost may need installing separately** — it sometimes doesn't come with the
  others. `pip3 install xgboost` if the verify script reports it missing.
- **Do NOT use the IKDD "healthy" dataset** for the honest evaluation. Its timestamps
  are synthesized, which would cause data leakage. Only the two MIT neuroQWERTY
  datasets are in scope.
- The dataset folder name literally contains parentheses and spaces:
  `neuroQWERTY(raw downloaded data from kaggle)`. Quote paths in the shell.
