"""
Fast unit tests for the Domain Features v2 module.

These do NOT run the slow ablation or touch the full dataset — they just check
the three feature functions behave on tiny hand-made inputs. Should finish in a
couple of seconds.

Run from the PROJECT ROOT:

    python3 phases/phase-5-improvements/5.2-domain-features-v2/test-scripts/test_v2_features.py

Plain asserts + prints. No pytest needed.
"""

import os
import sys
import math

# Make scripts/ importable no matter where python is launched from, as long as
# we are at the project root (phase5_experiments imports nqDataLoader relative
# to the current working directory).
ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from phase5_experiments import (  # noqa: E402
    permutation_entropy,
    backspace_features,
    temporal_nonlinear_features,
)

passed = 0
failed = 0


def check(name, condition, detail=""):
    global passed, failed
    if condition:
        passed += 1
        print(f"PASS: {name}")
    else:
        failed += 1
        print(f"FAIL: {name}  {detail}")


# ---------------------------------------------------------------------------
# T1 / T2 — permutation entropy
# ---------------------------------------------------------------------------
irregular = [3.0, 1.0, 4.0, 1.0, 5.0, 9.0, 2.0, 6.0, 5.0, 3.0, 5.0, 8.0]
monotonic = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0]

pe_irr = permutation_entropy(irregular)
pe_mono = permutation_entropy(monotonic)

check("T1 permutation_entropy(irregular) in [0, 1]",
      0.0 <= pe_irr <= 1.0, f"(got {pe_irr})")
check("T2 permutation_entropy: irregular > monotonic",
      pe_irr > pe_mono, f"(irregular={pe_irr:.3f}, monotonic={pe_mono:.3f})")

# ---------------------------------------------------------------------------
# T3 / T5 — backspace features
# ---------------------------------------------------------------------------
# rows are (key, hold, press_time), in time order.
rows = [
    ("a", 0.10, 0.00),
    ("s", 0.11, 0.30),
    ("BackSpace", 0.05, 0.55),
    ("d", 0.12, 0.90),
    ("BackSpace", 0.05, 1.20),
    ("BackSpace", 0.05, 1.35),
    ("f", 0.10, 1.80),
]
bf = backspace_features(rows)
check("T3 backspace_rate in [0, 1]",
      0.0 <= bf["backspace_rate"] <= 1.0, f"(got {bf['backspace_rate']})")
check("T5 backspace_features on empty list returns safe zeros",
      backspace_features([])["backspace_rate"] == 0.0)

# ---------------------------------------------------------------------------
# T4 — temporal / nonlinear features return only finite values
# ---------------------------------------------------------------------------
hold = [0.10, 0.12, 0.11, 0.13, 0.15, 0.14, 0.16, 0.12, 0.11, 0.13]
press = [0.0, 0.3, 0.7, 1.2, 1.9, 2.4, 3.9, 4.2, 4.6, 7.9]
tf = temporal_nonlinear_features(hold, press)
all_finite = all(math.isfinite(float(v)) for v in tf.values())
check("T4 temporal_nonlinear_features returns only finite values (no NaN/inf)",
      all_finite, f"(got {tf})")

# ---------------------------------------------------------------------------
print()
print(f"{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
