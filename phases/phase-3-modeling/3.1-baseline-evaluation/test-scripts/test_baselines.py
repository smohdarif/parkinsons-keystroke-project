"""
Runnable check for the Baseline Modeling & Evaluation module.

Plain asserts + prints (no pytest). Run from the PROJECT ROOT:

    python3 phases/phase-3-modeling/3.1-baseline-evaluation/test-scripts/test_baselines.py

What it does:
  1. Loads the two enhanced CSVs from Phase 2 and combines them.
  2. Builds the SUBJECT-level table (group by pID, average features, keep the
     first label per person).
  3. Runs a GroupKFold(5) pipeline of StandardScaler + LogisticRegression
     (class_weight='balanced'), collecting out-of-fold probabilities.
  4. Asserts the pooled subject-level AUC >= 0.80.
  5. Verifies no patient ID (pID) appears in both train and test in any fold.
  6. Prints the AUC and PASS / FAIL.

If the enhanced CSVs are missing, it prints a SKIP message and exits cleanly.
"""

import os
import sys

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import GroupKFold
from sklearn.metrics import roc_auc_score

CS1 = "data/processed/cs1_enhanced_features.csv"
CS2 = "data/processed/cs2_enhanced_features.csv"
AUC_FLOOR = 0.80


def main():
    # --- Handle missing input files gracefully ---
    if not (os.path.exists(CS1) and os.path.exists(CS2)):
        print("SKIP: enhanced CSVs not found.")
        print(f"       expected: {CS1}")
        print(f"       expected: {CS2}")
        print("       Run the Phase 2 feature-engineering step first, and run")
        print("       this test from the project root.")
        return

    # --- 1. Load + combine ---
    df1 = pd.read_csv(CS1)
    df2 = pd.read_csv(CS2)
    session_df = pd.concat([df1, df2], axis=0).reset_index(drop=True)
    print(f"Loaded {len(session_df)} session rows "
          f"({len(df1)} from CS1 + {len(df2)} from CS2).")

    exclude_cols = ["pID", "filename", "gt", "label"]
    feature_cols = [
        c for c in session_df.columns
        if c not in exclude_cols and pd.api.types.is_numeric_dtype(session_df[c])
    ]
    session_df[feature_cols] = session_df[feature_cols].fillna(0)

    # --- 2. Subject-level table: mean features, first label per person ---
    agg = session_df.groupby("pID")[feature_cols].mean()
    lab = session_df.groupby("pID")["label"].first()
    subject_df = agg.copy()
    subject_df["label"] = lab
    subject_df = subject_df.reset_index()
    print(f"Built subject-level table: {len(subject_df)} subjects "
          f"(one row per person).")

    X = subject_df[feature_cols].values
    y = subject_df["label"].values
    groups = subject_df["pID"].values

    # --- 3. GroupKFold(5) pipeline, out-of-fold probabilities ---
    gkf = GroupKFold(n_splits=5)
    oof_prob = np.zeros(len(y))
    no_leakage = True

    for fold, (tr, te) in enumerate(gkf.split(X, y, groups), start=1):
        # 5. leakage check: train and test patient IDs must not overlap
        overlap = set(groups[tr]) & set(groups[te])
        if overlap:
            no_leakage = False
            print(f"  LEAKAGE in fold {fold}: shared pIDs {sorted(overlap)}")

        pipe = Pipeline([
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(
                max_iter=2000, class_weight="balanced", random_state=42)),
        ])
        pipe.fit(X[tr], y[tr])
        oof_prob[te] = pipe.predict_proba(X[te])[:, 1]

    # --- 4. Pooled out-of-fold AUC ---
    auc = roc_auc_score(y, oof_prob)
    print(f"\nSubject-level out-of-fold AUC: {auc:.3f} "
          f"(floor to pass: {AUC_FLOOR})")
    print(f"No patient in both train & test: {no_leakage}")

    # --- 6. Verdict ---
    ok = True
    try:
        assert no_leakage, "a patient appeared in both train and test"
        assert auc >= AUC_FLOOR, f"AUC {auc:.3f} below floor {AUC_FLOOR}"
    except AssertionError as e:
        ok = False
        print(f"\nFAIL: {e}")

    if ok:
        print("\nPASS: subject-level AUC meets the floor and there is no "
              "patient leakage across folds.")
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
