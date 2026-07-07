"""
Enhanced feature extraction for the neuroQWERTY (MIT-CS1PD / MIT-CS2PD) data.

This reads the RAW keystroke files, computes a set of neuromotor features that
his existing pipeline was missing or had stubbed out, and merges them onto the
existing per-file feature CSVs (cs1_features.csv / cs2_features.csv) so his
original features are kept and the new ones are added alongside.

New / fixed features
--------------------
- sample_entropy_hold   : a REAL sample-entropy implementation (his old one just
                          returned the standard deviation).
- hold_entropy          : histogram Shannon entropy of hold times.
- left/right hand hold-time statistics + asymmetry. Parkinson's often starts on
  ONE side of the body, so the two hands de-synchronise. This asymmetry is the
  single most important signal in the original 2016 neuroQWERTY paper.
- coefficient of variation for hold and flight times.
- pause statistics (long gaps between keypresses).
"""

import os
import sys
import glob
import numpy as np
import pandas as pd
from scipy.stats import skew, kurtosis, entropy, iqr

# The raw-file loader that ships with the dataset.
RAW_ROOT = "data/neuroQWERTY(raw downloaded data from kaggle)"
sys.path.append(os.path.abspath(RAW_ROOT))
import nqDataLoader as nq  # noqa: E402

# Standard touch-typing hand assignment on a QWERTY keyboard.
LEFT_HAND = set("qwertasdfgzxcvb")
RIGHT_HAND = set("yuiophjklnm")


def _key_char(k):
    """Normalise a raw key label (may be bytes like b'\"e\"') to a lower-case char."""
    if isinstance(k, (bytes, bytearray)):
        k = k.decode("utf-8", "ignore")
    return str(k).strip().strip('"').lower()


def sample_entropy(x, m=2, r=0.2):
    """Sample entropy (SampEn). Lower regularity -> higher value.

    Vectorised over the inner comparison so it is fast enough for a few
    hundred samples. Returns 0.0 when the series is too short or degenerate.
    """
    x = np.asarray(x, dtype=float)
    n = len(x)
    if n < m + 2:
        return 0.0
    tol = r * np.std(x)
    if tol == 0:
        return 0.0

    def _phi(mm):
        templates = np.array([x[i:i + mm] for i in range(n - mm + 1)])
        count = 0
        for i in range(len(templates)):
            dist = np.max(np.abs(templates - templates[i]), axis=1)
            count += np.sum(dist <= tol) - 1  # exclude the self-match
        return count

    b = _phi(m)
    a = _phi(m + 1)
    if a == 0 or b == 0:
        return 0.0
    return float(-np.log(a / b))


def _cv(arr):
    arr = np.asarray(arr, dtype=float)
    mu = np.mean(arr)
    return float(np.std(arr) / mu) if mu != 0 else 0.0


def extract_new_features(file_path):
    """Compute the new/fixed features for a single raw keystroke file."""
    keys, ht, press, release = nq.getDataFiltHelper(file_path)
    if ht is None or len(ht) < 5:
        return None

    ht = np.asarray(ht, dtype=float)
    press = np.asarray(press, dtype=float)
    chars = [_key_char(k) for k in keys]

    # Flight time = gap between consecutive key presses.
    flight = np.diff(press)

    feats = {
        "filename": os.path.basename(file_path),
        "cv_hold": _cv(ht),
        "cv_flight": _cv(flight) if len(flight) else 0.0,
        "hold_skew": float(skew(ht)),
        "hold_kurt": float(kurtosis(ht)),
        "hold_iqr": float(iqr(ht)),
        "hold_entropy": float(entropy(np.histogram(ht, bins=10)[0] + 1e-9)),
        "sample_entropy_hold": sample_entropy(ht),
    }

    # --- Left / right hand asymmetry (the key neuromotor signal) ---
    left_ht = np.array([h for h, c in zip(ht, chars) if c in LEFT_HAND])
    right_ht = np.array([h for h, c in zip(ht, chars) if c in RIGHT_HAND])

    l_mean = float(np.mean(left_ht)) if len(left_ht) else 0.0
    r_mean = float(np.mean(right_ht)) if len(right_ht) else 0.0
    l_std = float(np.std(left_ht)) if len(left_ht) else 0.0
    r_std = float(np.std(right_ht)) if len(right_ht) else 0.0

    feats["left_hold_mean"] = l_mean
    feats["right_hold_mean"] = r_mean
    feats["left_hold_std"] = l_std
    feats["right_hold_std"] = r_std
    # Normalised absolute difference between the two hands (0 = symmetric).
    feats["hold_mean_asymmetry"] = (
        abs(l_mean - r_mean) / (l_mean + r_mean) if (l_mean + r_mean) else 0.0
    )
    feats["hold_std_asymmetry"] = (
        abs(l_std - r_std) / (l_std + r_std) if (l_std + r_std) else 0.0
    )
    feats["left_hold_cv"] = _cv(left_ht) if len(left_ht) else 0.0
    feats["right_hold_cv"] = _cv(right_ht) if len(right_ht) else 0.0

    # --- Pause statistics (long hesitations > 0.5s between presses) ---
    if len(flight):
        long_pauses = flight[flight > 0.5]
        feats["pause_count"] = int(len(long_pauses))
        feats["pause_ratio"] = float(len(long_pauses) / len(flight))
        feats["pause_mean"] = float(np.mean(long_pauses)) if len(long_pauses) else 0.0
    else:
        feats["pause_count"] = 0
        feats["pause_ratio"] = 0.0
        feats["pause_mean"] = 0.0

    return feats


def build(existing_csv, raw_dir, out_csv):
    """Extract new features from raw_dir and merge onto an existing feature CSV."""
    base = pd.read_csv(existing_csv)

    rows = []
    for f in sorted(glob.glob(os.path.join(raw_dir, "*.csv"))):
        try:
            r = extract_new_features(f)
            if r:
                rows.append(r)
        except Exception as e:  # keep going if one raw file is malformed
            print(f"  skip {os.path.basename(f)}: {e}")

    new_df = pd.DataFrame(rows)
    merged = base.merge(new_df, on="filename", how="inner")
    merged.to_csv(out_csv, index=False)
    print(
        f"{os.path.basename(out_csv)}: {merged.shape[0]} rows, "
        f"{merged.shape[1]} cols (added {new_df.shape[1] - 1} new features)"
    )
    return merged


if __name__ == "__main__":
    os.makedirs("data/processed", exist_ok=True)
    build(
        "data/processed/cs1_features.csv",
        f"{RAW_ROOT}/MIT-CS1PD/data_MIT-CS1PD",
        "data/processed/cs1_enhanced_features.csv",
    )
    build(
        "data/processed/cs2_features.csv",
        f"{RAW_ROOT}/MIT-CS2PD/data_MIT-CS2PD",
        "data/processed/cs2_enhanced_features.csv",
    )
