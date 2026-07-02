import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GridSearchCV
from sklearn.metrics import roc_auc_score
import os

# Setup
random_state = 42

def add_advanced_features(df):
    df = df.copy()
    # Ratios
    df['ratio_hold_flight'] = df['mean_hold'] / (df['mean_flight_time'] + 1e-6)
    df['ratio_std_hold_flight'] = df['std_hold'] / (df['std_flight_time'] + 1e-6)
    return df

# Load and prepare
train_df = add_advanced_features(pd.read_csv('data/processed/cs1_features.csv'))
test_df = add_advanced_features(pd.read_csv('data/processed/cs2_features.csv'))

exclude_cols = ['pID', 'filename', 'gt', 'label']
features = [c for c in train_df.columns if c not in exclude_cols]

X_train = train_df[features]
y_train = train_df['label']
X_test = test_df[features]
y_test = test_df['label']

# Optimization: GridSearchCV for RandomForest
print("Running GridSearchCV for RandomForest...")
param_grid = {
    'n_estimators': [50, 100, 200],
    'max_depth': [None, 10, 20],
    'min_samples_split': [2, 5, 10]
}
rf = RandomForestClassifier(random_state=random_state)
grid_search = GridSearchCV(rf, param_grid, cv=5, scoring='roc_auc')
grid_search.fit(X_train, y_train)

best_rf = grid_search.best_estimator_
y_prob = best_rf.predict_proba(X_test)[:, 1]
auc = roc_auc_score(y_test, y_prob)

print(f"Best Params: {grid_search.best_params_}")
print(f"Optimized RF Test ROC_AUC: {auc:.4f}")
