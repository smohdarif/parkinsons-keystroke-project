import pandas as pd
import numpy as np
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, accuracy_score, precision_score, recall_score, f1_score
from sklearn.feature_selection import mutual_info_classif, f_classif
from scipy.stats import ks_2samp
import xgboost as xgb

# Setup
random_state = 42
os.makedirs('results/metrics/', exist_ok=True)

# 1. Load Data
cs1 = pd.read_csv('data/processed/cs1_advanced_features.csv')
cs2 = pd.read_csv('data/processed/cs2_advanced_features.csv')

# Exclude list for Leakage Audit
leakage_cols = ["label", "gt", "pID", "file", "filename", "file_1", "file_2", "nqScore", "updrs108"]
features = [c for c in cs1.columns if c not in leakage_cols]

print(f"--- Dataset Audit ---")
print(f"CS1 Shape: {cs1.shape}, CS2 Shape: {cs2.shape}")
print(f"CS1 Balance:\n{cs1['label'].value_counts()}")
print(f"CS2 Balance:\n{cs2['label'].value_counts()}")
print(f"Missing Values CS1: {cs1.isnull().sum().sum()}, CS2: {cs2.isnull().sum().sum()}")

# 3. Feature Quality Audit
audit_data = []
for f in features:
    audit_data.append({
        'feature': f,
        'variance': cs1[f].var(),
        'mi': mutual_info_classif(cs1[features].fillna(0), cs1['label'], random_state=random_state)[features.index(f)],
        'correlation': cs1[f].corr(cs1['label']),
        'missing_pct': cs1[f].isnull().mean(),
        'unique_count': cs1[f].nunique()
    })
pd.DataFrame(audit_data).to_csv('results/feature_audit.csv', index=False)

# 5. Dataset Shift Analysis
shift_data = []
for f in features:
    ks_stat, ks_p = ks_2samp(cs1[f], cs2[f])
    shift_data.append({'feature': f, 'ks_stat': ks_stat, 'ks_p': ks_p})
pd.DataFrame(shift_data).to_csv('results/dataset_shift.csv', index=False)

# 6 & 7 & 9. Generalization, Overfit, and Error Analysis (Logic placeholder for actual implementation)
print("\n--- Running Generalization and Error Analysis ---")
models = {
    'LogisticRegression': LogisticRegression(random_state=random_state, max_iter=2000),
    'RandomForest': RandomForestClassifier(random_state=random_state),
    'XGBoost': xgb.XGBClassifier(random_state=random_state, eval_metric='logloss')
}

for name, model in models.items():
    # CS1 -> CS2
    model.fit(cs1[features], cs1['label'])
    y_pred_cs2 = model.predict(cs2[features])
    auc_cs2 = roc_auc_score(cs2['label'], model.predict_proba(cs2[features])[:, 1])
    print(f"{name} (CS1->CS2) | AUC: {auc_cs2:.4f} | Acc: {accuracy_score(cs2['label'], y_pred_cs2):.4f}")

    # Training check for Overfit
    y_pred_cs1 = model.predict(cs1[features])
    print(f"{name} (Train CS1) | Acc: {accuracy_score(cs1['label'], y_pred_cs1):.4f}")

print("\nAudit Complete. Check results/ for detailed CSVs.")
