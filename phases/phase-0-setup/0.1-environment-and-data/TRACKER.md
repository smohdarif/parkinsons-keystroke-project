# Tracker — Environment & Data Setup
### Module 0.1

Status key: ✅ Done · ⚠️ Partial · 🔲 Planned

| Item | Status | Notes |
|------|--------|-------|
| Documentation (PRD, HLD, DLD, learning) | ✅ Done | Written in beginner-friendly language. |
| Verify script (`verify_setup.py`) | ✅ Done | Checks imports + data folders + ground-truth files; prints PASS/FAIL. |
| Test cases documented (`test-cases.md`) | ✅ Done | 11 checks, T1–T11. |
| Python 3 installed | ⚠️ Partial | Assumed present; confirm with `python3 --version`. |
| Core packages installed (pandas, numpy, scipy, sklearn, statsmodels) | ⚠️ Partial | Confirm by running the verify script. |
| `xgboost` installed | ⚠️ Partial | May need a separate `pip3 install xgboost`. |
| MIT-CS1PD data folder present | ✅ Done | `data/neuroQWERTY(raw downloaded data from kaggle)/MIT-CS1PD/` confirmed. |
| MIT-CS2PD data folder present | ✅ Done | `data/neuroQWERTY(raw downloaded data from kaggle)/MIT-CS2PD/` confirmed. |
| Ground-truth CSVs present | ✅ Done | Both `GT_DataPD_...csv` files confirmed. |
| Full PASS from verify script on a fresh machine | 🔲 Planned | Depends on packages being installed. |

---

**Changelog**

- 2026-07-07 — Created Module 0.1 setup documentation and `verify_setup.py`; confirmed both MIT datasets and ground-truth files are present.
