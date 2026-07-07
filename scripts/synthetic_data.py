"""
Synthetic keystroke-feature generator for testing MODEL BEHAVIOUR.

Real Parkinson's data is scarce, so we build fake-but-realistic feature tables
where we CONTROL the truth. That lets us answer questions his real data can't:

  1. Sanity  : with NO real difference between groups, does the model correctly
               score ~0.5 AUC (random)?  If it scores high here, something leaks.
  2. Signal  : as we increase the real difference ("effect size"), does AUC rise
               the way it should?
  3. Noise   : how fast does performance decay as we add measurement noise?
  4. Balance : does the model still find patients when they are rare (imbalance)?

The synthetic features mimic the ones from enhanced_features.py. Parkinson's
subjects are given (on average) higher hold-time variability, more
left/right-hand asymmetry, higher sample entropy and more pauses -- the same
directions seen in the literature.

Run:  python3 scripts/synthetic_data.py
"""

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import GroupKFold
from sklearn.metrics import roc_auc_score

# Features we synthesise, with (healthy_mean, healthy_std) baselines.
# Parkinson's shifts the mean UP by `effect * std` for each feature.
FEATURE_BASELINES = {
    "mean_hold":            (0.12, 0.03),
    "cv_hold":              (0.35, 0.10),
    "hold_mean_asymmetry":  (0.03, 0.02),
    "sample_entropy_hold":  (1.20, 0.40),
    "pause_ratio":          (0.05, 0.03),
    "mean_flight_time":     (0.25, 0.08),
}


def generate(
    n_subjects=80,
    sessions_per_subject=2,
    effect_size=0.8,
    noise=1.0,
    pd_fraction=0.5,
    seed=42,
):
    """Return a DataFrame of synthetic subjects.

    Parameters
    ----------
    effect_size : how many standard deviations Parkinson's shifts each feature.
                  0.0 = groups are identical (there is NO signal to find).
    noise       : multiplier on the random spread of each feature.
    pd_fraction : fraction of subjects who are Parkinson's (for imbalance tests).
    """
    rng = np.random.default_rng(seed)
    rows = []
    for subj in range(n_subjects):
        is_pd = int(rng.random() < pd_fraction)
        # Each subject has a stable "personal" offset, then per-session jitter.
        subject_offset = {
            f: rng.normal(0, std * 0.3) for f, (_, std) in FEATURE_BASELINES.items()
        }
        for _ in range(sessions_per_subject):
            row = {"subject_id": f"S{subj:03d}", "label": is_pd}
            for f, (mean, std) in FEATURE_BASELINES.items():
                shift = effect_size * std if is_pd else 0.0
                val = (
                    mean
                    + shift
                    + subject_offset[f]
                    + rng.normal(0, std * noise)
                )
                row[f] = max(val, 0.0)  # features are non-negative
            rows.append(row)
    return pd.DataFrame(rows)


def evaluate(df):
    """Subject-grouped 5-fold AUC using the same recipe as run_baselines.py."""
    features = [c for c in df.columns if c not in ("subject_id", "label")]
    X, y = df[features].values, df["label"].values
    groups = df["subject_id"].values
    n_splits = min(5, len(np.unique(groups)))
    gkf = GroupKFold(n_splits=n_splits)
    oof = np.zeros(len(y))
    for tr, te in gkf.split(X, y, groups):
        pipe = Pipeline([
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(max_iter=2000, class_weight="balanced")),
        ])
        pipe.fit(X[tr], y[tr])
        oof[te] = pipe.predict_proba(X[te])[:, 1]
    return roc_auc_score(y, oof)


def run_behaviour_suite():
    print("=== 1. Sanity: no real difference (effect=0.0) -> AUC should be ~0.5 ===")
    aucs = [evaluate(generate(effect_size=0.0, seed=s)) for s in range(5)]
    print(f"   AUC over 5 seeds: mean={np.mean(aucs):.3f}  (each: "
          f"{', '.join(f'{a:.2f}' for a in aucs)})")

    print("\n=== 2. Signal: AUC should climb as the group difference grows ===")
    print("   effect_size   AUC")
    for eff in [0.0, 0.25, 0.5, 1.0, 1.5, 2.0]:
        print(f"      {eff:.2f}       {evaluate(generate(effect_size=eff)):.3f}")

    print("\n=== 3. Noise: AUC should fall as noise rises (effect fixed at 1.0) ===")
    print("   noise   AUC")
    for nz in [0.5, 1.0, 2.0, 4.0]:
        print(f"    {nz:.1f}     {evaluate(generate(effect_size=1.0, noise=nz)):.3f}")

    print("\n=== 4. Imbalance: can it still detect rare patients? (effect=1.0) ===")
    print("   pd_fraction   AUC")
    for frac in [0.5, 0.3, 0.15]:
        print(f"      {frac:.2f}       {evaluate(generate(effect_size=1.0, pd_fraction=frac)):.3f}")


if __name__ == "__main__":
    demo = generate()
    print(f"Generated {len(demo)} synthetic sessions "
          f"({demo['subject_id'].nunique()} subjects). Sample rows:")
    print(demo.head(3).to_string(index=False))
    print()
    run_behaviour_suite()
