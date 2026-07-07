# Phase 2 — Feature Engineering

Turns raw timing arrays into a table of **features** (numbers describing typing)
and attaches the correct label. Most of the accuracy gain came from here.

## Modules
- **2.1-enhanced-features** — `scripts/enhanced_features.py` adds 18 new
  features (incl. left/right-hand asymmetry and a fixed sample entropy) and
  merges them onto the existing features.

## Key point
The star feature is `hold_mean_asymmetry` — Parkinson's often starts on one side
of the body, so the two hands' hold times diverge. Two old bugs were fixed here:
`sample_entropy` used to just return the standard deviation, and
`advanced_feature_pipeline.py` never returned its features.
