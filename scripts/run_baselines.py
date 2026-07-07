"""
Baseline evaluation for keystroke-based Parkinson's detection.

Improvements over the first version:
  * Uses the ENHANCED feature set (adds left/right-hand asymmetry, real sample
    entropy, pause stats) built by enhanced_features.py.
  * Evaluates at the SUBJECT level (one prediction per patient), which is how a
    real screening tool would be used and avoids optimistic per-session counts.
  * Every model runs inside a Pipeline with StandardScaler, so Logistic
    Regression is no longer crippled by unscaled features.
  * GroupKFold by patient ID -> the same person never appears in train and test.
  * Reports AUC, accuracy, precision, recall and F1 (recall matters most for a
    medical screen), plus a recall-focused threshold sweep.

Run from the project root:  python3 scripts/run_baselines.py
"""

import os
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import GroupKFold
from sklearn.metrics import (
    roc_auc_score,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
)

warnings.filterwarnings("ignore")

RANDOM_STATE = 42
os.makedirs("results/metrics", exist_ok=True)

try:
    from xgboost import XGBClassifier
    XGB_AVAILABLE = True
except ImportError:
    XGB_AVAILABLE = False

# --- Load enhanced features and combine both cohorts for robust CV ---
df1 = pd.read_csv("data/processed/cs1_enhanced_features.csv")
df2 = pd.read_csv("data/processed/cs2_enhanced_features.csv")
session_df = pd.concat([df1, df2], axis=0).reset_index(drop=True)

exclude_cols = ["pID", "filename", "gt", "label"]
feature_cols = [c for c in session_df.columns if c not in exclude_cols]
# Keep only numeric feature columns and fill any gaps.
feature_cols = [c for c in feature_cols if pd.api.types.is_numeric_dtype(session_df[c])]
session_df[feature_cols] = session_df[feature_cols].fillna(0)


def aggregate_by_subject(df):
    """Average each subject's typing sessions into one row per patient."""
    agg = df.groupby("pID")[feature_cols].mean()
    lab = df.groupby("pID")["label"].first()
    out = agg.copy()
    out["label"] = lab
    out = out.reset_index()
    return out


def build_models():
    models = {
        "LogisticRegression": LogisticRegression(
            random_state=RANDOM_STATE, max_iter=2000, class_weight="balanced"
        ),
        "RandomForest": RandomForestClassifier(
            n_estimators=300, random_state=RANDOM_STATE, class_weight="balanced"
        ),
    }
    if XGB_AVAILABLE:
        models["XGBoost"] = XGBClassifier(
            n_estimators=300,
            random_state=RANDOM_STATE,
            eval_metric="logloss",
            scale_pos_weight=1.5,
        )
    return models


def cross_validate(df, groups_col, level):
    """GroupKFold CV. Predictions are pooled across folds, then scored once."""
    X = df[feature_cols].values
    y = df["label"].values
    groups = df[groups_col].values
    n_splits = min(5, len(np.unique(groups)))
    gkf = GroupKFold(n_splits=n_splits)

    print(f"\n=== {level}-level evaluation "
          f"({len(df)} rows, {len(np.unique(groups))} groups, {n_splits} folds) ===")

    summary = []
    for name, clf in build_models().items():
        oof_prob = np.zeros(len(y))
        oof_pred = np.zeros(len(y))
        for tr, te in gkf.split(X, y, groups):
            pipe = Pipeline([("scaler", StandardScaler()), ("clf", clf)])
            pipe.fit(X[tr], y[tr])
            oof_prob[te] = pipe.predict_proba(X[te])[:, 1]
            oof_pred[te] = pipe.predict(X[te])

        row = {
            "Level": level,
            "Model": name,
            "ROC_AUC": roc_auc_score(y, oof_prob),
            "Accuracy": accuracy_score(y, oof_pred),
            "Precision": precision_score(y, oof_pred, zero_division=0),
            "Recall": recall_score(y, oof_pred, zero_division=0),
            "F1": f1_score(y, oof_pred, zero_division=0),
        }
        summary.append(row)
        print(f"{name:20s} AUC={row['ROC_AUC']:.3f}  Acc={row['Accuracy']:.3f}  "
              f"Prec={row['Precision']:.3f}  Rec={row['Recall']:.3f}  F1={row['F1']:.3f}")

    return summary, X, y, groups, gkf


def recall_threshold_sweep(X, y, groups, gkf):
    """Show how a lower decision threshold trades precision for recall.

    Uses the best model (XGBoost if available, else RandomForest) at
    subject level -- for a screening tool, missing a patient is worse than a
    false alarm, so we usually want a threshold below 0.5.
    """
    name = "XGBoost" if XGB_AVAILABLE else "RandomForest"
    clf = build_models()[name]
    oof_prob = np.zeros(len(y))
    for tr, te in gkf.split(X, y, groups):
        pipe = Pipeline([("scaler", StandardScaler()), ("clf", clf)])
        pipe.fit(X[tr], y[tr])
        oof_prob[te] = pipe.predict_proba(X[te])[:, 1]

    print(f"\n=== Threshold sweep ({name}, subject-level) ===")
    print("thresh   precision  recall   f1")
    for t in [0.3, 0.4, 0.5, 0.6]:
        pred = (oof_prob >= t).astype(int)
        print(f"  {t:.1f}     {precision_score(y, pred, zero_division=0):.3f}"
              f"      {recall_score(y, pred, zero_division=0):.3f}"
              f"    {f1_score(y, pred, zero_division=0):.3f}")


if __name__ == "__main__":
    all_summary = []

    # Session-level (kept for comparison with his original numbers).
    s_sess, *_ = cross_validate(session_df, "pID", "Session")
    all_summary += s_sess

    # Subject-level (the number to trust and report).
    subject_df = aggregate_by_subject(session_df)
    s_subj, X, y, groups, gkf = cross_validate(subject_df, "pID", "Subject")
    all_summary += s_subj

    recall_threshold_sweep(X, y, groups, gkf)

    out = pd.DataFrame(all_summary)
    out.to_csv("results/metrics/model_performance_cv.csv", index=False)
    print("\nSaved -> results/metrics/model_performance_cv.csv")
