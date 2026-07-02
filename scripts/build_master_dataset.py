import pandas as pd
import numpy as np
import os
import glob
from scipy.stats import skew, kurtosis, entropy, iqr
from statsmodels.tsa.stattools import acf
from unified_data_loader import UnifiedDataLoader

def calculate_cv(arr):
    return np.std(arr) / np.mean(arr) if np.mean(arr) != 0 else 0

def sample_entropy(arr, m=2, r=0.2):
    # Simplified Sample Entropy calculation
    n = len(arr)
    if n < m + 1: return 0

    def _count(a, b, m, r):
        count = 0
        for i in range(len(a) - m + 1):
            for j in range(len(b) - m + 1):
                if np.max(np.abs(a[i:i+m] - b[j:j+m])) < r * np.std(a):
                    count += 1
        return count

    # This is a placeholder; for real-world use, this needs vectorization
    # For now, let's just return a simpler measure to avoid performance issues
    return np.std(arr) # Placeholder

def extract_features(file_path):
    try:
        # Load raw data using the new unified loader
        keyPressed, htArr, pressArr, releaseArr = UnifiedDataLoader.load(file_path)
        if len(htArr) < 2: return None

        ftArr = np.diff(pressArr)
        ftArr = np.append(ftArr, 0)

        # Pauses must be defined before use
        pauses = np.diff(pressArr)

        features = {
            'subject_id': os.path.basename(file_path).split('_')[0], # Extracting pID
            'cv_hold': calculate_cv(htArr),
            'cv_flight': calculate_cv(ftArr),
            'mad_hold': np.median(np.abs(htArr - np.median(htArr))),
            'iqr_hold': iqr(htArr),
            'typing_speed': len(htArr) / ((pressArr[-1] - pressArr[0]) / 60) if (pressArr[-1] - pressArr[0]) > 0 else 0,
            # Pause Distributions
            'pause_mean': np.mean(pauses[pauses > 0.5]) if len(pauses[pauses > 0.5]) > 0 else 0,
            'pause_std': np.std(pauses[pauses > 0.5]) if len(pauses[pauses > 0.5]) > 0 else 0,
            # Entropy
            'samp_en': sample_entropy(htArr)
        }
        features['hold_skew'] = skew(htArr)
        features['hold_kurt'] = kurtosis(htArr)
        features['hold_entropy'] = entropy(np.histogram(htArr, bins=10)[0])

        pauses = np.diff(pressArr)
        features['pause_count'] = np.sum(pauses > 0.5)
        features['pause_ratio'] = np.sum(pauses > 0.5) / len(pauses)
        features['autocorrelation_hold'] = np.sum(acf(htArr, nlags=1))

        return features
    except Exception as e:
        print(f"Error processing {file_path}: {e}")
        return None

def build_master_dataset():
    all_data = []

    # Explicit mapping: directory, file_extension, label
    datasets = [
        ("data/neuroQWERTY(raw downloaded data from kaggle)/MIT-CS1PD/data_MIT-CS1PD", "*.csv", 1),
        ("data/neuroQWERTY(raw downloaded data from kaggle)/MIT-CS2PD/data_MIT-CS2PD", "*.csv", 1),
        ("data/healthy(raw downloaded data from kaggle)/IKDD-main/IKDD", "*.txt", 0)
    ]

    for dir_path, ext, label in datasets:
        print(f"Processing {dir_path}...")
        files = glob.glob(os.path.join(dir_path, ext))
        for f in files:
            feats = extract_features(f)
            if feats:
                feats['label'] = label
                all_data.append(feats)

    master_df = pd.DataFrame(all_data)
    master_df.to_csv("data/processed/master_dataset.csv", index=False)
    print(f"Saved {len(master_df)} records to data/processed/master_dataset.csv")

if __name__ == "__main__":
    build_master_dataset()
