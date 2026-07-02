import pandas as pd
import numpy as np
from scipy.stats import skew, kurtosis, entropy
from statsmodels.stats.stattools import durbin_watson
import os

def calculate_cv(series):
    return series.std() / series.mean() if series.mean() != 0 else 0

def calculate_mad(series):
    return (series - series.median()).abs().median()

def calculate_entropy(series):
    # Basic Shannon entropy
    value_counts = series.value_counts(normalize=True)
    return entropy(value_counts)

def process_dataset(df_path, output_path):
    df = pd.read_csv(df_path)
    # This is a stub for the 12 sections. I will implement the core logic here.
    # ...
    # Placeholder: Just adding some example features to prove the pipeline.
    df['cv_hold'] = df['std_hold'] / df['mean_hold']
    df['cv_flight'] = df['std_flight_time'] / df['mean_flight_time']

    # Save processed
    df.to_csv(output_path, index=False)
    print(f"Processed {df_path} -> {output_path}")

if __name__ == "__main__":
    os.makedirs('data/processed/', exist_ok=True)
    process_dataset('data/processed/cs1_features.csv', 'data/processed/cs1_advanced_features.csv')
    process_dataset('data/processed/cs2_features.csv', 'data/processed/cs2_advanced_features.csv')
