import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score, accuracy_score
import os

# Setup
random_state = 42

# Load data (using advanced features)
train_df = pd.read_csv('data/processed/cs1_advanced_features.csv')
test_df = pd.read_csv('data/processed/cs2_advanced_features.csv')

# Drop file/meta columns - CRITICAL: Exclude all identifiers and leakage sources
exclude_cols = [
    "label",
    "gt",
    "pID",
    "file",
    "filename"
]
features = [c for c in train_df.columns if c not in exclude_cols]
print("Features used for training:", features)

X_train = train_df[features]
y_train = train_df['label']
X_test = test_df[features]
y_test = test_df['label']

# Models
try:
    from xgboost import XGBClassifier
    models = {
        'LogisticRegression': LogisticRegression(random_state=random_state, max_iter=2000),
        'RandomForest': RandomForestClassifier(random_state=random_state),
        'XGBoost': XGBClassifier(random_state=random_state, eval_metric='logloss')
    }
except ImportError:
    models = {
        'LogisticRegression': LogisticRegression(random_state=random_state, max_iter=2000),
        'RandomForest': RandomForestClassifier(random_state=random_state)
    }

# Train and Evaluate (Bidirectional Cross-Dataset Validation)
def run_validation(train_df, test_df, direction):
    X_train = train_df[features]
    y_train = train_df['label']
    X_test = test_df[features]
    y_test = test_df['label']

    print(f"\n--- Direction: {direction} ---")
    for name, model in models.items():
        model.fit(X_train, y_train)
        y_prob = model.predict_proba(X_test)[:, 1]
        auc = roc_auc_score(y_test, y_prob)
        acc = accuracy_score(y_test, model.predict(X_test))
        print(f"{name} -> AUC: {auc:.4f}, Accuracy: {acc:.4f}")

run_validation(train_df, test_df, "CS1PD -> CS2PD")
run_validation(test_df, train_df, "CS2PD -> CS1PD")
