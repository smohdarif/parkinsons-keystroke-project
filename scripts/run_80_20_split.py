import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score, accuracy_score
from sklearn.model_selection import train_test_split
import os

# Setup
random_state = 42
os.makedirs('results/metrics/', exist_ok=True)

try:
    from xgboost import XGBClassifier
    XGB_AVAILABLE = True
except ImportError:
    XGB_AVAILABLE = False

# Load data
cs1 = pd.read_csv('data/processed/cs1_features.csv')
cs2 = pd.read_csv('data/processed/cs2_features.csv')

exclude_cols = ['pID', 'filename', 'gt', 'label']
features = [c for c in cs1.columns if c not in exclude_cols]

def get_models():
    models = {
        'LogisticRegression': LogisticRegression(random_state=random_state, max_iter=1000),
        'RandomForest': RandomForestClassifier(random_state=random_state),
    }
    if XGB_AVAILABLE:
        models['XGBoost'] = XGBClassifier(random_state=random_state, eval_metric='logloss')
    return models

def evaluate_split(df, dataset_name, models):
    X = df[features]
    y = df['label']
    # User requested: Train on 20%, test on 80%
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.8, random_state=random_state)

    results = []
    for name, model in models.items():
        model.fit(X_train, y_train)
        y_prob = model.predict_proba(X_test)[:, 1]
        auc = roc_auc_score(y_test, y_prob)
        acc = accuracy_score(y_test, model.predict(X_test))
        results.append({'Dataset': dataset_name, 'Model': name, 'Accuracy': acc, 'ROC_AUC': auc})
    return results

# Perform 80/20 splits
split_results = []
models = get_models()

split_results.extend(evaluate_split(cs1, 'CS1PD', models))
split_results.extend(evaluate_split(cs2, 'CS2PD', models))

# Save and Rank
results_df = pd.DataFrame(split_results)
results_df.to_csv('results/metrics/split_80_20_performance.csv', index=False)

# Ranking
ranking = results_df.groupby('Model')[['Accuracy', 'ROC_AUC']].mean().sort_values(by='ROC_AUC', ascending=False)
ranking.to_csv('results/metrics/model_ranking_80_20.csv')

print("80/20 split performance saved.")
print("\nModel Ranking (by mean ROC_AUC):")
print(ranking)
