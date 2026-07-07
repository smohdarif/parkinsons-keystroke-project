"""
Phase 5 experiments — acting on the expert-review roadmap.

Implements the highest-ROI, no-new-data items and MEASURES them honestly against
the current subject-level baseline (Logistic Regression, AUC 0.880):

  Statistical rigor (review items 1, 2, 7, 8):
    - Repeated GroupKFold over many seeds -> mean +/- std
    - Bootstrap 95% confidence interval on the pooled out-of-fold AUC
    - Permutation test (shuffle labels) -> empirical p-value
    - Leave-One-Cohort-Out (train CS1 / test CS2 and vice versa)
    - ElasticNet Logistic Regression (regularised, sparse)
    - Calibration: Brier score + sensitivity at 90% specificity

  New domain features (review items 4, 5, 9):
    - Backspace / error-correction features (bypasses the FLT_NO_BACK filter)
    - Within-session temporal trend (slope, first-third vs last-third)
    - Nonlinear dynamics (permutation entropy, RMSSD, Poincare SD1/SD2)

The script reports the baseline (enhanced features) vs baseline + v2 features so
any gain is attributable and honest.

Run from project root:  python3 scripts/phase5_experiments.py
"""

import os
import sys
import csv
import glob
import math
import warnings
from itertools import permutations

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import GroupKFold
from sklearn.metrics import roc_auc_score, brier_score_loss

warnings.filterwarnings("ignore")
RANDOM_STATE = 42

RAW_ROOT = "data/neuroQWERTY(raw downloaded data from kaggle)"
sys.path.append(os.path.abspath(RAW_ROOT))
import nqDataLoader as nq  # noqa: E402

LEFT_HAND = set("qwertasdfgzxcvb")
RIGHT_HAND = set("yuiophjklnm")


# ----------------------------------------------------------------------------
# New v2 features
# ----------------------------------------------------------------------------
def _raw_rows(file_path):
    """Parse a raw file WITHOUT dropping backspaces. Returns list of
    (key, hold, press_time) sorted by press time, after basic sanity filtering."""
    rows = []
    with open(file_path) as fh:
        for r in csv.reader(fh):
            if len(r) < 4:
                continue
            try:
                key = r[0].strip().strip('"')
                hold = float(r[1])
                press = float(r[3])  # col3 = press/start time (per nqDataLoader)
            except ValueError:
                continue
            if 0 <= hold < 5 and press > 0:
                rows.append((key, hold, press))
    rows.sort(key=lambda t: t[2])
    return rows


def backspace_features(rows):
    n = len(rows)
    if n == 0:
        return {"backspace_rate": 0.0, "mean_correction_latency": 0.0,
                "mean_resume_latency": 0.0, "backspace_burst_count": 0}
    keys = [r[0] for r in rows]
    press = [r[2] for r in rows]
    is_bs = [k == "BackSpace" for k in keys]
    n_bs = sum(is_bs)

    corr_lat, resume_lat, bursts = [], [], 0
    prev_burst = False
    for i, bs in enumerate(is_bs):
        if bs:
            if i > 0:
                corr_lat.append(press[i] - press[i - 1])       # error -> backspace
            if i + 1 < n:
                resume_lat.append(press[i + 1] - press[i])      # backspace -> resume
            if is_bs[i - 1] if i > 0 else False:
                if not prev_burst:
                    bursts += 1
                prev_burst = True
            else:
                prev_burst = False
        else:
            prev_burst = False
    return {
        "backspace_rate": n_bs / n,
        "mean_correction_latency": float(np.mean(corr_lat)) if corr_lat else 0.0,
        "mean_resume_latency": float(np.mean(resume_lat)) if resume_lat else 0.0,
        "backspace_burst_count": int(bursts),
    }


def permutation_entropy(x, order=3, delay=1):
    x = np.asarray(x, float)
    n = len(x)
    if n < order * delay + 1:
        return 0.0
    counts = {}
    for i in range(n - delay * (order - 1)):
        pattern = tuple(np.argsort(x[i:i + delay * order:delay]))
        counts[pattern] = counts.get(pattern, 0) + 1
    p = np.array(list(counts.values()), float)
    p /= p.sum()
    return float(-np.sum(p * np.log(p)) / np.log(math.factorial(order)))


def temporal_nonlinear_features(hold, press):
    hold = np.asarray(hold, float)
    n = len(hold)
    feats = {}
    idx = np.arange(n)
    # Within-session trend (bradykinesia proxy)
    feats["hold_slope"] = float(np.polyfit(idx, hold, 1)[0]) if n >= 3 else 0.0
    third = max(n // 3, 1)
    first, last = hold[:third], hold[-third:]
    feats["hold_third_ratio"] = (
        float(np.mean(last) / np.mean(first)) if np.mean(first) > 0 else 1.0
    )
    feats["hold_third_std_ratio"] = (
        float(np.std(last) / np.std(first)) if np.std(first) > 0 else 1.0
    )
    # Nonlinear dynamics
    feats["hold_perm_entropy"] = permutation_entropy(hold)
    diffs = np.diff(hold)
    feats["hold_rmssd"] = float(np.sqrt(np.mean(diffs ** 2))) if len(diffs) else 0.0
    sd1 = float(np.std(diffs) / np.sqrt(2)) if len(diffs) else 0.0
    sd2 = float(np.sqrt(max(2 * np.var(hold) - sd1 ** 2, 0)))
    feats["hold_sd1"] = sd1
    feats["hold_sd2"] = sd2
    feats["hold_sd_ratio"] = sd1 / sd2 if sd2 > 0 else 0.0
    # Multi-threshold pauses
    if n >= 2:
        flight = np.diff(np.asarray(press, float))
        for thr in (1.0, 2.0, 3.0):
            feats[f"pause_frac_{int(thr)}s"] = float(np.mean(flight > thr))
    else:
        for thr in (1, 2, 3):
            feats[f"pause_frac_{thr}s"] = 0.0
    return feats


def extract_v2(file_path):
    keys, hold, press, _ = nq.getDataFiltHelper(file_path)
    if hold is None or len(hold) < 5:
        return None
    feats = {"filename": os.path.basename(file_path)}
    feats.update(temporal_nonlinear_features(hold, press))
    feats.update(backspace_features(_raw_rows(file_path)))
    return feats


def build_v2_tables():
    out = {}
    for cohort, raw_dir, base_csv in [
        ("CS1", f"{RAW_ROOT}/MIT-CS1PD/data_MIT-CS1PD",
         "data/processed/cs1_enhanced_features.csv"),
        ("CS2", f"{RAW_ROOT}/MIT-CS2PD/data_MIT-CS2PD",
         "data/processed/cs2_enhanced_features.csv"),
    ]:
        base = pd.read_csv(base_csv)
        rows = [r for f in sorted(glob.glob(os.path.join(raw_dir, "*.csv")))
                if (r := extract_v2(f)) is not None]
        merged = base.merge(pd.DataFrame(rows), on="filename", how="inner")
        merged["cohort"] = cohort
        out[cohort] = merged
    return out


# ----------------------------------------------------------------------------
# Evaluation helpers
# ----------------------------------------------------------------------------
def feature_list(df, extra_exclude=()):
    exclude = {"pID", "filename", "gt", "label", "cohort", *extra_exclude}
    cols = [c for c in df.columns
            if c not in exclude and pd.api.types.is_numeric_dtype(df[c])]
    return cols


def subject_table(df, cols):
    g = df.groupby("pID")
    out = g[cols].mean()
    out["label"] = g["label"].first()
    out["cohort"] = g["cohort"].first()
    return out.reset_index()


def make_lr(kind="elasticnet"):
    if kind == "plain":
        clf = LogisticRegression(max_iter=5000, class_weight="balanced")
    else:
        clf = LogisticRegression(
            penalty="elasticnet", solver="saga", l1_ratio=0.5, C=1.0,
            max_iter=5000, class_weight="balanced")
    return Pipeline([("scaler", StandardScaler()), ("clf", clf)])


def grouped_folds(groups, n_splits, seed):
    """Assign whole subjects (groups) to folds, shuffled by seed -> real
    seed-to-seed variation, unlike deterministic GroupKFold."""
    uniq = np.unique(groups)
    rng = np.random.default_rng(seed)
    rng.shuffle(uniq)
    fold_of = {g: i % n_splits for i, g in enumerate(uniq)}
    folds = np.array([fold_of[g] for g in groups])
    for k in range(n_splits):
        yield np.where(folds != k)[0], np.where(folds == k)[0]


def oof_probabilities(df, cols, seed, kind="elasticnet"):
    X = df[cols].fillna(0).values
    y = df["label"].astype(int).values
    groups = df["pID"].values
    oof = np.zeros(len(y))
    for tr, te in grouped_folds(groups, 5, seed):
        m = make_lr(kind)
        m.fit(X[tr], y[tr])
        oof[te] = m.predict_proba(X[te])[:, 1]
    return oof, y


def repeated_cv(df, cols, seeds=range(15), kind="elasticnet"):
    aucs = []
    last_oof, last_y = None, None
    for s in seeds:
        oof, y = oof_probabilities(df, cols, s, kind)
        aucs.append(roc_auc_score(y, oof))
        last_oof, last_y = oof, y
    return np.array(aucs), last_oof, last_y


def bootstrap_ci(y, prob, n=2000, seed=0):
    rng = np.random.default_rng(seed)
    y, prob = np.asarray(y), np.asarray(prob)
    stats = []
    for _ in range(n):
        idx = rng.integers(0, len(y), len(y))
        if len(np.unique(y[idx])) < 2:
            continue
        stats.append(roc_auc_score(y[idx], prob[idx]))
    return np.percentile(stats, [2.5, 97.5])


def permutation_test(df, cols, observed_auc, n=500, seed=0):
    rng = np.random.default_rng(seed)
    y = df["label"].astype(int).values
    ge = 0
    for _ in range(n):
        shuffled = df.copy()
        shuffled["label"] = rng.permutation(y)
        oof, yy = oof_probabilities(shuffled, cols, seed=0)
        if roc_auc_score(yy, oof) >= observed_auc:
            ge += 1
    return (ge + 1) / (n + 1)


def sensitivity_at_specificity(y, prob, target_spec=0.90):
    y = np.asarray(y)
    thresholds = np.unique(prob)
    best = 0.0
    for t in thresholds:
        pred = (prob >= t).astype(int)
        tn = np.sum((pred == 0) & (y == 0))
        fp = np.sum((pred == 1) & (y == 0))
        spec = tn / (tn + fp) if (tn + fp) else 0
        if spec >= target_spec:
            tp = np.sum((pred == 1) & (y == 1))
            fn = np.sum((pred == 0) & (y == 1))
            sens = tp / (tp + fn) if (tp + fn) else 0
            best = max(best, sens)
    return best


def loco(df, cols):
    res = {}
    for tr_c, te_c in [("CS1", "CS2"), ("CS2", "CS1")]:
        tr = df[df["cohort"] == tr_c]
        te = df[df["cohort"] == te_c]
        m = make_lr()
        m.fit(tr[cols].fillna(0).values, tr["label"].astype(int).values)
        prob = m.predict_proba(te[cols].fillna(0).values)[:, 1]
        res[f"{tr_c}->{te_c}"] = roc_auc_score(te["label"].astype(int).values, prob)
    return res


def report(df, cols, title, kind="elasticnet"):
    print(f"\n########## {title}  ({len(cols)} features) ##########")
    aucs, oof, y = repeated_cv(df, cols, kind=kind)
    lo, hi = bootstrap_ci(y, oof)
    print(f"Repeated GroupKFold (15 seeds): AUC mean={aucs.mean():.3f} "
          f"std={aucs.std():.3f}  range=[{aucs.min():.3f}, {aucs.max():.3f}]")
    print(f"Bootstrap 95% CI on pooled OOF AUC: [{lo:.3f}, {hi:.3f}]")
    print(f"Brier score: {brier_score_loss(y, oof):.3f}")
    print(f"Sensitivity @ 90% specificity: {sensitivity_at_specificity(y, oof):.3f}")
    loco_res = loco(df, cols)
    print("Leave-One-Cohort-Out AUC: " +
          ", ".join(f"{k} {v:.3f}" for k, v in loco_res.items()))
    return aucs.mean(), oof, y


if __name__ == "__main__":
    print("Building v2 feature tables (backspace + temporal + nonlinear)...")
    tables = build_v2_tables()
    full = pd.concat(tables.values(), ignore_index=True)
    print(f"Combined: {len(full)} sessions, {full['pID'].nunique()} subjects.")

    v2_new = ["hold_slope", "hold_third_ratio", "hold_third_std_ratio",
              "hold_perm_entropy", "hold_rmssd", "hold_sd1", "hold_sd2",
              "hold_sd_ratio", "pause_frac_1s", "pause_frac_2s", "pause_frac_3s",
              "backspace_rate", "mean_correction_latency", "mean_resume_latency",
              "backspace_burst_count"]
    v2_present = [c for c in v2_new if c in full.columns]
    # Enhanced-only baseline = every numeric feature EXCEPT the v2 additions.
    enhanced_cols = [c for c in feature_list(tables["CS1"]) if c not in v2_present]
    all_cols = enhanced_cols + v2_present

    subj = subject_table(full, all_cols)

    # Reference: the headline number uses plain LR on enhanced features.
    ref_auc, _, _ = report(subj, enhanced_cols,
                           "REFERENCE (enhanced features, plain LR)", kind="plain")
    base_auc, _, _ = report(subj, enhanced_cols,
                            "BASELINE (enhanced features, ElasticNet LR)")
    v2_auc, oof, y = report(subj, all_cols,
                            "BASELINE + V2 FEATURES (ElasticNet LR)")

    print("\n========== SUMMARY ==========")
    print(f"Reference (enhanced, plain LR)    : {ref_auc:.3f}")
    print(f"Baseline (enhanced, ElasticNet)   : {base_auc:.3f}")
    print(f"With v2 features (ElasticNet)     : {v2_auc:.3f}")
    print(f"Delta (v2 - baseline)             : {v2_auc - base_auc:+.3f}")
    print("Running permutation test on the v2 model (500 shuffles)...")
    p = permutation_test(subj, all_cols, v2_auc, n=500)
    print(f"Permutation-test p-value          : {p:.4f} "
          f"({'signal is real' if p < 0.01 else 'inconclusive'})")
