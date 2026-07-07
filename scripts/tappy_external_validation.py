"""
External validation (review item 11): train on MIT neuroQWERTY, test zero-shot
on the Tappy dataset (Adams 2017).

Why this matters: cross-validation on ONE dataset can be optimistic. The gold
standard is testing on a completely separate dataset collected by different
people on different hardware. Tappy is mobile-tap data, so ABSOLUTE timings are
not comparable to MIT's desktop data -- but RELATIVE, scale-invariant features
(coefficient of variation, left/right-hand asymmetry, distribution shape,
entropy) should transfer. We use only those.

Protocol:
  1. Build a MIT subject-level table using ONLY scale-invariant features.
  2. Build a Tappy subject-level table with the SAME features.
  3. Train StandardScaler + LogisticRegression on all 85 MIT subjects.
  4. Predict Tappy subjects zero-shot; report AUC.
  5. For reference: within-MIT and within-Tappy cross-validation AUC.

Per the review, anything > 0.70 zero-shot is a strong external-validity result.

Run from project root:  python3 scripts/tappy_external_validation.py
"""

import os
import glob
import warnings

import numpy as np
import pandas as pd
from scipy.stats import skew, kurtosis, entropy
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score

warnings.filterwarnings("ignore")

TAPPY_ROOT = "data/tappy(raw downloaded data from kaggle)/archive (1)"
DATA_DIR = f"{TAPPY_ROOT}/Archived-Data/Tappy Data"
USER_DIR = f"{TAPPY_ROOT}/Archived-users/Archived users"

# Scale-invariant features present in BOTH the MIT enhanced CSVs and Tappy.
TRANSFER_FEATURES = [
    "cv_hold", "cv_flight", "hold_skew", "hold_kurt", "hold_entropy",
    "sample_entropy_hold", "hold_mean_asymmetry", "hold_std_asymmetry",
    "left_hold_cv", "right_hold_cv", "pause_ratio",
]
MIN_KEYS = 50  # a user needs at least this many taps to get a feature vector


# --- shared feature math (must match enhanced_features.py definitions) -------
def sample_entropy(x, m=2, r=0.2, cap=500):
    x = np.asarray(x, float)
    # SampEn is O(n^2); Tappy users can have >100k taps. Evenly subsample to
    # `cap` points so it stays fast and comparable to MIT's short series.
    if len(x) > cap:
        x = x[np.linspace(0, len(x) - 1, cap).astype(int)]
    n = len(x)
    if n < m + 2:
        return 0.0
    tol = r * np.std(x)
    if tol == 0:
        return 0.0

    def _phi(mm):
        t = np.array([x[i:i + mm] for i in range(n - mm + 1)])
        c = 0
        for i in range(len(t)):
            c += np.sum(np.max(np.abs(t - t[i]), axis=1) <= tol) - 1
        return c

    b, a = _phi(m), _phi(m + 1)
    return float(-np.log(a / b)) if a > 0 and b > 0 else 0.0


def _cv(a):
    a = np.asarray(a, float)
    return float(np.std(a) / np.mean(a)) if len(a) and np.mean(a) != 0 else 0.0


def compute_features(hold, hand, flight):
    """hold/flight in seconds; hand is array of 'L'/'R' chars."""
    hold = np.asarray(hold, float)
    f = {
        "cv_hold": _cv(hold),
        "cv_flight": _cv(flight) if len(flight) else 0.0,
        "hold_skew": float(skew(hold)),
        "hold_kurt": float(kurtosis(hold)),
        "hold_entropy": float(entropy(np.histogram(hold, bins=10)[0] + 1e-9)),
        "sample_entropy_hold": sample_entropy(hold),
    }
    left = hold[np.asarray(hand) == "L"]
    right = hold[np.asarray(hand) == "R"]
    lm, rm = (np.mean(left) if len(left) else 0.0), (np.mean(right) if len(right) else 0.0)
    ls, rs = (np.std(left) if len(left) else 0.0), (np.std(right) if len(right) else 0.0)
    f["hold_mean_asymmetry"] = abs(lm - rm) / (lm + rm) if (lm + rm) else 0.0
    f["hold_std_asymmetry"] = abs(ls - rs) / (ls + rs) if (ls + rs) else 0.0
    f["left_hold_cv"] = _cv(left) if len(left) else 0.0
    f["right_hold_cv"] = _cv(right) if len(right) else 0.0
    if len(flight):
        f["pause_ratio"] = float(np.mean(np.asarray(flight, float) > 0.5))
    else:
        f["pause_ratio"] = 0.0
    return f


# --- Tappy loading -----------------------------------------------------------
def load_tappy_labels():
    labels = {}
    for uf in glob.glob(os.path.join(USER_DIR, "User_*.txt")):
        key = os.path.basename(uf)[5:-4]  # strip "User_" and ".txt"
        pd_flag = None
        with open(uf, errors="ignore") as fh:
            for line in fh:
                if line.startswith("Parkinsons:"):
                    pd_flag = line.split(":", 1)[1].strip() == "True"
                    break
        if pd_flag is not None:
            labels[key] = int(pd_flag)
    return labels


def load_tappy_user_data():
    """Return {user_key: (hold_seconds, hand_array, flight_seconds)}."""
    users = {}
    for f in glob.glob(os.path.join(DATA_DIR, "*.txt")):
        with open(f, errors="ignore") as fh:
            for line in fh:
                p = line.rstrip("\n").split("\t")
                if len(p) < 8:
                    continue
                key, hand = p[0].strip(), p[3].strip()
                try:
                    hold = float(p[4]) / 1000.0     # ms -> s
                    latency = float(p[6]) / 1000.0  # ms -> s (flight analogue)
                except ValueError:
                    continue
                if not (0 < hold < 5) or not (0 <= latency < 10):
                    continue
                if hand not in ("L", "R", "S"):
                    continue
                d = users.setdefault(key, {"hold": [], "hand": [], "flight": []})
                d["hold"].append(hold)
                d["hand"].append(hand)
                d["flight"].append(latency)
    return users


def build_tappy_table():
    labels = load_tappy_labels()
    data = load_tappy_user_data()
    rows = []
    for key, d in data.items():
        if key not in labels or len(d["hold"]) < MIN_KEYS:
            continue
        feats = compute_features(d["hold"], d["hand"], d["flight"])
        feats["subject_id"] = key
        feats["label"] = labels[key]
        feats["n_keys"] = len(d["hold"])
        rows.append(feats)
    return pd.DataFrame(rows)


# --- MIT table ---------------------------------------------------------------
def build_mit_table():
    d1 = pd.read_csv("data/processed/cs1_enhanced_features.csv")
    d2 = pd.read_csv("data/processed/cs2_enhanced_features.csv")
    df = pd.concat([d1, d2], ignore_index=True)
    g = df.groupby("pID")
    out = g[TRANSFER_FEATURES].mean()
    out["label"] = g["label"].first()
    return out.reset_index()


def within_cv_auc(df):
    X = df[TRANSFER_FEATURES].fillna(0).values
    y = df["label"].astype(int).values
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    oof = np.zeros(len(y))
    for tr, te in skf.split(X, y):
        m = Pipeline([("s", StandardScaler()),
                      ("c", LogisticRegression(max_iter=5000, class_weight="balanced"))])
        m.fit(X[tr], y[tr])
        oof[te] = m.predict_proba(X[te])[:, 1]
    return roc_auc_score(y, oof)


if __name__ == "__main__":
    print("Loading MIT and Tappy feature tables (this parses ~849 Tappy files)...")
    mit = build_mit_table()
    tappy = build_tappy_table()

    print(f"\nMIT subjects: {len(mit)}  "
          f"(PD={int(mit['label'].sum())}, HC={int((mit['label']==0).sum())})")
    print(f"Tappy subjects (>= {MIN_KEYS} taps, with label): {len(tappy)}  "
          f"(PD={int(tappy['label'].sum())}, HC={int((tappy['label']==0).sum())})")

    # Reference within-dataset AUCs
    print(f"\nReference within-MIT 5-fold AUC   : {within_cv_auc(mit):.3f}")
    print(f"Reference within-Tappy 5-fold AUC : {within_cv_auc(tappy):.3f}")

    # The main event: train on ALL MIT, test zero-shot on Tappy
    Xm = mit[TRANSFER_FEATURES].fillna(0).values
    ym = mit["label"].astype(int).values
    Xt = tappy[TRANSFER_FEATURES].fillna(0).values
    yt = tappy["label"].astype(int).values

    model = Pipeline([("s", StandardScaler()),
                      ("c", LogisticRegression(max_iter=5000, class_weight="balanced"))])
    model.fit(Xm, ym)
    prob = model.predict_proba(Xt)[:, 1]
    auc = roc_auc_score(yt, prob)

    print("\n========== EXTERNAL VALIDATION (train MIT -> test Tappy, zero-shot) ==========")
    print(f"Transfer features used ({len(TRANSFER_FEATURES)}): {TRANSFER_FEATURES}")
    print(f"Zero-shot Tappy AUC: {auc:.3f}")
    verdict = ("STRONG external validity" if auc > 0.70
               else "WEAK transfer (domain gap dominates)" if auc > 0.6
               else "does NOT transfer")
    print(f"Verdict: {verdict}  (review benchmark: > 0.70 is a major result)")
