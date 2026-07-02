import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupKFold
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score, accuracy_score
import os

try:
    from xgboost import XGBClassifier
    XGB_AVAILABLE = True
except ImportError:
    XGB_AVAILABLE = False

random_state = 42
os.makedirs('results/figures/', exist_ok=True)
os.makedirs('results/metrics/', exist_ok=True)

# Load and combine data for robust cross-validation
df1 = pd.read_csv('data/processed/cs1_features.csv')
df2 = pd.read_csv('data/processed/cs2_features.csv')
train_df = pd.concat([df1, df2], axis=0).reset_index(drop=True)

# Feature selection
exclude_cols = ['pID', 'filename', 'gt', 'label']
features = [c for c in train_df.columns if c not in exclude_cols]

X = train_df[features]
y = train_df['label']
groups = train_df['pID']

# Baseline Models with balanced class weights
models = {
    'LogisticRegression': LogisticRegression(random_state=random_state, max_iter=1000, class_weight='balanced'),
    'RandomForest': RandomForestClassifier(random_state=random_state, class_weight='balanced'),
}
if XGB_AVAILABLE:
    # Scale_pos_weight is the XGBoost equivalent of class_weight='balanced'
    # Based on 3:1 ratio, approx weight is 3
    models['XGBoost'] = XGBClassifier(random_state=random_state, eval_metric='logloss', scale_pos_weight=3)

gkf = GroupKFold(n_splits=5)
metrics_summary = []

for name, model in models.items():
    fold_auc = []
    fold_acc = []

    print(f"--- Running CV for {name} ---")

    for train_idx, test_idx in gkf.split(X, y, groups=groups):
        X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
        y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

        model.fit(X_train, y_train)

        y_prob = model.predict_proba(X_test)[:, 1]
        y_pred = model.predict(X_test)

        fold_auc.append(roc_auc_score(y_test, y_prob))
        fold_acc.append(accuracy_score(y_test, y_pred))

    metrics_summary.append({
        'Model': name,
        'Mean_Accuracy': np.mean(fold_acc),
        'Mean_ROC_AUC': np.mean(fold_auc)
    })
    print(f"{name} - Mean AUC: {np.mean(fold_auc):.3f}, Mean Acc: {np.mean(fold_acc):.3f}")

# Save metrics summary
pd.DataFrame(metrics_summary).to_csv('results/metrics/model_performance_cv.csv', index=False)
print("Model performance metrics saved to results/metrics/model_performance_cv.csv")
