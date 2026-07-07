import pandas as pd
import numpy as np
import os
import glob
import sys
from scipy.stats import skew, kurtosis, entropy, mannwhitneyu, iqr, tstd
from statsmodels.tsa.stattools import acf

# Append the directory containing nqDataLoader.py to sys.path
sys.path.append(os.path.abspath("data/neuroQWERTY/"))
import nqDataLoader as nq

def calculate_cv(arr):
    return np.std(arr) / np.mean(arr) if np.mean(arr) != 0 else 0

def extract_features(file_path):
    # Load raw data
    keyPressed, htArr, pressArr, releaseArr = nq.getDataFiltHelper(file_path)
    if len(htArr) < 2: return None

    # Flight time
    ftArr = np.diff(pressArr)
    ftArr = np.append(ftArr, 0)

    # 1. Variability Biomarkers
    features = {
        'cv_hold': calculate_cv(htArr),
        'cv_flight': calculate_cv(ftArr),
        'mad_hold': np.median(np.abs(htArr - np.median(htArr))),
        'iqr_hold': iqr(htArr),
        'typing_speed': len(htArr) / ((pressArr[-1] - pressArr[0]) / 60) if (pressArr[-1] - pressArr[0]) > 0 else 0
    }

    # 2. Distribution Features
    features['hold_skew'] = skew(htArr)
    features['hold_kurt'] = kurtosis(htArr)

    # 3. Entropy Features
    features['hold_entropy'] = entropy(np.histogram(htArr, bins=10)[0])

    # 4. Pause Biomarkers (> 0.5s)
    pauses = np.diff(pressArr)
    features['pause_count'] = np.sum(pauses > 0.5)
    features['pause_ratio'] = np.sum(pauses > 0.5) / len(pauses)

    # 5. Backspace Frequency
    # We need to reload to get backspaces if filtered out,
    # but for now let's use a simpler heuristic if possible or assume
    # we need to re-parse.
    # Actually, the provided nqDataLoader filters backspaces.
    # Let's count them before filtering.

    # Backspace counting would require re-parsing before the loader filters
    # them out; left out here rather than faked. The features above are real.
    features['file'] = os.path.basename(file_path)
    return features   # <-- was missing: the function computed features but never returned them

# --- Orchestration ---
def process_directory(data_dir, output_file, gt_file):
    files = glob.glob(os.path.join(data_dir, "*.csv"))
    all_features = []

    for f in files:
        try:
            feats = extract_features(f)
            if feats:
                all_features.append(feats)
        except Exception as e:
            continue

    df = pd.DataFrame(all_features)

    # Merge with Ground Truth (CRITICAL: Handle leakage)
    gt_df = pd.read_csv(gt_file)
    file_label_map = {}
    for _, row in gt_df.iterrows():
        file_label_map[row['file_1']] = int(row['gt'])
        if 'file_2' in row and pd.notna(row['file_2']):
            file_label_map[row['file_2']] = int(row['gt'])

    df['label'] = df['file'].map(file_label_map)
    df.to_csv(output_file, index=False)
    print(f"Saved {len(df)} features to {output_file}")

if __name__ == "__main__":
    process_directory("data/raw/mit_cspd1/keystrokes/", "data/processed/cs1_advanced_features.csv", "data/raw/mit_cspd1/gt/GT_DataPD_MIT-CS1PD.csv")
    process_directory("data/raw/mit_cspd2/keystrokes/", "data/processed/cs2_advanced_features.csv", "data/raw/mit_cspd2/gt/GT_DataPD_MIT-CS2PD.csv")
