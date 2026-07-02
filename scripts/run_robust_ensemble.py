import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.svm import SVC
from sklearn.preprocessing import RobustScaler
from xgboost import XGBClassifier
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline
from sklearn.model_selection import GroupShuffleSplit, RandomizedSearchCV
from sklearn.feature_selection import RFE
from sklearn.metrics import f1_score

# Load data
df = pd.read_csv('data/processed/master_dataset.csv')
X = df.drop(columns=['label', 'subject_id']).fillna(0)
y = df['label']
groups = df['subject_id']

# Models
rf = RandomForestClassifier(n_estimators=200, random_state=42)
xgb = XGBClassifier(random_state=42, eval_metric='logloss')
svm = SVC(probability=True, kernel='rbf', random_state=42)

# Ensemble
ensemble = VotingClassifier(
    estimators=[('rf', rf), ('xgb', xgb), ('svm', svm)],
    voting='soft'
)

# Pipeline
pipeline = ImbPipeline([
    ('scaler', RobustScaler()),
    ('smote', SMOTE(random_state=42)),
    ('rfe', RFE(estimator=RandomForestClassifier(random_state=42), n_features_to_select=5)),
    ('model', ensemble)
])

# Split into train/test based on subjects
gss = GroupShuffleSplit(n_splits=1, train_size=0.8, random_state=42)
train_idx, test_idx = next(gss.split(X, y, groups=groups))
X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

# Train
pipeline.fit(X_train, y_train)

# Predict
y_pred = pipeline.predict(X_test)

# Evaluation
f1 = f1_score(y_test, y_pred)
print(f'Test F1-Score (GroupShuffleSplit): {f1:.4f}')
