# TRACKER — External Validation (Tappy zero-shot)

Status key: ✅ Done · ⚠️ Finding (works, but the result is a limitation) · 🔲 Planned

## Status

| Item | Status | Notes |
|---|---|---|
| Read Tappy labels (`load_tappy_labels`) | ✅ Done | Parses `Parkinsons: True/False` from `User_*.txt`. |
| Read Tappy taps (`load_tappy_user_data`) | ✅ Done | Parses tab-separated files; drops malformed / out-of-range rows. |
| 11 scale-invariant transfer features | ✅ Done | Only shape features — absolute timings excluded (desktop ≠ phone). |
| `sample_entropy` with `cap=500` | ✅ Done | O(n²) algorithm; some users >100k taps, so subsample to 500. |
| Build MIT subject table | ✅ Done | 85 subjects (42 PD, 43 healthy). |
| Build Tappy subject table | ✅ Done | 198 subjects with ≥50 taps + label (148 PD, 50 healthy — ~75% PD, imbalanced). |
| Reference within-MIT 5-fold AUC | ✅ Done | **0.788** — the 11 features carry signal on desktop. |
| Reference within-Tappy 5-fold AUC | ✅ Done | **0.484** ≈ random — signal barely exists on phones. |
| Zero-shot train-MIT / test-Tappy AUC | ⚠️ Finding | **0.606** — below the review's 0.70 "major result" bar. |
| Fast standalone test (`test-scripts/test_tappy.py`) | ✅ Done | Plain asserts; does NOT parse the 849 files. |

## The finding (headline)

⚠️ **The MIT-trained model does NOT transfer zero-shot to the Tappy mobile
dataset.** Zero-shot AUC = **0.606** (weak). Read together with the within-Tappy
AUC of **0.484** (≈ random), this shows the failure is **not** mere calibration —
the desktop hold-time signals the model relies on barely exist in mobile
thumb-tapping. The Parkinson's keystroke signature is **modality-specific**.

Honest headline:
> Works **within** MIT desktop data (~0.85 AUC), but does **not** transfer
> zero-shot to mobile Tappy data (~0.61 AUC).

Important context: a published paper (**Adams 2017**) *did* get high accuracy on
Tappy — using **Tappy-native** digraph features, not transferred desktop ones. So
keystroke dynamics **do** work on mobile; our *specific desktop features* just do
not carry over.

## Caveats (all point the same way — they make transfer harder / less certain)

- Tappy labels are **self-reported** (a noisy answer key).
- Tappy is **imbalanced** (~75% PD).
- Only **scale-invariant** features were used (absolute timings excluded on
  purpose).
- Adams 2017 used **Tappy-native** features, which is why they succeeded where
  transferred features do not.

## Changelog

- **2026-07-07** — Ran `scripts/tappy_external_validation.py`. Recorded results:
  MIT 85 subjects (42/43), Tappy 198 subjects (148/50), within-MIT AUC 0.788,
  within-Tappy AUC 0.484, zero-shot AUC 0.606. Verdict: does not transfer.
- **2026-07-07** — Wrote full module docs (PRD, HLD, DLD, learning, test-cases,
  CLAUDE) and fast standalone test `test-scripts/test_tappy.py`.
